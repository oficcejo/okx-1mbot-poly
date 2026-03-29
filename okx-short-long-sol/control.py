"""
OKX 交易控制脚本
供外部系统调用，用于查询仓位和平仓。
"""
import argparse
import json

from okx_client import OKXClient
import config


def close_all_positions(client: OKXClient) -> dict:
    """平掉当前交易对的所有持仓。"""
    positions = client.get_positions()
    if not positions:
        return {
            "success": True,
            "message": f"{config.INST_ID} 当前无持仓",
            "closed": False,
            "position_count": 0,
        }

    success = client.close_position()
    return {
        "success": bool(success),
        "message": "已提交平仓请求" if success else "平仓失败",
        "closed": bool(success),
        "position_count": len(positions),
        "positions": positions,
    }


def get_status(client: OKXClient) -> dict:
    """输出当前仓位和余额状态。"""
    positions = client.get_positions()
    balance = client.get_balance()
    return {
        "success": True,
        "inst_id": config.INST_ID,
        "demo": config.DEMO,
        "balance": balance,
        "position_count": len(positions),
        "positions": positions,
    }


def main():
    parser = argparse.ArgumentParser(description="OKX 交易控制脚本")
    parser.add_argument(
        "--action",
        choices=["status", "close-all"],
        default="status",
        help="执行动作",
    )
    args = parser.parse_args()

    client = OKXClient()
    if args.action == "close-all":
        result = close_all_positions(client)
    else:
        result = get_status(client)

    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
