"""Flask 主应用 — hoot-news 预测分析系统"""
import json
import logging
from datetime import datetime
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

from config import get_config, update_config
from models import Session, PolymarketEvent, AnalysisReport
from polymarket_client import fetch_events, format_events_for_llm
from llm_analyzer import analyze_events
from futures_mapper import get_futures_list, FUTURES_TO_SECTORS, SECTOR_STOCKS
from dingtalk_notifier import send_analysis_report, send_dingtalk_message, format_analysis_for_dingtalk
from scheduler import set_analysis_callback, start_scheduler, stop_scheduler, get_scheduler_status
from btc_signal_service import extract_btc_signal
from okx_bridge import get_trading_status, sync_trading_with_signal, stop_all_trading

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)


# ==================== 页面路由 ====================

@app.route('/')
def index():
    return render_template('index.html')


# ==================== API 路由 ====================

@app.route('/api/events', methods=['GET'])
def api_get_events():
    """获取 Polymarket 热门事件"""
    try:
        config = get_config()
        pm_config = config.get('polymarket', {})
        events = fetch_events(
            max_events=pm_config.get('max_events', 50),
            min_volume=pm_config.get('min_volume', 10000),
            custom_tags=set(pm_config.get('tags', []))
        )

        # 缓存到数据库
        session = Session()
        try:
            for evt in events:
                existing = session.query(PolymarketEvent).filter_by(
                    event_id=evt['event_id']
                ).first()
                if existing:
                    existing.title = evt['title']
                    existing.volume = evt['volume']
                    existing.volume_24hr = evt['volume_24hr']
                    existing.liquidity = evt['liquidity']
                    existing.outcome_prices = json.dumps(
                        evt['markets'][0]['prices'] if evt['markets'] else []
                    )
                    existing.fetched_at = datetime.utcnow()
                else:
                    new_event = PolymarketEvent(
                        event_id=evt['event_id'],
                        title=evt['title'],
                        description=evt['description'],
                        slug=evt['slug'],
                        image_url=evt['image_url'],
                        tags=json.dumps(evt['tags']),
                        volume=evt['volume'],
                        volume_24hr=evt['volume_24hr'],
                        liquidity=evt['liquidity'],
                        outcome_prices=json.dumps(
                            evt['markets'][0]['prices'] if evt['markets'] else []
                        ),
                        start_date=evt['start_date'],
                        end_date=evt['end_date']
                    )
                    session.add(new_event)
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"缓存事件失败: {e}")
        finally:
            session.close()

        return jsonify({'success': True, 'events': events, 'count': len(events)})
    except Exception as e:
        logger.error(f"获取事件失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """触发一次 LLM 分析"""
    try:
        # 获取事件
        config = get_config()
        pm_config = config.get('polymarket', {})
        events = fetch_events(
            max_events=pm_config.get('max_events', 50),
            min_volume=pm_config.get('min_volume', 10000),
            custom_tags=set(pm_config.get('tags', []))
        )

        if not events:
            return jsonify({'success': False, 'error': '未获取到任何 hoot-news 事件数据'}), 400

        # 格式化并发送给 LLM
        events_text = format_events_for_llm(events)
        result = analyze_events(events_text)

        if 'error' in result:
            return jsonify({'success': False, 'error': result['error']}), 400

        # 准备事件摘要（保留更丰富的信息）
        events_summary = [
            {
                'title': e['title'],
                'volume_24hr': e['volume_24hr'],
                'volume': e.get('volume', 0),
                'tags': e.get('tags', [])[:3],
            }
            for e in events[:20]
        ]

        # 保存到数据库
        session = Session()
        try:
            report = AnalysisReport(
                events_summary=json.dumps(events_summary, ensure_ascii=False),
                events_count=len(events),
                key_events=json.dumps(
                    result.get('key_events', []), ensure_ascii=False
                ),
                futures_predictions=json.dumps(
                    result.get('futures_predictions', []), ensure_ascii=False
                ),
                sector_analysis=json.dumps(
                    result.get('sector_analysis', []), ensure_ascii=False
                ),
                stock_recommendations=json.dumps(
                    result.get('trade_ideas', []), ensure_ascii=False
                ),
                overall_summary=result.get('overall_summary', ''),
                risk_assessment=result.get('risk_assessment', ''),
                raw_response=result.get('_raw', '')
            )
            session.add(report)
            session.commit()

            report_dict = report.to_dict()
            btc_signal = extract_btc_signal(result, report.id)
            trading_result = sync_trading_with_signal(
                btc_signal,
                force=False,
                report_id=report.id,
            )

            # 自动推送钉钉
            if config.get('dingtalk', {}).get('enabled', False):
                try:
                    sent = send_analysis_report(result)
                    if sent:
                        report.dingtalk_sent = True
                        report.dingtalk_sent_at = datetime.utcnow()
                        session.commit()
                        report_dict['dingtalk_sent'] = True
                except Exception as e:
                    logger.error(f"钉钉推送失败: {e}")

        except Exception as e:
            session.rollback()
            logger.error(f"保存分析报告失败: {e}")
            return jsonify({'success': False, 'error': f'保存失败: {e}'}), 500
        finally:
            session.close()

        return jsonify({
            'success': True,
            'report': report_dict,
            'btc_signal': btc_signal,
            'trading': trading_result,
        })

    except Exception as e:
        logger.error(f"分析失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/analysis/latest', methods=['GET'])
def api_latest_analysis():
    """获取最新分析报告"""
    session = Session()
    try:
        report = session.query(AnalysisReport).order_by(
            AnalysisReport.created_at.desc()
        ).first()
        if report:
            return jsonify({'success': True, 'report': report.to_dict()})
        return jsonify({'success': True, 'report': None})
    finally:
        session.close()


@app.route('/api/analysis/history', methods=['GET'])
def api_analysis_history():
    """获取分析历史"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    session = Session()
    try:
        total = session.query(AnalysisReport).count()
        reports = session.query(AnalysisReport).order_by(
            AnalysisReport.created_at.desc()
        ).offset((page - 1) * per_page).limit(per_page).all()

        return jsonify({
            'success': True,
            'reports': [r.to_dict() for r in reports],
            'total': total,
            'page': page,
            'per_page': per_page
        })
    finally:
        session.close()


@app.route('/api/analysis/<int:report_id>', methods=['GET'])
def api_get_report(report_id):
    """获取指定分析报告"""
    session = Session()
    try:
        report = session.query(AnalysisReport).get(report_id)
        if report:
            return jsonify({'success': True, 'report': report.to_dict()})
        return jsonify({'success': False, 'error': '报告未找到'}), 404
    finally:
        session.close()


@app.route('/api/futures', methods=['GET'])
def api_futures():
    """获取期货品种列表和映射关系"""
    return jsonify({
        'success': True,
        'futures': get_futures_list(),
        'sector_mappings': FUTURES_TO_SECTORS,
        'sector_stocks': SECTOR_STOCKS
    })


@app.route('/api/btc-signal/latest', methods=['GET'])
def api_latest_btc_signal():
    """获取最新分析中的 BTC 方向信号。"""
    session = Session()
    try:
        report = session.query(AnalysisReport).order_by(
            AnalysisReport.created_at.desc()
        ).first()
        if not report:
            return jsonify({'success': True, 'signal': None})

        signal = extract_btc_signal(report.to_dict(), report.id)
        return jsonify({
            'success': True,
            'signal': signal,
            'trading_status': get_trading_status(),
        })
    finally:
        session.close()


# ==================== 配置 API ====================

@app.route('/api/config', methods=['GET'])
def api_get_config():
    """获取配置"""
    config = get_config()
    # 隐藏敏感信息
    safe_config = json.loads(json.dumps(config))
    if safe_config.get('llm', {}).get('api_key'):
        key = safe_config['llm']['api_key']
        safe_config['llm']['api_key'] = key[:8] + '***' + key[-4:] if len(key) > 12 else '***'
    if safe_config.get('dingtalk', {}).get('secret'):
        safe_config['dingtalk']['secret'] = '***已设置***'
    return jsonify({'success': True, 'config': safe_config})


@app.route('/api/config', methods=['POST'])
def api_update_config():
    """更新配置"""
    try:
        updates = request.get_json()
        config = update_config(updates)
        return jsonify({'success': True, 'message': '配置已保存'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


# ==================== 钉钉 API ====================

@app.route('/api/dingtalk/test', methods=['POST'])
def api_test_dingtalk():
    """测试钉钉推送"""
    try:
        success = send_dingtalk_message(
            "## 🔮 hoot-news 分析系统\n\n✅ 钉钉 Webhook 连接测试成功！\n\n"
            "系统已就绪，将按计划推送分析报告。",
            title="连接测试"
        )
        return jsonify({'success': success, 'message': '测试消息已发送' if success else '发送失败，请检查配置'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/dingtalk/send/<int:report_id>', methods=['POST'])
def api_send_report_dingtalk(report_id):
    """手动推送指定报告到钉钉"""
    session = Session()
    try:
        report = session.query(AnalysisReport).get(report_id)
        if not report:
            return jsonify({'success': False, 'error': '报告未找到'}), 404

        report_dict = report.to_dict()
        content = format_analysis_for_dingtalk(report_dict)
        success = send_dingtalk_message(content, title="hoot-news 预测分析")

        if success:
            report.dingtalk_sent = True
            report.dingtalk_sent_at = datetime.utcnow()
            session.commit()

        return jsonify({'success': success})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        session.close()


# ==================== 调度器 API ====================

@app.route('/api/scheduler/status', methods=['GET'])
def api_scheduler_status():
    """获取调度器状态"""
    return jsonify({'success': True, 'scheduler': get_scheduler_status()})


@app.route('/api/trading/status', methods=['GET'])
def api_trading_status():
    """获取 OKX 联动交易状态。"""
    return jsonify({'success': True, 'trading': get_trading_status()})


@app.route('/api/trading/sync', methods=['POST'])
def api_trading_sync():
    """根据最新或指定报告的 BTC 信号执行一次交易同步。"""
    data = request.get_json() or {}
    report_id = data.get('report_id')
    force = data.get('force', True)

    session = Session()
    try:
        query = session.query(AnalysisReport)
        if report_id:
            report = query.get(report_id)
        else:
            report = query.order_by(AnalysisReport.created_at.desc()).first()

        if not report:
            return jsonify({'success': False, 'error': '报告未找到'}), 404

        signal = extract_btc_signal(report.to_dict(), report.id)
        result = sync_trading_with_signal(signal, force=force, report_id=report.id)
        return jsonify({'success': True, 'signal': signal, 'trading': result})
    finally:
        session.close()


@app.route('/api/trading/stop', methods=['POST'])
def api_trading_stop():
    """停止所有 OKX 机器人，并按需平仓。"""
    data = request.get_json() or {}
    flatten = data.get('flatten', True)
    result = stop_all_trading(force_flatten=flatten, reason='manual-api')
    return jsonify({'success': True, 'trading': result})


@app.route('/api/scheduler/toggle', methods=['POST'])
def api_scheduler_toggle():
    """开关调度器"""
    try:
        data = request.get_json() or {}
        enabled = data.get('enabled', False)
        interval = data.get('interval_minutes', 60)

        if enabled:
            success = start_scheduler(interval)
            update_config({'scheduler': {'enabled': True, 'interval_minutes': interval}})
        else:
            success = stop_scheduler()
            update_config({'scheduler': {'enabled': False}})

        return jsonify({'success': success, 'scheduler': get_scheduler_status()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ==================== 定时任务回调 ====================

def scheduled_analysis():
    """定时分析任务"""
    logger.info("📊 开始执行定时分析...")
    try:
        config = get_config()
        pm_config = config.get('polymarket', {})
        events = fetch_events(
            max_events=pm_config.get('max_events', 50),
            min_volume=pm_config.get('min_volume', 10000),
            custom_tags=set(pm_config.get('tags', []))
        )

        if not events:
            logger.warning("未获取到事件数据")
            return

        events_text = format_events_for_llm(events)
        result = analyze_events(events_text)

        if 'error' in result:
            logger.error(f"LLM 分析失败: {result['error']}")
            return

        # 保存报告
        session = Session()
        try:
            events_summary = [
                {
                    'title': e['title'],
                    'volume_24hr': e['volume_24hr'],
                    'volume': e.get('volume', 0),
                    'tags': e.get('tags', [])[:3],
                }
                for e in events[:20]
            ]
            report = AnalysisReport(
                events_summary=json.dumps(events_summary, ensure_ascii=False),
                events_count=len(events),
                key_events=json.dumps(
                    result.get('key_events', []), ensure_ascii=False
                ),
                futures_predictions=json.dumps(
                    result.get('futures_predictions', []), ensure_ascii=False
                ),
                sector_analysis=json.dumps(
                    result.get('sector_analysis', []), ensure_ascii=False
                ),
                stock_recommendations=json.dumps(
                    result.get('trade_ideas', []), ensure_ascii=False
                ),
                overall_summary=result.get('overall_summary', ''),
                risk_assessment=result.get('risk_assessment', ''),
                raw_response=result.get('_raw', '')
            )
            session.add(report)
            session.commit()
            btc_signal = extract_btc_signal(result, report.id)
            trading_result = sync_trading_with_signal(
                btc_signal,
                force=False,
                report_id=report.id,
            )

            # 推送钉钉
            if config.get('dingtalk', {}).get('enabled', False):
                sent = send_analysis_report(result)
                if sent:
                    report.dingtalk_sent = True
                    report.dingtalk_sent_at = datetime.utcnow()
                    session.commit()

            logger.info(
                "✅ 定时分析完成并已保存 | BTC方向: %s | 交易模式: %s",
                btc_signal.get('normalized_direction'),
                trading_result.get('target_mode', trading_result.get('state', {}).get('current_mode')),
            )
        except Exception as e:
            session.rollback()
            logger.error(f"保存定时分析报告失败: {e}")
        finally:
            session.close()

    except Exception as e:
        logger.error(f"定时分析任务异常: {e}")


# 设置调度器回调
set_analysis_callback(scheduled_analysis)

# 启动时检查是否需要恢复调度器
config = get_config()
if config.get('scheduler', {}).get('enabled', False):
    interval = config.get('scheduler', {}).get('interval_minutes', 60)
    start_scheduler(interval)
    logger.info(f"🔄 已恢复调度器，间隔 {interval} 分钟")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5008, debug=False)
