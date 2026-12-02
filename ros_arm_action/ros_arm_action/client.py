"""Send one MoveArm goal and wait for the result."""

import argparse
import math

import rclpy
from action_msgs.msg import GoalStatus
from rclpy.action import ActionClient
from rclpy.node import Node
from ros_arm_action_interfaces.action import MoveArm


POSES = {
    'home': (0.0, 0.0, 0.0, 0.0),
    'ready': (0.0, 0.35, -0.55, 0.20),
    'left': (0.45, 0.35, -0.55, 0.20),
    'right': (-0.45, 0.35, -0.55, 0.20),
}


class MoveArmClient(Node):
    def __init__(self):
        super().__init__('move_arm_client')
        self._client = ActionClient(self, MoveArm, 'move_arm')

    def move(self, positions, duration):
        if not self._client.wait_for_server(timeout_sec=10.0):
            raise RuntimeError('MoveArm server unavailable; start the RViz launch first')
        goal = MoveArm.Goal()
        goal.positions = list(positions)
        goal.duration = duration
        future = self._client.send_goal_async(goal, feedback_callback=self._feedback)
        rclpy.spin_until_future_complete(self, future, timeout_sec=10.0)
        if not future.done():
            raise RuntimeError('Timed out waiting for goal acceptance')
        goal_handle = future.result()
        if not goal_handle.accepted:
            raise RuntimeError('Goal rejected; check joint limits or wait for current motion')
        self.get_logger().info('Goal accepted')

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future, timeout_sec=duration + 10.0)
        if not result_future.done():
            raise RuntimeError('Timed out waiting for motion result')
        response = result_future.result()
        if response.status != GoalStatus.STATUS_SUCCEEDED or not response.result.success:
            raise RuntimeError(response.result.message)
        self.get_logger().info(response.result.message)

    def _feedback(self, message):
        self.get_logger().info(f'Progress: {message.feedback.progress:.0f}%')


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pose', choices=(*POSES, 'joint'))
    parser.add_argument('angles', nargs='*', type=float,
                        help='Four joint angles in radians for the joint pose')
    parser.add_argument('--duration', type=float, default=3.0,
                        help='Motion duration in seconds (default: 3)')
    parsed = parser.parse_args(args)
    if parsed.pose == 'joint' and len(parsed.angles) != 4:
        parser.error('joint needs four angles in radians')
    if parsed.pose != 'joint' and parsed.angles:
        parser.error('angles may only be used with joint')
    if not math.isfinite(parsed.duration) or parsed.duration <= 0:
        parser.error('duration must be a positive number')
    positions = parsed.angles if parsed.pose == 'joint' else POSES[parsed.pose]
    if any(not math.isfinite(p) or abs(p) > math.pi / 2 for p in positions):
        parser.error('each angle must be finite and within ±pi/2 radians')

    rclpy.init()
    node = MoveArmClient()
    try:
        node.move(positions, parsed.duration)
    except RuntimeError as exc:
        node.get_logger().error(str(exc))
        raise SystemExit(1) from exc
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
