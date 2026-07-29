from setuptools import find_packages, setup

package_name = "warehouse_robot"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", ["launch/warehouse_robot_launch.py"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="AI Warehouse Robot Capstone",
    maintainer_email="dev@example.com",
    description="Task execution, battery monitoring, and perception nodes for a warehouse AMR.",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "task_executor_node = warehouse_robot.task_executor_node:main",
            "battery_monitor_node = warehouse_robot.battery_monitor_node:main",
            "perception_node = warehouse_robot.perception_node:main",
        ],
    },
)
