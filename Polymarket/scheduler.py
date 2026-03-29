"""定时任务调度器"""
import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()
_analysis_callback = None


def set_analysis_callback(callback):
    """设置分析回调函数"""
    global _analysis_callback
    _analysis_callback = callback


def _run_analysis_job():
    """执行定时分析任务"""
    logger.info("⏰ 定时分析任务触发")
    if _analysis_callback:
        try:
            _analysis_callback()
        except Exception as e:
            logger.error(f"定时分析任务执行失败: {e}")
    else:
        logger.warning("未设置分析回调函数")


def start_scheduler(interval_minutes=60):
    """启动调度器"""
    global scheduler
    try:
        # 移除旧任务
        if scheduler.get_job('polymarket_analysis'):
            scheduler.remove_job('polymarket_analysis')

        scheduler.add_job(
            _run_analysis_job,
            trigger=IntervalTrigger(minutes=interval_minutes),
            id='polymarket_analysis',
            name='hoot-news 定时分析',
            replace_existing=True,
            max_instances=1
        )

        if not scheduler.running:
            scheduler.start()

        logger.info(f"✅ 调度器已启动，间隔 {interval_minutes} 分钟")
        return True
    except Exception as e:
        logger.error(f"启动调度器失败: {e}")
        return False


def stop_scheduler():
    """停止调度器"""
    try:
        if scheduler.get_job('polymarket_analysis'):
            scheduler.remove_job('polymarket_analysis')
        logger.info("🛑 调度器任务已停止")
        return True
    except Exception as e:
        logger.error(f"停止调度器失败: {e}")
        return False


def get_scheduler_status():
    """获取调度器状态"""
    job = scheduler.get_job('polymarket_analysis')
    if job:
        return {
            'running': True,
            'next_run': job.next_run_time.isoformat() if job.next_run_time else None,
            'interval': str(job.trigger)
        }
    return {
        'running': False,
        'next_run': None,
        'interval': None
    }
