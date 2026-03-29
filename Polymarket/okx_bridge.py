"""Polymarket -> OKX 机器人桥接层。"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from config import DATA_DIR, get_config


STATE_FILE = Path(DATA_DIR) / "trading_state.json"
DEFAULT_STATE = {
    "current_mode": "stopped",
    "process_pids": {
        "long": None,
        "short": None,
    },
    "last_signal": None,
    "last_report_id": None,
    "last_action": "",
    "last_action_at": None,
}


def _now_iso() -> str:
    return datetime.utcnow().isoformat()


def _resolve_okx_root() -> Path:
    config = get_config()
    automation = config.get("trading_automation", {})
    custom_path = (automation.get("okx_project_path") or "").strip()
    if custom_path:
        return Path(custom_path).resolve()
    return (Path(__file__).resolve().parent.parent / "okx-short-long-sol").resolve()


def _resolve_okx_python(okx_root: Path) -> Path:
    candidates = [
        okx_root / "venv" / "Scripts" / "python.exe",
        okx_root / "venv" / "bin" / "python",
        Path(sys.executable),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError(f"未找到 OKX 项目的 Python 解释器: {okx_root}")


def _load_state() -> dict:
    if STATE_FILE.exists():
        try:
            data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            data = {}
    else:
        data = {}

    state = json.loads(json.dumps(DEFAULT_STATE))
    state.update({k: v for k, v in data.items() if k != "process_pids"})
    state["process_pids"].update(data.get("process_pids", {}))
    return _refresh_state(state)


def _save_state(state: dict) -> dict:
    state = _refresh_state(state)
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    return state


def _pid_running(pid: int | None) -> bool:
    if not pid:
        return False

    if os.name == "nt":
        result = subprocess.run(
            ["tasklist", "/FI", f"PID eq {pid}"],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
        return str(pid) in result.stdout

    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def _refresh_state(state: dict) -> dict:
    for mode, pid in list(state.get("process_pids", {}).items()):
        if pid and not _pid_running(pid):
            state["process_pids"][mode] = None

    if any(state["process_pids"].values()):
        if state["process_pids"].get("long"):
            state["current_mode"] = "long"
        elif state["process_pids"].get("short"):
            state["current_mode"] = "short"
    else:
        state["current_mode"] = "stopped"

    return state


def _kill_pid(pid: int | None) -> bool:
    if not pid:
        return False

    if not _pid_running(pid):
        return False

    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/PID", str(pid), "/T", "/F"],
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
        return not _pid_running(pid)

    try:
        os.kill(pid, 15)
        return True
    except OSError:
        return False


def _start_bot(mode: str) -> int:
    okx_root = _resolve_okx_root()
    python_exe = _resolve_okx_python(okx_root)
    script_name = "trader_long.py" if mode == "long" else "trader.py"

    creationflags = 0
    if os.name == "nt":
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)

    process = subprocess.Popen(
        [str(python_exe), script_name],
        cwd=str(okx_root),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
    )
    return process.pid


def _run_control(action: str) -> dict:
    okx_root = _resolve_okx_root()
    python_exe = _resolve_okx_python(okx_root)
    result = subprocess.run(
        [str(python_exe), "control.py", "--action", action],
        cwd=str(okx_root),
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )

    stdout = (result.stdout or "").strip()
    if not stdout:
        return {
            "success": False,
            "message": result.stderr.strip() or "控制脚本没有输出",
            "raw_stdout": stdout,
            "raw_stderr": result.stderr,
        }

    try:
        payload = json.loads(stdout)
    except json.JSONDecodeError:
        payload = {
            "success": result.returncode == 0,
            "message": stdout,
            "raw_stdout": stdout,
            "raw_stderr": result.stderr,
        }

    payload["returncode"] = result.returncode
    return payload


def flatten_positions() -> dict:
    """尝试平掉 OKX 当前交易对仓位。"""
    return _run_control("close-all")


def stop_all_trading(
    force_flatten: bool = True,
    reason: str = "manual",
    signal: dict | None = None,
    report_id: int | None = None,
) -> dict:
    """停止所有受管机器人，并按需平仓。"""
    state = _load_state()
    stopped_modes = []
    for mode, pid in list(state["process_pids"].items()):
        if _kill_pid(pid):
            stopped_modes.append(mode)
        state["process_pids"][mode] = None

    flatten_result = None
    if force_flatten:
        flatten_result = flatten_positions()

    state["current_mode"] = "stopped"
    state["last_signal"] = signal
    state["last_report_id"] = report_id
    state["last_action"] = f"stop:{reason}"
    state["last_action_at"] = _now_iso()
    _save_state(state)

    return {
        "success": True,
        "target_mode": "stopped",
        "stopped_modes": stopped_modes,
        "flatten_result": flatten_result,
        "state": get_trading_status(),
    }


def sync_trading_with_signal(signal: dict, force: bool = False, report_id: int | None = None) -> dict:
    """
    根据 BTC 信号同步 OKX 交易程序。

    bullish -> 做多
    bearish -> 做空
    neutral -> 停止并平仓
    """
    config = get_config()
    automation = config.get("trading_automation", {})
    enabled = automation.get("enabled", False)
    confidence_threshold = automation.get("confidence_threshold", 0)

    if not force and not enabled:
        return {
            "success": True,
            "executed": False,
            "reason": "自动交易未启用",
            "signal": signal,
            "state": get_trading_status(),
        }

    confidence = signal.get("confidence", 0) or 0
    if signal.get("normalized_direction") in ("bullish", "bearish") and confidence < confidence_threshold:
        signal = dict(signal)
        signal["normalized_direction"] = "neutral"
        signal["direction_raw"] = f"{signal.get('direction_raw', '')} | 低于置信度阈值 {confidence_threshold}"

    target_mode = {
        "bullish": "long",
        "bearish": "short",
        "neutral": "stopped",
    }.get(signal.get("normalized_direction", "neutral"), "stopped")

    state = _load_state()
    previous_mode = state["current_mode"]
    switched = previous_mode != target_mode
    flatten_result = None
    started_pid = None
    stopped_modes = []

    if target_mode == "stopped":
        return stop_all_trading(
            force_flatten=automation.get("flatten_on_neutral", True),
            reason=f"signal:{signal.get('normalized_direction', 'neutral')}",
            signal=signal,
            report_id=report_id,
        ) | {
            "executed": True,
            "signal": signal,
            "report_id": report_id,
            "previous_mode": previous_mode,
            "switched": switched,
        }

    for mode, pid in list(state["process_pids"].items()):
        if mode == target_mode:
            continue
        if _kill_pid(pid):
            stopped_modes.append(mode)
        state["process_pids"][mode] = None

    if switched and previous_mode in ("long", "short") and automation.get("flatten_on_switch", True):
        flatten_result = flatten_positions()

    current_pid = state["process_pids"].get(target_mode)
    if not _pid_running(current_pid):
        started_pid = _start_bot(target_mode)
        state["process_pids"][target_mode] = started_pid

    state["current_mode"] = target_mode
    state["last_signal"] = signal
    state["last_report_id"] = report_id
    state["last_action"] = f"sync:{target_mode}"
    state["last_action_at"] = _now_iso()
    _save_state(state)

    return {
        "success": True,
        "executed": True,
        "signal": signal,
        "report_id": report_id,
        "target_mode": target_mode,
        "previous_mode": previous_mode,
        "switched": switched,
        "started_pid": started_pid,
        "stopped_modes": stopped_modes,
        "flatten_result": flatten_result,
        "state": get_trading_status(),
    }


def get_trading_status() -> dict:
    state = _load_state()
    config = get_config()
    automation = config.get("trading_automation", {})
    okx_root = _resolve_okx_root()

    return {
        "automation_enabled": automation.get("enabled", False),
        "confidence_threshold": automation.get("confidence_threshold", 0),
        "current_mode": state["current_mode"],
        "process_pids": state["process_pids"],
        "last_signal": state["last_signal"],
        "last_report_id": state["last_report_id"],
        "last_action": state["last_action"],
        "last_action_at": state["last_action_at"],
        "okx_project_path": str(okx_root),
    }
