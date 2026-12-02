from glob import glob
from setuptools import setup


package_name = 'ros_arm_action'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/rviz', glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='jd',
    maintainer_email='jd@todo.todo',
    description='Educational MoveArm action server, client, and RViz launch.',
    license='Apache-2.0',
    entry_points={'console_scripts': [
        'server = ros_arm_action.server:main',
        'client = ros_arm_action.client:main',
    ]},
)
