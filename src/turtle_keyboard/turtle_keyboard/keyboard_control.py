import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import sys
import termios
import tty
import select


class KeyboardControl(Node):

    def __init__(self):
        super().__init__('keyboard_control')

        self.publisher = self.create_publisher(
            Twist,
            '/turtle1/cmd_vel',
            10
        )

        self.timer = self.create_timer(0.1, self.publish_velocity)

        self.linear_speed = 2.0
        self.angular_speed = 2.0

        self.linear = 0.0
        self.angular = 0.0

        self.get_logger().info(
            'Keyboard control started!'
        )
        self.get_logger().info(
            'Press A = Forward'
        )
        self.get_logger().info(
            'Press R = Rotate continuously'
        )
        self.get_logger().info(
            'Press S = Stop'
        )
        self.get_logger().info(
            'Press Q = Quit'
        )

    def get_key(self):
        """Read a single key without waiting for Enter."""
        if select.select([sys.stdin], [], [], 0.0)[0]:
            return sys.stdin.read(1)
        return None

    def publish_velocity(self):
        key = self.get_key()

        if key is not None:
            key = key.lower()

            if key == 'a':
                self.linear = self.linear_speed
                self.angular = 0.0

            elif key == 'r':
                self.linear = 0.0
                self.angular = self.angular_speed

            elif key == 's':
                self.linear = 0.0
                self.angular = 0.0

            elif key == 'q':
                self.linear = 0.0
                self.angular = 0.0
                self.publish_cmd()
                rclpy.shutdown()
                return

        self.publish_cmd()

    def publish_cmd(self):
        msg = Twist()

        msg.linear.x = self.linear
        msg.angular.z = self.angular

        self.publisher.publish(msg)


def main(args=None):
    rclpy.init(args=args)

    old_settings = termios.tcgetattr(sys.stdin)
    tty.setcbreak(sys.stdin.fileno())

    node = KeyboardControl()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.linear = 0.0
        node.angular = 0.0
        node.publish_cmd()

        termios.tcsetattr(
            sys.stdin,
            termios.TCSADRAIN,
            old_settings
        )

        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
