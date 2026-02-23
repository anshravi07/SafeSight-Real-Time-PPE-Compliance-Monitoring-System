"""
Database models for SafeSight.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text
from backend.database.db import Base


class Violation(Base):
    """Records a PPE violation event."""
    __tablename__ = "violations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    violation_type = Column(String(50), nullable=False)  # "missing_helmet", "missing_vest", "missing_both"
    person_bbox = Column(String(100), nullable=True)      # JSON string of [x1,y1,x2,y2]
    snapshot_path = Column(String(255), nullable=True)
    confidence = Column(Float, nullable=True)
    missing_items = Column(String(100), nullable=True)     # comma-separated: "helmet,vest"
    resolved = Column(Boolean, default=False)


class DetectionStat(Base):
    """Periodic detection statistics snapshot."""
    __tablename__ = "detection_stats"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    total_persons = Column(Integer, default=0)
    compliant_count = Column(Integer, default=0)
    violation_count = Column(Integer, default=0)
    compliance_percentage = Column(Float, default=100.0)
    missing_helmets = Column(Integer, default=0)
    missing_vests = Column(Integer, default=0)
