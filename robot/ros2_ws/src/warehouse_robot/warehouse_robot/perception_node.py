"""Perception node: wraps robot/perception/detector.py (Phase 4, tested in
isolation via tests/test_detector.py) as a ROS2 node, publishing an
emergency-stop signal when a human is detected too close to the robot.

NOT RUN in this session — no ROS2 install available. See robot/README.md.
"""

from __future__ import annotations

import os
import sys

import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Bool

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)))))

from robot.perception.detector import WarehouseObjectDetector  # noqa: E402

# Crude proximity proxy: a person's bounding box taller than this fraction
# of the frame height is "close" — replace with real depth/lidar fusion in
# a production system; this is a placeholder that keeps the node simple.
CLOSE_PERSON_HEIGHT_FRACTION = 0.6


class PerceptionNode(Node):
    def __init__(self) -> None:
        super().__init__("perception_node")
        self._detector = WarehouseObjectDetector()
        self._bridge = CvBridge()
        self._estop_pub = self.create_publisher(Bool, "emergency_stop", 10)
        self.create_subscription(Image, "camera/image_raw", self._on_image, 5)
        self.get_logger().info("perception_node ready")

    def _on_image(self, msg: Image) -> None:
        frame = self._bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
        frame_height = frame.shape[0]

        detections = self._detector.detect(frame)
        close_human = any(
            d.class_name == "person" and (d.bbox_xyxy[3] - d.bbox_xyxy[1]) / frame_height
            > CLOSE_PERSON_HEIGHT_FRACTION
            for d in detections
        )
        self._estop_pub.publish(Bool(data=close_human))
        if close_human:
            self.get_logger().warn("Human detected in close range — emergency stop signaled")


def main() -> None:
    rclpy.init()
    node = PerceptionNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
