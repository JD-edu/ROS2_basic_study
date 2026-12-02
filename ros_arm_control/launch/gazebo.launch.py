"""Run the four-axis arm in Gazebo with gz_ros2_control."""

import os
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

from ros_arm_control.model import controlled_urdf


def generate_launch_description():
    arm_share = Path(get_package_share_directory('ros_arm'))
    control_share = Path(get_package_share_directory('ros_arm_control'))
    gz_share = Path(get_package_share_directory('ros_gz_sim'))
    source = (arm_share / 'urdf' / 'ros_arm.urdf').read_text(encoding='utf-8')
    description = controlled_urdf(
        source, 'gazebo', str(control_share / 'config' / 'controllers.yaml'))
    resource_paths = [str(arm_share.parent)]
    if existing_path := os.environ.get('GZ_SIM_RESOURCE_PATH'):
        resource_paths.append(existing_path)
    return LaunchDescription([
        SetEnvironmentVariable('GZ_SIM_RESOURCE_PATH', os.pathsep.join(resource_paths)),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(gz_share / 'launch' / 'gz_sim.launch.py')),
            launch_arguments={'gz_args': '-r empty.sdf'}.items()),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             output='screen', parameters=[{'robot_description': description,
                                           'use_sim_time': True}]),
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
             output='screen'),
        Node(package='ros_gz_sim', executable='create',
             arguments=['-name', 'ros_arm', '-topic', 'robot_description', '-z', '0.05'],
             output='screen'),
        Node(package='controller_manager', executable='spawner',
             arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager'],
             output='screen'),
        Node(package='controller_manager', executable='spawner',
             arguments=['arm_controller', '--controller-manager', '/controller_manager'],
             output='screen'),
    ])
