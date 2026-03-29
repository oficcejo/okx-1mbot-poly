"""数据模型 — SQLAlchemy ORM"""
from sqlalchemy import create_engine, Column, Integer, String, Float, Text, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from config import DB_PATH

engine = create_engine(f'sqlite:///{DB_PATH}', echo=False)
Session = sessionmaker(bind=engine)
Base = declarative_base()


class PolymarketEvent(Base):
    """Polymarket 事件缓存"""
    __tablename__ = 'polymarket_events'

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(String(50), unique=True)
    title = Column(String(500))
    description = Column(Text)
    slug = Column(String(200))
    image_url = Column(String(500))
    tags = Column(String(500))  # JSON 数组
    volume = Column(Float, default=0)
    volume_24hr = Column(Float, default=0)
    liquidity = Column(Float, default=0)
    outcome_prices = Column(String(200))  # JSON
    start_date = Column(String(50))
    end_date = Column(String(50))
    active = Column(Boolean, default=True)
    fetched_at = Column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'event_id': self.event_id,
            'title': self.title,
            'description': self.description,
            'slug': self.slug,
            'image_url': self.image_url,
            'tags': self.tags,
            'volume': self.volume,
            'volume_24hr': self.volume_24hr,
            'liquidity': self.liquidity,
            'outcome_prices': self.outcome_prices,
            'start_date': self.start_date,
            'end_date': self.end_date,
            'active': self.active,
            'fetched_at': self.fetched_at.isoformat() if self.fetched_at else None
        }


class AnalysisReport(Base):
    """LLM 分析报告"""
    __tablename__ = 'analysis_reports'

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Polymarket 事件摘要
    events_summary = Column(Text)  # JSON: 本次分析涉及的事件列表
    events_count = Column(Integer, default=0)

    # 期货预测
    futures_predictions = Column(Text)  # JSON 数组
    # [{name, direction, confidence, reasoning}]

    # 中国股市板块分析
    sector_analysis = Column(Text)  # JSON 数组
    # [{sector, impact, direction, reasoning, stocks}]

    # 关键事件（LLM 分析出的关键事件列表）
    key_events = Column(Text)  # JSON 数组
    # [{title, probability, trend, impact_level, brief}]

    # 推荐股票 / 交易思路
    stock_recommendations = Column(Text)  # JSON 数组
    # [{idea, description, risk_level, time_frame}]

    # 整体分析摘要
    overall_summary = Column(Text)
    risk_assessment = Column(Text)

    # 原始 LLM 响应
    raw_response = Column(Text)

    # 推送状态
    dingtalk_sent = Column(Boolean, default=False)
    dingtalk_sent_at = Column(DateTime, nullable=True)

    def to_dict(self):
        import json
        def safe_json(s):
            try:
                return json.loads(s) if s else []
            except:
                return s or []

        return {
            'id': self.id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'events_summary': safe_json(self.events_summary),
            'events_count': self.events_count,
            'key_events': safe_json(self.key_events),
            'futures_predictions': safe_json(self.futures_predictions),
            'sector_analysis': safe_json(self.sector_analysis),
            'stock_recommendations': safe_json(self.stock_recommendations),
            'trade_ideas': safe_json(self.stock_recommendations),
            'overall_summary': self.overall_summary,
            'risk_assessment': self.risk_assessment,
            'dingtalk_sent': self.dingtalk_sent,
            'dingtalk_sent_at': self.dingtalk_sent_at.isoformat() if self.dingtalk_sent_at else None
        }


# 创建所有表
Base.metadata.create_all(engine)
