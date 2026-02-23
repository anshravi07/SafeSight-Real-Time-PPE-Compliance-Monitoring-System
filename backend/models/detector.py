"""
PPE Detection Model Wrapper
Wraps Ultralytics YOLOv8 for PPE-specific detection.
"""
import numpy as np
from pathlib import Path
from ultralytics import YOLO
import supervision as sv
from backend.config import (
    MODEL_PATH, CONFIDENCE_THRESHOLD, IOU_THRESHOLD
)


class PPEDetector:
    """YOLOv8-based PPE detection engine."""

    # Default class names for a PPE-trained model
    PPE_CLASS_NAMES = {
        0: "helmet",
        1: "mask",
        2: "no-helmet",
        3: "no-mask",
        4: "no-safety vest",
        5: "person",
        6: "safety cone",
        7: "safety vest",
        8: "machinery",
        9: "vehicle",
    }

    # Fallback to COCO classes if using stock yolov8n.pt
    COCO_PERSON_CLASS = 0

    def __init__(self, model_path: str = None, confidence: float = None):
        self.model_path = model_path or str(MODEL_PATH)
        self.confidence = confidence or CONFIDENCE_THRESHOLD
        self.model = None
        self.is_ppe_model = False
        self.class_names = {}

    def load(self):
        """Load the YOLO model."""
        print(f"[SafeSight] Loading model from {self.model_path}...")
        self.model = YOLO(self.model_path)
        self.class_names = self.model.names

        # Detect if this is a PPE-specific model or stock COCO model
        class_name_values = [v.lower() for v in self.class_names.values()]
        self.is_ppe_model = any(
            kw in " ".join(class_name_values)
            for kw in ["helmet", "vest", "ppe", "hardhat", "no-helmet"]
        )

        if self.is_ppe_model:
            print(f"[SafeSight] PPE model detected. Classes: {self.class_names}")
        else:
            print(f"[SafeSight] Stock COCO model detected. Using person class only.")
            print(f"[SafeSight] For better PPE detection, use a PPE-trained model.")

        return self

    def detect(self, frame: np.ndarray) -> dict:
        """
        Run detection on a single frame.

        Returns:
            dict with keys:
                - detections: sv.Detections object
                - persons: list of person bounding boxes [x1, y1, x2, y2]
                - helmets: list of helmet bounding boxes
                - vests: list of vest bounding boxes
                - no_helmets: list of no-helmet markers
                - no_vests: list of no-vest markers
                - labels: list of label strings
                - confidences: list of confidence scores
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load() first.")

        results = self.model(
            frame,
            conf=self.confidence,
            iou=IOU_THRESHOLD,
            verbose=False
        )[0]

        detections = sv.Detections.from_ultralytics(results)

        # Categorize detections
        persons = []
        helmets = []
        vests = []
        no_helmets = []
        no_vests = []
        all_labels = []
        all_confidences = []

        if len(detections) > 0:
            for i in range(len(detections)):
                bbox = detections.xyxy[i].tolist()
                class_id = int(detections.class_id[i])
                confidence = float(detections.confidence[i])
                class_name = self.class_names.get(class_id, "unknown").lower()

                all_labels.append(class_name)
                all_confidences.append(confidence)

                if self.is_ppe_model:
                    if "person" in class_name:
                        persons.append(bbox)
                    elif "helmet" in class_name and "no" not in class_name:
                        helmets.append(bbox)
                    elif "vest" in class_name and "no" not in class_name:
                        vests.append(bbox)
                    elif "no-helmet" in class_name or "no helmet" in class_name:
                        no_helmets.append(bbox)
                    elif "no-vest" in class_name or "no vest" in class_name or "no-safety" in class_name:
                        no_vests.append(bbox)
                else:
                    # Stock COCO model — only detect persons
                    if class_id == self.COCO_PERSON_CLASS:
                        persons.append(bbox)

        return {
            "detections": detections,
            "persons": persons,
            "helmets": helmets,
            "vests": vests,
            "no_helmets": no_helmets,
            "no_vests": no_vests,
            "labels": all_labels,
            "confidences": all_confidences,
        }

    def annotate_frame(self, frame: np.ndarray, detections: sv.Detections,
                       compliance_results: list = None) -> np.ndarray:
        """
        Draw bounding boxes and labels on frame.

        Args:
            frame: Original frame
            detections: sv.Detections object
            compliance_results: List of compliance dicts per person
        """
        annotated = frame.copy()

        if len(detections) > 0:
            # Color by class
            box_annotator = sv.BoxAnnotator(
                thickness=2,
            )
            label_annotator = sv.LabelAnnotator(
                text_thickness=1,
                text_scale=0.5,
                text_padding=3,
            )

            labels = []
            for i in range(len(detections)):
                class_id = int(detections.class_id[i])
                confidence = float(detections.confidence[i])
                class_name = self.class_names.get(class_id, "unknown")
                labels.append(f"{class_name} {confidence:.2f}")

            annotated = box_annotator.annotate(scene=annotated, detections=detections)
            annotated = label_annotator.annotate(
                scene=annotated, detections=detections, labels=labels
            )

        # Draw compliance overlay
        if compliance_results:
            for result in compliance_results:
                bbox = result.get("person_bbox", [])
                if len(bbox) == 4:
                    x1, y1, x2, y2 = [int(v) for v in bbox]
                    is_compliant = result.get("compliant", True)

                    import cv2
                    color = (0, 255, 0) if is_compliant else (0, 0, 255)
                    thickness = 3
                    cv2.rectangle(annotated, (x1, y1), (x2, y2), color, thickness)

                    # Status label
                    status = "COMPLIANT" if is_compliant else "VIOLATION"
                    missing = result.get("missing", [])
                    if missing:
                        status += f" | Missing: {', '.join(missing)}"

                    label_y = max(y1 - 10, 20)
                    cv2.putText(
                        annotated, status, (x1, label_y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2
                    )

        return annotated
