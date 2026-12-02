"""Start MoveIt, mock joint hardware, and RViz for ros_arm."""

from pathlib import Path

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from moveit_configs_utils import MoveItConfigsBuilder


def generate_launch_description():
    config = MoveItConfigsBuilder(
        "ros_arm", package_name="ros_arm_moveit_config"
    ).planning_pipelines(pipelines=["ompl"]).to_moveit_configs()
    rviz_config = Path(config.package_path) / "config" / "moveit.rviz"
    params = config.to_dict()

    return LaunchDescription([
        DeclareLaunchArgument("use_rviz", default_value="true"),
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            output="screen",
            parameters=[config.robot_description],
        ),
        Node(
            package="controller_manager",
            executable="ros2_control_node",
            output="screen",
            parameters=[str(Path(config.package_path) / "config" / "ros2_controllers.yaml")],
            remappings=[("/controller_manager/robot_description", "/robot_description")],
        ),
        Node(
            package="controller_manager",
            executable="spawner",
            arguments=["joint_state_broadcaster", "--controller-manager", "/controller_manager"],
            output="screen",
        ),
        Node(
            package="controller_manager",
            executable="spawner",
            arguments=["arm_controller", "--controller-manager", "/controller_manager"],
            output="screen",
        ),
        Node(
            package="moveit_ros_move_group",
            executable="move_group",
            output="screen",
            parameters=[params, {"publish_robot_description_semantic": True}],
        ),
        Node(
            package="rviz2",
            executable="rviz2",
            arguments=["-d", str(rviz_config)],
            output="screen",
            parameters=[
                config.robot_description,
                config.robot_description_semantic,
                config.robot_description_kinematics,
                config.planning_pipelines,
            ],
            condition=IfCondition(LaunchConfiguration("use_rviz")),
        ),
    ])
