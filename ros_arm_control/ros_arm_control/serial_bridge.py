"""Forward commanded joint states to the ros_arm Arduino servos."""

import math
import time

import rclpy
import serial
from rclpy.node import Node
from sensor_msgs.msg import JointState

ARM_JOINTS = ('base_shoulder', 'shoulder_arm1', 'arm1_arm2', 'arn2_end_arm')
JOINT_LIMIT = math.pi / 2


class SerialBridge(Node):
    def __init__(self):
        super().__init__('ros_arm_serial_bridge')
        self.declare_parameter('port', '/dev/ttyUSB0')
        self.serial = serial.Serial(self.get_parameter('port').value, 115200,
                                    timeout=0.3)
        time.sleep(2)  # Arduino resets when its serial port opens.
        self.target = None
        self.last_sent = None
        self.create_subscription(JointState, '/joint_states', self.on_state, 10)
        self.create_timer(0.05, self.send)

    def on_state(self, msg):
        positions = dict(zip(msg.name, msg.position))
        if all(name in positions for name in ARM_JOINTS):
            self.target = tuple(positions[name] for name in ARM_JOINTS)

    def send(self):
        if self.target is None or self.target == self.last_sent:
            return
        if any(not math.isfinite(value) or abs(value) > JOINT_LIMIT
               for value in self.target):
            self.get_logger().error('Joint command outside the ±90 degree range')
            return
        degrees = [round(90 + math.degrees(value)) for value in self.target]
        command = f'a{degrees[0]}b{degrees[1]}c{degrees[2]}d{degrees[3]}e\n'
        self.serial.write(command.encode('ascii'))
        self.last_sent = self.target


def main():
    rclpy.init()
    node = None
    try:
        node = SerialBridge()
        rclpy.spin(node)
    finally:
        if node is not None:
            node.serial.close()
            node.destroy_node()
        rclpy.shutdown()
