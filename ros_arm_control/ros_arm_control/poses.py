"""Send example four-joint poses to the trajectory controller."""

import argparse
import math
import sys

import rclpy
from action_msgs.msg import GoalStatus
from control_msgs.action import FollowJointTrajectory
from rclpy.action import ActionClient
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectoryPoint

from .model import ARM_JOINTS, JOINT_LIMIT


POSES = {
    'home': (0.0, 0.0, 0.0, 0.0),
    'ready': (0.0, 0.35, -0.55, 0.20),
    'left': (0.45, 0.35, -0.55, 0.20),
    'right': (-0.45, 0.35, -0.55, 0.20),
}


class PoseClient(Node):
    def __init__(self):
        super().__init__('ros_arm_pose_client')
        self.client = ActionClient(
            self, FollowJointTrajectory,
            '/arm_controller/follow_joint_trajectory')

    def send(self, positions, seconds):
        if len(positions) != len(ARM_JOINTS):
            raise ValueError('Exactly four joint positions are required')
        for name, position in zip(ARM_JOINTS, positions):
            if not math.isfinite(position) or abs(position) > JOINT_LIMIT:
                raise ValueError(f'{name} must be within ±{JOINT_LIMIT:.3f} rad')
        if not math.isfinite(seconds) or seconds <= 0:
            raise ValueError('Duration must be positive')
        if not self.client.wait_for_server(timeout_sec=15.0):
            raise RuntimeError('arm_controller action server is unavailable')

        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = list(ARM_JOINTS)
        point = JointTrajectoryPoint()
        point.positions = list(positions)
        nanoseconds = round(seconds * 1_000_000_000)
        point.time_from_start.sec, point.time_from_start.nanosec = divmod(
            nanoseconds, 1_000_000_000)
        goal.trajectory.points = [point]
        future = self.client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, future, timeout_sec=10.0)
        if not future.done() or not future.result().accepted:
            raise RuntimeError('Trajectory goal was rejected or timed out')
        result_future = future.result().get_result_async()
        rclpy.spin_until_future_complete(self, result_future,
                                         timeout_sec=seconds + 15.0)
        if not result_future.done():
            raise RuntimeError('Trajectory result timed out')
        result = result_future.result()
        if (result.status != GoalStatus.STATUS_SUCCEEDED or
                result.result.error_code != FollowJointTrajectory.Result.SUCCESSFUL):
            raise RuntimeError(
                f'Trajectory failed: status={result.status}, '
                f'error={result.result.error_code} '
                f'{result.result.error_string}')
        self.get_logger().info(f'Joint target reached: {tuple(positions)}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pose', choices=(*POSES, 'demo', 'joint'))
    parser.add_argument('angles', nargs='*', type=float,
                        help='Four joint angles in radians when pose is joint')
    parser.add_argument('--duration', type=float, default=2.0,
                        help='Time for each trajectory in seconds (default: 2)')
    args = parser.parse_args()
    if args.pose == 'joint' and len(args.angles) != 4:
        parser.error('joint requires four angles in radians')
    if args.pose != 'joint' and args.angles:
        parser.error('angles are only accepted with joint')

    targets = ([tuple(args.angles)] if args.pose == 'joint' else
               [POSES[name] for name in ('home', 'ready', 'left', 'right', 'home')]
               if args.pose == 'demo' else [POSES[args.pose]])
    rclpy.init()
    node = PoseClient()
    try:
        for target in targets:
            node.send(target, args.duration)
    except (RuntimeError, ValueError, KeyboardInterrupt) as exc:
        node.get_logger().error(str(exc))
        sys.exit(1)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
