"""Send one example pose to the arm controller."""

import argparse

import rclpy
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint


JOINTS = ['base_shoulder', 'shoulder_arm1', 'arm1_arm2', 'arn2_end_arm']
POSES = {
    'home': [0.0, 0.0, 0.0, 0.0],
    'ready': [0.2, 0.2, -0.2, 0.0],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pose', choices=POSES)
    args = parser.parse_args()

    rclpy.init()
    node = rclpy.create_node('ros_arm_pose')
    try:
        publisher = node.create_publisher(
            JointTrajectory, '/arm_controller/joint_trajectory', 10)
        for _ in range(50):
            if publisher.get_subscription_count():
                break
            rclpy.spin_once(node, timeout_sec=0.1)
        else:
            raise RuntimeError('arm_controller is not running')

        message = JointTrajectory()
        message.joint_names = JOINTS
        point = JointTrajectoryPoint()
        point.positions = POSES[args.pose]
        point.time_from_start.sec = 3
        message.points = [point]
        publisher.publish(message)
        node.get_logger().info(f'Sent {args.pose} pose. Press Ctrl+C to exit.')
        try:
            rclpy.spin(node)
        except KeyboardInterrupt:
            pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
