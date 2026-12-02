from glob import glob
from setuptools import setup


package_name = 'ros_arm_control'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='jd',
    maintainer_email='jd@todo.todo',
    description='Educational ros2_control trajectory examples for ros_arm.',
    license='Apache-2.0',
    entry_points={'console_scripts': ['poses = ros_arm_control.poses:main']},
)
