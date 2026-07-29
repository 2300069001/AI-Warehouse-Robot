import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import ultralytics

from robot.perception.detector import WarehouseObjectDetector

SAMPLE_IMAGE = os.path.join(os.path.dirname(ultralytics.__file__), "assets", "bus.jpg")


@pytest.fixture(scope="module")
def detector():
    return WarehouseObjectDetector()


def test_detects_bus_and_people(detector):
    detections = detector.detect(SAMPLE_IMAGE)
    class_names = [d.class_name for d in detections]
    assert "bus" in class_names
    assert class_names.count("person") >= 1
    for d in detections:
        assert 0.0 <= d.confidence <= 1.0
        x1, y1, x2, y2 = d.bbox_xyxy
        assert x2 > x1 and y2 > y1


def test_humans_present_signal(detector):
    assert detector.humans_present(SAMPLE_IMAGE) is True


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
