# robot/ — ROS2 / Gazebo / Isaac Sim (reference architecture, not executable here)

**Status: written, not run.** This machine doesn't have ROS2, Gazebo, or
Isaac Sim installed (checked at the start of this build — see the session's
environment check), and installing a full ROS2 desktop stack on Windows
inside this session isn't practical (ROS2 targets Ubuntu; Windows support is
limited, and Gazebo/Isaac Sim need a GPU-backed Linux or WSL2 environment
this sandbox doesn't have). Rather than skip the ROS2 layer entirely or
claim it was tested when it wasn't, the package below is written against the
real `rclpy`/ROS2 API and is structured to actually build with `colcon`, but
**it has not been built, run, or tested** — treat it as a from-scratch
starting point, not verified working code, until you build it on a real
ROS2 setup.

## How this maps to the rest of the project

- `simulation/warehouse_sim/` (Phase 1, tested) is the fast, dependency-light
  grid simulation used for algorithm development (task allocation, planning,
  MARL training).
- This ROS2 package is the *next* layer down: driving the same task-
  allocation decisions through a real (or Gazebo-simulated) robot's
  navigation stack, using Nav2 for the parts the grid sim currently
  hand-rolls (path following, local obstacle avoidance).
- `robot/perception/` (Phase 4, tested — see its own README) is plain
  Python + ultralytics; `perception_node.py` here just wraps it as a ROS2
  node.

## To actually run this (on a real ROS2 setup)

1. Ubuntu 22.04 with ROS2 Humble (or 24.04 with Jazzy), or WSL2 with a
   ROS2-compatible GPU passthrough for Gazebo.
2. `sudo apt install ros-humble-navigation2 ros-humble-slam-toolbox`
3. `cd robot/ros2_ws && colcon build --symlink-install`
4. `source install/setup.bash`
5. `ros2 launch warehouse_robot warehouse_robot_launch.py`

None of the above has been run in this session — verify it builds before
relying on it.

## Package layout

```
ros2_ws/src/warehouse_robot/
  package.xml, setup.py, setup.cfg     — ament_python package metadata
  warehouse_robot/
    task_executor_node.py    — subscribes to task assignments, drives to
                                pickup/delivery via a Nav2 NavigateToPose
                                action goal
    battery_monitor_node.py  — publishes battery state, requests charging
                                when low (mirrors WarehouseEnv's
                                _dispatch_low_battery_robots logic)
    perception_node.py       — wraps robot/perception/detector.py as a
                                ROS2 node, publishes an emergency-stop
                                signal when a human is detected too close
  launch/warehouse_robot_launch.py
```

Topics use `std_msgs/String` with a JSON payload for the task-assignment
message rather than a custom `.msg` type, to keep this reference skeleton
buildable without an interface-generation step — a production version
should define a proper `TaskAssignment.msg`.
