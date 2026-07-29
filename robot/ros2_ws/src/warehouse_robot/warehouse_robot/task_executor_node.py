"""Task execution node: drives the robot to a task's pickup then delivery
pose via Nav2's NavigateToPose action, mirroring the state machine in
simulation/warehouse_sim/entities.py::RobotState so the same task-allocation
logic (Phase 1/2) can eventually target either the fast grid sim or a real/
Gazebo-simulated robot through this node.

NOT RUN in this session — no ROS2 install available. See robot/README.md.
"""

from __future__ import annotations

import json
from enum import Enum, auto

import rclpy
from action_msgs.msg import GoalStatus
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
from rclpy.node import Node
from std_msgs.msg import String


class ExecState(Enum):
    IDLE = auto()
    TO_PICKUP = auto()
    TO_DELIVERY = auto()


class TaskExecutorNode(Node):
    def __init__(self) -> None:
        super().__init__("task_executor_node")
        self.state = ExecState.IDLE
        self.current_task: dict | None = None

        self._nav_client = ActionClient(self, NavigateToPose, "navigate_to_pose")
        self._status_pub = self.create_publisher(String, "task_status", 10)
        self.create_subscription(String, "task_assignment", self._on_task_assignment, 10)

        self.get_logger().info("task_executor_node ready")

    def _on_task_assignment(self, msg: String) -> None:
        if self.state != ExecState.IDLE:
            self.get_logger().warn("Received task assignment while busy — ignoring")
            return

        task = json.loads(msg.data)
        self.current_task = task
        self.state = ExecState.TO_PICKUP
        self._publish_status("assigned")
        self._navigate_to(task["pickup"], self._on_pickup_reached)

    def _on_pickup_reached(self, success: bool) -> None:
        if not success or self.current_task is None:
            self._abort_task()
            return
        self._publish_status("picked_up")
        self.state = ExecState.TO_DELIVERY
        self._navigate_to(self.current_task["delivery"], self._on_delivery_reached)

    def _on_delivery_reached(self, success: bool) -> None:
        if not success:
            self._abort_task()
            return
        self._publish_status("completed")
        self.state = ExecState.IDLE
        self.current_task = None

    def _abort_task(self) -> None:
        self.get_logger().error("Navigation failed — aborting task")
        self._publish_status("aborted")
        self.state = ExecState.IDLE
        self.current_task = None

    def _publish_status(self, status: str) -> None:
        payload = {"task_id": self.current_task.get("task_id") if self.current_task else None,
                   "status": status}
        self._status_pub.publish(String(data=json.dumps(payload)))

    def _navigate_to(self, xy, on_result) -> None:
        self._nav_client.wait_for_server()
        goal = NavigateToPose.Goal()
        goal.pose = PoseStamped()
        goal.pose.header.frame_id = "map"
        goal.pose.header.stamp = self.get_clock().now().to_msg()
        goal.pose.pose.position.x = float(xy[0])
        goal.pose.pose.position.y = float(xy[1])
        goal.pose.pose.orientation.w = 1.0

        send_goal_future = self._nav_client.send_goal_async(goal)
        send_goal_future.add_done_callback(lambda f: self._on_goal_response(f, on_result))

    def _on_goal_response(self, future, on_result) -> None:
        goal_handle = future.result()
        if not goal_handle.accepted:
            on_result(False)
            return
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(
            lambda f: on_result(f.result().status == GoalStatus.STATUS_SUCCEEDED)
        )


def main() -> None:
    rclpy.init()
    node = TaskExecutorNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
