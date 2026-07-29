"""YOLOv11 object/human detection wrapper.

Uses pretrained COCO weights (auto-downloaded by ultralytics on first use).
COCO's classes include "person" — directly usable for the human-worker-
detection / emergency-stop safety feature — but has no warehouse-specific
classes (shelf, pallet, forklift, box). Detecting those requires fine-tuning
on a labeled warehouse dataset; see docs/roadmap.md Phase 4 and
robot/perception/README.md for dataset options. This module is therefore a
real, working detector today, with an explicit, honest gap for
warehouse-specific classes rather than a fine-tuned model we don't actually
have data to train.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List, Union

from ultralytics import YOLO

Coord = Union[str, "PathLike"]

SAFETY_CRITICAL_CLASSES = {"person"}


@dataclass
class Detection:
    class_name: str
    confidence: float
    bbox_xyxy: tuple


_DEFAULT_WEIGHTS = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "models", "weights", "yolo11n.pt",
)


class WarehouseObjectDetector:
    def __init__(self, model_name: str = _DEFAULT_WEIGHTS) -> None:
        self.model = YOLO(model_name)

    def detect(self, source, conf: float = 0.25) -> List[Detection]:
        results = self.model.predict(source=source, conf=conf, verbose=False)
        detections: List[Detection] = []
        for result in results:
            names = result.names
            for box in result.boxes:
                detections.append(
                    Detection(
                        class_name=names[int(box.cls[0])],
                        confidence=float(box.conf[0]),
                        bbox_xyxy=tuple(float(v) for v in box.xyxy[0]),
                    )
                )
        return detections

    def humans_present(self, source, conf: float = 0.25) -> bool:
        """Safety-relevant convenience: True if any person is detected —
        the signal an emergency-stop/traffic-slowdown system would consume."""
        return any(d.class_name in SAFETY_CRITICAL_CLASSES for d in self.detect(source, conf=conf))
