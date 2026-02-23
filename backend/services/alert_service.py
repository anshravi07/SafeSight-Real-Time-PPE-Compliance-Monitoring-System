"""
Alert Service — Manages violation alerts with cooldown logic.
"""
import time
import json
from datetime import datetime
from typing import Dict, List, Optional
from backend.config import VIOLATION_COOLDOWN_SECONDS


class AlertService:
    """
    Manages violation alerts with cooldown to prevent spam.
    Uses spatial proximity to avoid re-alerting the same person region.
    """

    def __init__(self):
        self.active_alerts: List[Dict] = []
        self.alert_history: List[Dict] = []
        self._cooldown_map: Dict[str, float] = {}  # region_key -> last_alert_time

    def check_and_alert(self, compliance_results: List[Dict]) -> List[Dict]:
        """
        Process compliance results and generate alerts for new violations.

        Returns list of new alerts (not in cooldown).
        """
        new_alerts = []

        for result in compliance_results:
            if result["compliant"]:
                continue

            region_key = self._get_region_key(result["person_bbox"])
            current_time = time.time()

            # Check cooldown
            last_alert_time = self._cooldown_map.get(region_key, 0)
            if current_time - last_alert_time < VIOLATION_COOLDOWN_SECONDS:
                continue  # Still in cooldown

            # Generate new alert
            alert = {
                "timestamp": datetime.utcnow().isoformat(),
                "violation_type": self._get_violation_type(result["missing"]),
                "missing_items": result["missing"],
                "person_bbox": result["person_bbox"],
                "region_key": region_key,
            }

            new_alerts.append(alert)
            self.active_alerts.append(alert)
            self.alert_history.append(alert)
            self._cooldown_map[region_key] = current_time

        # Trim old active alerts
        self.active_alerts = self.active_alerts[-100:]
        self.alert_history = self.alert_history[-1000:]

        return new_alerts

    def _get_region_key(self, bbox: list) -> str:
        """Generate a region key by quantizing bbox coordinates."""
        if not bbox or len(bbox) != 4:
            return "unknown"
        # Quantize to 50px grid to group nearby detections
        qx = int(bbox[0] / 50) * 50
        qy = int(bbox[1] / 50) * 50
        return f"{qx}_{qy}"

    def _get_violation_type(self, missing: list) -> str:
        """Determine violation type from missing items."""
        if "helmet" in missing and "vest" in missing:
            return "missing_both"
        elif "helmet" in missing:
            return "missing_helmet"
        elif "vest" in missing:
            return "missing_vest"
        return "unknown_violation"

    def get_active_alerts(self) -> List[Dict]:
        """Get currently active alerts."""
        return self.active_alerts[-50:]

    def get_alert_count(self) -> int:
        """Get total alert count."""
        return len(self.alert_history)

    def clear_alerts(self):
        """Clear all alerts and cooldowns."""
        self.active_alerts.clear()
        self._cooldown_map.clear()
