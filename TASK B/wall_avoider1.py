import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
class ReflectiveAvoider(Node):
    def __init__(self):
        super().__init__("teleop_avoider")
        self.latest_pose = None
        self.latest_teleop_cmd = Twist()
        self.last_teleop_time = self.get_clock().now()
        self.margin = 1.0
        self.turn_speed = 2.5 
        self.is_escaping = False
        self.escape_heading = 0.0
        self.escape_speed = 1.0  
        self.pose_subscription = self.create_subscription(Pose, "/turtle1/pose", self.update_pose, 10)
        self.teleop_subscription = self.create_subscription(Twist, "/teleop_cmd_vel", self.update_teleop, 10)
        self.velocity_publisher = self.create_publisher(Twist, "/turtle1/cmd_vel", 10)
        self.control_timer = self.create_timer(0.05, self.control_step)
    def update_pose(self, pose):
        self.latest_pose = pose
    def update_teleop(self, twist_msg):
        self.latest_teleop_cmd = twist_msg
        self.last_teleop_time = self.get_clock().now()
    def close_to_wall(self, pose):
        return (
            pose.x <= self.margin
            or pose.x >= 11.0 - self.margin
            or pose.y <= self.margin
            or pose.y >= 11.0 - self.margin
        )
    def calculate_reflection(self, pose, is_reversing):
        if not is_reversing:
            vx = math.cos(pose.theta)
            vy = math.sin(pose.theta)
        else:
            vx = -math.cos(pose.theta)
            vy = -math.sin(pose.theta)
        if pose.x <= self.margin or pose.x >= 11.0 - self.margin:
            vx = -vx
        if pose.y <= self.margin or pose.y >= 11.0 - self.margin:
            vy = -vy
        reflected_ray_angle = math.atan2(vy, vx)
        if is_reversing:
            return reflected_ray_angle + math.pi
        else:
            return reflected_ray_angle
    def control_step(self):
        if self.latest_pose is None:
            return
        current_time = self.get_clock().now()
        time_since_last_cmd = (current_time - self.last_teleop_time).nanoseconds / 1e9
        if time_since_last_cmd > 0.25:
            self.latest_teleop_cmd = Twist()
        command = Twist()
        user_v = self.latest_teleop_cmd.linear.x
        user_w = self.latest_teleop_cmd.angular.z
        if self.close_to_wall(self.latest_pose) and not self.is_escaping:
            if user_v != 0.0 or user_w != 0.0:
                self.is_escaping = True
                is_reversing = (user_v < 0.0)
                self.escape_heading = self.calculate_reflection(self.latest_pose, is_reversing)
                self.escape_speed = -1.0 if is_reversing else 1.0
        if self.is_escaping:
            heading_error = math.atan2(
                math.sin(self.escape_heading - self.latest_pose.theta), 
                math.cos(self.escape_heading - self.latest_pose.theta)
            )
            command.linear.x = self.escape_speed
            command.angular.z = self.turn_speed if heading_error >= 0.0 else -self.turn_speed
            if not self.close_to_wall(self.latest_pose) and abs(heading_error) < 0.5:
                self.is_escaping = False
        else:
            command.linear.x = user_v
            command.angular.z = user_w
        self.velocity_publisher.publish(command)
def main():
    rclpy.init()
    node = ReflectiveAvoider()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
if __name__ == "__main__":
    main()