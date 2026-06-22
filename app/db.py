from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./data/remediator.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class RemediationSession(Base):
    __tablename__ = "remediation_sessions"

    id = Column(Integer, primary_key=True)
    issue_number = Column(Integer, nullable=False)
    issue_title = Column(String, nullable=False)
    trigger_type = Column(String, nullable=False)
    session_id = Column(String, nullable=False)
    devin_url = Column(String, nullable=False)
    status = Column(String, default="created")
    success_signal = Column(String, default="pending_pr")
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)