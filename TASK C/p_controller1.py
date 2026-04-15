import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
class TeleopPController(Node):
    def __init__(self):
        super().__init__("teleop_p_controller")
        self.latest_pose = None
        self.latest_teleop_cmd = Twist()
        self.last_teleop_time = self.get_clock().now()
        self.kp = 2.0 
        self.stopping_margin = 0.8
        self.pose_subscription = self.create_subscription(Pose, "/turtle1/pose", self.update_pose, 10)
        self.teleop_subscription = self.create_subscription(Twist, "/teleop_cmd_vel", self.update_teleop, 10)
        self.velocity_publisher = self.create_publisher(Twist, "/turtle1/cmd_vel", 10)
        self.control_timer = self.create_timer(0.05, self.control_step)
    def update_pose(self, pose):
        self.latest_pose = pose
    def update_teleop(self, twist_msg):
        self.latest_teleop_cmd = twist_msg
        self.last_teleop_time = self.get_clock().now()
    def control_step(self):
        if self.latest_pose is None:
            return
        current_time = self.get_clock().now()
        time_since_last_cmd = (current_time - self.last_teleop_time).nanoseconds / 1e9
        if time_since_last_cmd > 0.25:
            self.latest_teleop_cmd = Twist()
        margin = self.stopping_margin
        dist_left = self.latest_pose.x - margin
        dist_right = 11.0 - margin - self.latest_pose.x
        dist_bottom = self.latest_pose.y - margin
        dist_top = 11.0 - margin - self.latest_pose.y
        max_vx_pos = self.kp * max(0.0, dist_right)
        max_vx_neg = -self.kp * max(0.0, dist_left)
        max_vy_pos = self.kp * max(0.0, dist_top)
        max_vy_neg = -self.kp * max(0.0, dist_bottom)
        user_v = self.latest_teleop_cmd.linear.x
        theta = self.latest_pose.theta
        vx_intended = user_v * math.cos(theta)
        vy_intended = user_v * math.sin(theta)
        scale_vx = 1.0
        if vx_intended > max_vx_pos:
            scale_vx = max_vx_pos / vx_intended if vx_intended != 0 else 0.0
        elif vx_intended < max_vx_neg:
            scale_vx = max_vx_neg / vx_intended if vx_intended != 0 else 0.0
        scale_vy = 1.0
        if vy_intended > max_vy_pos:
            scale_vy = max_vy_pos / vy_intended if vy_intended != 0 else 0.0
        elif vy_intended < max_vy_neg:
            scale_vy = max_vy_neg / vy_intended if vy_intended != 0 else 0.0
        final_scale = min(1.0, scale_vx, scale_vy)
        command = Twist()
        command.linear.x = user_v * final_scale
        command.angular.z = self.latest_teleop_cmd.angular.z
        self.velocity_publisher.publish(command)
def main():
    rclpy.init()
    node = TeleopPController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
if __name__ == "__main__":
    main()