"""Run the detector on ultralytics' bundled sample images (real photos,
already on disk from the ultralytics install — no network fetch needed) and
save annotated output.

Usage:
    python robot/perception/demo_detect.py
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import ultralytics

from robot.perception.detector import WarehouseObjectDetector


def main() -> None:
    assets_dir = os.path.join(os.path.dirname(ultralytics.__file__), "assets")
    sample = os.path.join(assets_dir, "bus.jpg")

    detector = WarehouseObjectDetector()
    detections = detector.detect(sample)

    print(f"Detections on {sample}:")
    for d in detections:
        print(f"  {d.class_name:15s} conf={d.confidence:.2f} bbox={d.bbox_xyxy}")

    print(f"\nHumans present (safety signal): {detector.humans_present(sample)}")

    out_dir = os.path.join(os.path.dirname(__file__), "output")
    os.makedirs(out_dir, exist_ok=True)
    results = detector.model.predict(source=sample, conf=0.25, verbose=False, save=True, project=out_dir, name="demo")
    print(f"Annotated image saved under {out_dir}")


if __name__ == "__main__":
    main()
