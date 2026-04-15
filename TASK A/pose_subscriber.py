import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose


class PoseSubscriber(Node):
    def __init__(self):
        super().__init__("pose_subscriber")
        self.subscription = self.create_subscription(Pose, "/turtle1/pose", self.handle_pose, 10)

    def handle_pose(self, pose):
        print(
            f"x: {pose.x}, y: {pose.y}, theta: {pose.theta}, linear_velocity: {pose.linear_velocity}, angular_velocity: {pose.angular_velocity}"
        )


def main():
    rclpy.init()
    node = PoseSubscriber()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
