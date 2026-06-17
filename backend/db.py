from sqlalchemy import create_engine, Column, Integer, String, Float, Text, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_records.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class TestRecord(Base):
    __tablename__ = "test_records"
    
    id = Column(Integer, primary_key=True, index=True)
    task_name = Column(String(100), nullable=False)
    original_image = Column(Text)
    result_image = Column(Text)
    status_code = Column(Integer)
    response_time = Column(Float)
    is_png = Column(Boolean)
    success_rate = Column(Float)
    ai_score = Column(Float)
    ai_feedback = Column(Text)
    assert_result = Column(Text)
    pipeline_name = Column(String(100))
    created_at = Column(DateTime, default=datetime.now)


class PipelineConfig(Base):
    __tablename__ = "pipeline_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    steps = Column(Text)
    created_at = Column(DateTime, default=datetime.now)


Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_test_record(db, record_data):
    record = TestRecord(**record_data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_test_record(db, record_id):
    return db.query(TestRecord).filter(TestRecord.id == record_id).first()


def get_all_test_records(db, skip=0, limit=10):
    return db.query(TestRecord).order_by(TestRecord.created_at.desc()).offset(skip).limit(limit).all()


def count_test_records(db):
    return db.query(TestRecord).count()


def delete_test_record(db, record_id):
    record = db.query(TestRecord).filter(TestRecord.id == record_id).first()
    if record:
        db.delete(record)
        db.commit()
        return True
    return False


def create_pipeline(db, pipeline_data):
    pipeline = PipelineConfig(**pipeline_data)
    db.add(pipeline)
    db.commit()
    db.refresh(pipeline)
    return pipeline


def get_pipeline(db, pipeline_id):
    return db.query(PipelineConfig).filter(PipelineConfig.id == pipeline_id).first()


def get_all_pipelines(db):
    return db.query(PipelineConfig).all()


def update_pipeline(db, pipeline_id, pipeline_data):
    pipeline = db.query(PipelineConfig).filter(PipelineConfig.id == pipeline_id).first()
    if pipeline:
        for key, value in pipeline_data.items():
            setattr(pipeline, key, value)
        db.commit()
        db.refresh(pipeline)
        return pipeline
    return None


def delete_pipeline(db, pipeline_id):
    pipeline = db.query(PipelineConfig).filter(PipelineConfig.id == pipeline_id).first()
    if pipeline:
        db.delete(pipeline)
        db.commit()
        return True
    return False