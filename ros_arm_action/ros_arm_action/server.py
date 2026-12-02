"""Move the four ros_arm joints and publish their positions for RViz."""

import math
import threading
import time

import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from ros_arm_action_interfaces.action import MoveArm
from sensor_msgs.msg import JointState


JOINT_NAMES = ('base_shoulder', 'shoulder_arm1', 'arm1_arm2', 'arn2_end_arm')
JOINT_LIMIT = math.pi / 2
UPDATE_PERIOD = 0.05  # 20 position updates per second


class MoveArmServer(Node):
    def __init__(self):
        super().__init__('move_arm_server')
        self._positions = [0.0] * 4
        self._busy = False
        self._lock = threading.Lock()
        self._publisher = self.create_publisher(JointState, '/joint_states', 10)
        self.create_timer(0.1, self._publish_joints)
        self._action_server = ActionServer(
            self, MoveArm, 'move_arm', self._execute,
            goal_callback=self._accept_goal,
            cancel_callback=self._accept_cancel,
        )
        self.get_logger().info('MoveArm server ready: /move_arm')

    def _publish_joints(self):
        message = JointState()
        message.header.stamp = self.get_clock().now().to_msg()
        message.name = list(JOINT_NAMES)
        with self._lock:
            message.position = list(self._positions)
        self._publisher.publish(message)

    def _accept_goal(self, request):
        if (not math.isfinite(request.duration) or request.duration <= 0 or
                any(not math.isfinite(p) or abs(p) > JOINT_LIMIT
                    for p in request.positions)):
            self.get_logger().warn('Goal rejected: use finite angles within ±pi/2 and positive duration')
            return GoalResponse.REJECT
        with self._lock:
            if self._busy:
                self.get_logger().warn('Goal rejected: arm is already moving')
                return GoalResponse.REJECT
            self._busy = True
        return GoalResponse.ACCEPT

    def _accept_cancel(self, goal_handle):
        return CancelResponse.ACCEPT

    def _execute(self, goal_handle):
        target = list(goal_handle.request.positions)
        duration = goal_handle.request.duration
        with self._lock:
            start = list(self._positions)
        self.get_logger().info(f'Moving to {target} over {duration:.1f} s')
        result = MoveArm.Result()
        started = time.monotonic()
        try:
            while rclpy.ok():
                if goal_handle.is_cancel_requested:
                    goal_handle.canceled()
                    result.success = False
                    result.message = 'Motion canceled'
                    return result

                fraction = min((time.monotonic() - started) / duration, 1.0)
                with self._lock:
                    self._positions = [a + (b - a) * fraction
                                       for a, b in zip(start, target)]
                feedback = MoveArm.Feedback()
                feedback.progress = float(100.0 * fraction)
                goal_handle.publish_feedback(feedback)
                if fraction >= 1.0:
                    goal_handle.succeed()
                    result.success = True
                    result.message = 'Target reached'
                    self.get_logger().info(result.message)
                    return result
                time.sleep(UPDATE_PERIOD)

            goal_handle.abort()
            result.success = False
            result.message = 'ROS shut down during motion'
            return result
        finally:
            with self._lock:
                self._busy = False


def main(args=None):
    rclpy.init(args=args)
    node = MoveArmServer()
    executor = MultiThreadedExecutor(num_threads=2)
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        try:
            executor.shutdown()
            node.destroy_node()
        except KeyboardInterrupt:
            # ros2 launch can deliver another SIGINT while nodes are closing.
            pass
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
