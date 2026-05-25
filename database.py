import os
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Database Configuration
DB_URL = "sqlite:///./gaming_intelligence.db"
Base = declarative_base()
engine = create_engine(DB_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Intelligence(Base):
    __tablename__ = "intelligence"

    id = Column(Integer, primary_key=True, index=True)
    state = Column(String, default="Unknown")  # WI, NY, NV, etc.
    category = Column(String)                 # 市場資訊, 法規資訊, 競品動態
    title = Column(String, nullable=False)
    content = Column(Text)
    source_url = Column(String, unique=True, nullable=True)
    source_type = Column(String, default="manual")  # manual, crawler
    is_manually_edited = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class CrawlerTarget(Base):
    __tablename__ = "crawler_targets"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, unique=True, nullable=False)
    prompt = Column(Text)
    schedule_frequency = Column(String, default="單次")  # 單次, 每日, 每月, 每年
    schedule_year = Column(Integer, default=2026)
    schedule_month = Column(Integer, nullable=True)
    schedule_day = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True)
    last_run_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)

def drop_db():
    """Drops all tables to handle migrations during development."""
    Base.metadata.drop_all(bind=engine)

def upsert_scraped_intelligence(state, category, title, content, source_url):
    """
    AI 爬蟲專用寫入邏輯：
    1. 若 URL 已存在且 is_manually_edited 為 True -> 跳過更新，保護人工編輯內容。
    2. 否則 -> 更新現有資料或新增。
    """
    db = SessionLocal()
    try:
        existing = db.query(Intelligence).filter(Intelligence.source_url == source_url).first()
        
        if existing:
            if existing.is_manually_edited:
                return "SKIPPED"
            
            # 更新現有爬蟲資料
            existing.state = state
            existing.category = category
            existing.title = title
            existing.content = content
            existing.source_type = 'crawler'
            db.commit()
            return "UPDATED"
        else:
            # 新增資料
            new_item = Intelligence(
                state=state,
                category=category,
                title=title,
                content=content,
                source_url=source_url,
                source_type='crawler'
            )
            db.add(new_item)
            db.commit()
            return "INSERTED"
    finally:
        db.close()

def insert_manual_intelligence(state, category, title, content, source_url=None):
    db = SessionLocal()
    try:
        new_item = Intelligence(
            state=state,
            category=category,
            title=title,
            content=content,
            source_url=source_url,
            source_type='manual',
            is_manually_edited=True
        )
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        return new_item
    finally:
        db.close()

def add_crawler_target(url, prompt, frequency="單次", year=2026, month=None, day=None):
    db = SessionLocal()
    try:
        target = CrawlerTarget(
            url=url, 
            prompt=prompt, 
            schedule_frequency=frequency,
            schedule_year=year,
            schedule_month=month,
            schedule_day=day
        )
        db.add(target)
        db.commit()
        db.refresh(target)
        return target
    finally:
        db.close()

def get_intelligence_by_state(state):
    db = SessionLocal()
    try:
        return db.query(Intelligence).filter(Intelligence.state == state)\
                 .order_by(Intelligence.created_at.desc()).all()
    finally:
        db.close()

def get_active_states():
    """回傳目前資料庫中有資料的州別列表"""
    db = SessionLocal()
    try:
        states = db.query(Intelligence.state).distinct().all()
        return [s[0] for s in states if s[0]]
    finally:
        db.close()
