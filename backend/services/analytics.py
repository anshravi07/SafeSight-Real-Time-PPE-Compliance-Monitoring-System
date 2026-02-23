"""
Analytics Service — Aggregates detection statistics.
"""
from datetime import datetime, timedelta
from typing import Dict, List
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database.models import Violation, DetectionStat


class AnalyticsService:
    """Aggregates and serves detection/compliance analytics."""

    def __init__(self):
        self._running_stats = {
            "total_persons_detected": 0,
            "total_violations": 0,
            "total_compliant": 0,
            "session_start": datetime.utcnow().isoformat(),
            "timeline": [],  # [{timestamp, compliance_pct, persons, violations}]
        }

    def update_stats(self, summary: Dict):
        """Update running statistics from a compliance summary."""
        self._running_stats["total_persons_detected"] += summary.get("total_persons", 0)
        self._running_stats["total_violations"] += summary.get("violation_count", 0)
        self._running_stats["total_compliant"] += summary.get("compliant_count", 0)

        # Add to timeline (keep last 200 entries for charting)
        self._running_stats["timeline"].append({
            "timestamp": datetime.utcnow().isoformat(),
            "compliance_percentage": summary.get("compliance_percentage", 100),
            "total_persons": summary.get("total_persons", 0),
            "violation_count": summary.get("violation_count", 0),
        })
        self._running_stats["timeline"] = self._running_stats["timeline"][-200:]

    def get_stats(self) -> Dict:
        """Get current running statistics."""
        total = self._running_stats["total_persons_detected"]
        compliant = self._running_stats["total_compliant"]
        overall_pct = (compliant / total * 100) if total > 0 else 100.0

        return {
            "total_persons_detected": total,
            "total_violations": self._running_stats["total_violations"],
            "total_compliant": compliant,
            "overall_compliance_percentage": round(overall_pct, 1),
            "session_start": self._running_stats["session_start"],
            "timeline": self._running_stats["timeline"][-100:],
        }

    def reset(self):
        """Reset all running statistics."""
        self._running_stats = {
            "total_persons_detected": 0,
            "total_violations": 0,
            "total_compliant": 0,
            "session_start": datetime.utcnow().isoformat(),
            "timeline": [],
        }

    async def save_stat_snapshot(self, session: AsyncSession, summary: Dict):
        """Persist a detection stat snapshot to the database."""
        stat = DetectionStat(
            total_persons=summary.get("total_persons", 0),
            compliant_count=summary.get("compliant_count", 0),
            violation_count=summary.get("violation_count", 0),
            compliance_percentage=summary.get("compliance_percentage", 100),
            missing_helmets=summary.get("missing_helmets", 0),
            missing_vests=summary.get("missing_vests", 0),
        )
        session.add(stat)
        await session.commit()

    async def get_violations_from_db(
        self, session: AsyncSession, limit: int = 50, offset: int = 0
    ) -> List[Dict]:
        """Fetch violations from database."""
        result = await session.execute(
            select(Violation)
            .order_by(desc(Violation.timestamp))
            .limit(limit)
            .offset(offset)
        )
        violations = result.scalars().all()
        return [
            {
                "id": v.id,
                "timestamp": v.timestamp.isoformat() if v.timestamp else None,
                "violation_type": v.violation_type,
                "missing_items": v.missing_items,
                "snapshot_path": v.snapshot_path,
                "confidence": v.confidence,
            }
            for v in violations
        ]
