"""Run the four-axis arm with ros2_control mock hardware."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

from ros_arm_control.model import controlled_urdf


def generate_launch_description():
    arm_share = Path(get_package_share_directory('ros_arm'))
    control_share = Path(get_package_share_directory('ros_arm_control'))
    source = (arm_share / 'urdf' / 'ros_arm.urdf').read_text(encoding='utf-8')
    description = controlled_urdf(source, 'mock')
    controllers = str(control_share / 'config' / 'controllers.yaml')
    return LaunchDescription([
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             output='screen', parameters=[{'robot_description': description}]),
        Node(package='controller_manager', executable='ros2_control_node',
             output='screen', parameters=[controllers],
             remappings=[('~/robot_description', '/robot_description')]),
        Node(package='controller_manager', executable='spawner',
             arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager'],
             output='screen'),
        Node(package='controller_manager', executable='spawner',
             arguments=['arm_controller', '--controller-manager', '/controller_manager'],
             output='screen'),
    ])
