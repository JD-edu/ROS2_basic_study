"""Start the MoveArm server and display the ros_arm model in RViz."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    arm = Path(get_package_share_directory('ros_arm'))
    example = Path(get_package_share_directory('ros_arm_action'))
    robot_description = (arm / 'urdf' / 'ros_arm.urdf').read_text(encoding='utf-8')
    return LaunchDescription([
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             output='screen', parameters=[{'robot_description': robot_description}]),
        Node(package='ros_arm_action', executable='server', output='screen'),
        Node(package='rviz2', executable='rviz2', output='screen',
             arguments=['-d', str(example / 'rviz' / 'demo.rviz')]),
    ])
