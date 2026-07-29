"""Launches all three warehouse_robot nodes together.

NOT RUN in this session — no ROS2 install available. See robot/README.md.
"""

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    return LaunchDescription([
        Node(package="warehouse_robot", executable="task_executor_node", name="task_executor_node", output="screen"),
        Node(package="warehouse_robot", executable="battery_monitor_node", name="battery_monitor_node", output="screen"),
        Node(package="warehouse_robot", executable="perception_node", name="perception_node", output="screen"),
    ])
