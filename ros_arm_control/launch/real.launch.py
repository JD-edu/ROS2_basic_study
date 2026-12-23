"""Run ros_arm's four servos through an open-loop serial connection."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    control_share = Path(get_package_share_directory('ros_arm_control'))
    description = (control_share / 'urdf' / 'ros_arm.real.urdf').read_text(
        encoding='utf-8')
    controllers = str(control_share / 'config' / 'controllers.yaml')
    return LaunchDescription([
        DeclareLaunchArgument('port', default_value='/dev/ttyUSB0',
                              description='Arduino serial port'),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             output='screen', parameters=[{'robot_description': description}]),
        Node(package='controller_manager', executable='ros2_control_node',
             output='screen', parameters=[controllers],
             remappings=[('~/robot_description', '/robot_description')]),
        Node(package='controller_manager', executable='spawner',
             arguments=['joint_state_broadcaster'], output='screen'),
        Node(package='controller_manager', executable='spawner',
             arguments=['arm_controller'], output='screen'),
        Node(package='ros_arm_control', executable='serial_bridge', output='screen',
             parameters=[{'port': LaunchConfiguration('port')}]),
    ])
