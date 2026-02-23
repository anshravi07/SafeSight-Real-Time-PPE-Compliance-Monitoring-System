"""
Compliance Logic Engine
Determines PPE compliance using spatial reasoning (IoU overlap).
This is the key engineering differentiator of SafeSight.
"""
import numpy as np
from typing import List, Dict, Optional
from backend.config import (
    HELMET_IOU_THRESHOLD,
    VEST_IOU_THRESHOLD,
    HEAD_REGION_RATIO,
    TORSO_REGION_RATIO,
)


def calculate_iou(box_a: list, box_b: list) -> float:
    """Calculate Intersection over Union between two bounding boxes."""
    x1 = max(box_a[0], box_b[0])
    y1 = max(box_a[1], box_b[1])
    x2 = min(box_a[2], box_b[2])
    y2 = min(box_a[3], box_b[3])

    intersection = max(0, x2 - x1) * max(0, y2 - y1)
    if intersection == 0:
        return 0.0

    area_a = (box_a[2] - box_a[0]) * (box_a[3] - box_a[1])
    area_b = (box_b[2] - box_b[0]) * (box_b[3] - box_b[1])
    union = area_a + area_b - intersection

    return intersection / union if union > 0 else 0.0


def calculate_overlap_ratio(small_box: list, large_box: list) -> float:
    """Calculate what fraction of the smaller box overlaps with the larger box."""
    x1 = max(small_box[0], large_box[0])
    y1 = max(small_box[1], large_box[1])
    x2 = min(small_box[2], large_box[2])
    y2 = min(small_box[3], large_box[3])

    intersection = max(0, x2 - x1) * max(0, y2 - y1)
    small_area = (small_box[2] - small_box[0]) * (small_box[3] - small_box[1])

    return intersection / small_area if small_area > 0 else 0.0


def get_head_region(person_bbox: list) -> list:
    """Extract the head region (top portion) of a person bounding box."""
    x1, y1, x2, y2 = person_bbox
    height = y2 - y1
    head_y2 = y1 + height * HEAD_REGION_RATIO
    return [x1, y1, x2, head_y2]


def get_torso_region(person_bbox: list) -> list:
    """Extract the torso region of a person bounding box."""
    x1, y1, x2, y2 = person_bbox
    height = y2 - y1
    torso_y1 = y1 + height * TORSO_REGION_RATIO[0]
    torso_y2 = y1 + height * TORSO_REGION_RATIO[1]
    return [x1, torso_y1, x2, torso_y2]


class ComplianceEngine:
    """
    Determines PPE compliance per detected person using spatial reasoning.

    Logic:
    - For each person bbox, check if a helmet bbox overlaps with head region
    - For each person bbox, check if a vest bbox overlaps with torso region
    - Uses IoU/overlap ratio, not just class presence
    """

    def __init__(self):
        self.helmet_threshold = HELMET_IOU_THRESHOLD
        self.vest_threshold = VEST_IOU_THRESHOLD

    def check_compliance(
        self,
        persons: List[list],
        helmets: List[list],
        vests: List[list],
        no_helmets: List[list] = None,
        no_vests: List[list] = None,
    ) -> List[Dict]:
        """
        Check PPE compliance for each detected person.

        Args:
            persons: List of person bounding boxes [x1, y1, x2, y2]
            helmets: List of helmet bounding boxes
            vests: List of vest bounding boxes
            no_helmets: List of "no-helmet" detection boxes (if PPE model supports it)
            no_vests: List of "no-vest" detection boxes

        Returns:
            List of compliance results per person:
            {
                person_bbox: [x1,y1,x2,y2],
                has_helmet: bool,
                has_vest: bool,
                compliant: bool,
                missing: ["helmet", "vest"],
                confidence_details: {...}
            }
        """
        no_helmets = no_helmets or []
        no_vests = no_vests or []
        results = []

        for person_bbox in persons:
            head_region = get_head_region(person_bbox)
            torso_region = get_torso_region(person_bbox)

            # Check helmet
            has_helmet = self._check_equipment_in_region(
                helmets, head_region, self.helmet_threshold
            )

            # Check vest
            has_vest = self._check_equipment_in_region(
                vests, torso_region, self.vest_threshold
            )

            # Override with explicit "no-X" detections if model supports it
            if no_helmets:
                has_no_helmet_marker = self._check_equipment_in_region(
                    no_helmets, head_region, self.helmet_threshold
                )
                if has_no_helmet_marker:
                    has_helmet = False

            if no_vests:
                has_no_vest_marker = self._check_equipment_in_region(
                    no_vests, torso_region, self.vest_threshold
                )
                if has_no_vest_marker:
                    has_vest = False

            # Determine compliance
            missing = []
            if not has_helmet:
                missing.append("helmet")
            if not has_vest:
                missing.append("vest")

            compliant = len(missing) == 0

            results.append({
                "person_bbox": person_bbox,
                "has_helmet": has_helmet,
                "has_vest": has_vest,
                "compliant": compliant,
                "missing": missing,
            })

        return results

    def _check_equipment_in_region(
        self, equipment_boxes: List[list], region: list, threshold: float
    ) -> bool:
        """Check if any equipment box overlaps sufficiently with the target region."""
        for eq_box in equipment_boxes:
            overlap = calculate_overlap_ratio(eq_box, region)
            iou = calculate_iou(eq_box, region)

            # Equipment is considered present if it has sufficient overlap
            if overlap > threshold or iou > threshold:
                return True
        return False

    def get_summary(self, compliance_results: List[Dict]) -> Dict:
        """Generate a summary of compliance status."""
        total = len(compliance_results)
        compliant = sum(1 for r in compliance_results if r["compliant"])
        violations = total - compliant

        missing_helmets = sum(1 for r in compliance_results if not r["has_helmet"])
        missing_vests = sum(1 for r in compliance_results if not r["has_vest"])

        compliance_pct = (compliant / total * 100) if total > 0 else 100.0

        return {
            "total_persons": total,
            "compliant_count": compliant,
            "violation_count": violations,
            "compliance_percentage": round(compliance_pct, 1),
            "missing_helmets": missing_helmets,
            "missing_vests": missing_vests,
        }
