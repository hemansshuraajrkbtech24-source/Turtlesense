import math

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from turtlesim.msg import Pose


class WallAvoider(Node):
    def __init__(self):
        super().__init__("wall_avoider")
        self.latest_pose = None
        self.margin = 1.0
        self.forward_speed = 2.0
        self.turn_speed = 1.5
        self.velocity_publisher = self.create_publisher(Twist, "/turtle1/cmd_vel", 10)
        self.pose_subscription = self.create_subscription(Pose, "/turtle1/pose", self.update_pose, 10)
        self.control_timer = self.create_timer(0.1, self.control_step)

    def update_pose(self, pose):
        self.latest_pose = pose

    def close_to_wall(self, pose):
        return (
            pose.x <= self.margin
            or pose.x >= 11.0 - self.margin
            or pose.y <= self.margin
            or pose.y >= 11.0 - self.margin
        )

    def turn_away(self, pose):
        target_heading = math.atan2(5.5 - pose.y, 5.5 - pose.x)
        heading_error = math.atan2(math.sin(target_heading - pose.theta), math.cos(target_heading - pose.theta))
        return self.turn_speed if heading_error >= 0.0 else -self.turn_speed

    def control_step(self):
        if self.latest_pose is None:
            return

        command = Twist()
        command.linear.x = self.forward_speed

        if self.close_to_wall(self.latest_pose):
            command.angular.z = self.turn_away(self.latest_pose)
        else:
            command.angular.z = 0.0

        self.velocity_publisher.publish(command)


def main():
    rclpy.init()
    node = WallAvoider()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
