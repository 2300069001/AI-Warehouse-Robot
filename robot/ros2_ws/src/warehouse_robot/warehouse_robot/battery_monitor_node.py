"""Battery monitor node: mirrors WarehouseEnv's low/critical battery
thresholds (simulation/warehouse_sim/envs/warehouse_env.py) against a real
sensor_msgs/BatteryState feed, publishing a charge-request signal the task
executor (or a fleet manager) can act on.

NOT RUN in this session — no ROS2 install available. See robot/README.md.
"""

from __future__ import annotations

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import BatteryState
from std_msgs.msg import Bool

LOW_BATTERY_THRESHOLD = 0.20      # fraction, matches WarehouseEnv default (20%)
CRITICAL_BATTERY_THRESHOLD = 0.08  # matches WarehouseEnv default (8%)


class BatteryMonitorNode(Node):
    def __init__(self) -> None:
        super().__init__("battery_monitor_node")
        self._charge_request_pub = self.create_publisher(Bool, "charge_request", 10)
        self._critical_pub = self.create_publisher(Bool, "battery_critical", 10)
        self.create_subscription(BatteryState, "battery_state", self._on_battery_state, 10)
        self.get_logger().info("battery_monitor_node ready")

    def _on_battery_state(self, msg: BatteryState) -> None:
        fraction = msg.percentage if msg.percentage <= 1.0 else msg.percentage / 100.0
        if fraction <= CRITICAL_BATTERY_THRESHOLD:
            self._critical_pub.publish(Bool(data=True))
            self._charge_request_pub.publish(Bool(data=True))
        elif fraction <= LOW_BATTERY_THRESHOLD:
            self._charge_request_pub.publish(Bool(data=True))


def main() -> None:
    rclpy.init()
    node = BatteryMonitorNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
