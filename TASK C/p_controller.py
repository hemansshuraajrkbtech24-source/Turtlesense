import math
import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from turtlesim.msg import Pose
class PController(Node):
    def __init__(self):
        super().__init__("p_controller")
        self.latest_pose = None
        self.kp = 0.8
        self.turn_threshold = 0.5
        self.turn_speed = 1.2
        self.velocity_publisher = self.create_publisher(Twist, "/turtle1/cmd_vel", 10)
        self.pose_subscription = self.create_subscription(Pose, "/turtle1/pose", self.remember_pose, 10)
        self.control_timer = self.create_timer(0.05, self.run_control_step)
    def remember_pose(self, pose):
        self.latest_pose = pose
    def distance_to_heading_wall(self, pose):
        heading_x = math.cos(pose.theta)
        heading_y = math.sin(pose.theta)
        distances = []
        if heading_x > 1e-6:
            distances.append((11.0 - pose.x) / heading_x)
        elif heading_x < -1e-6:
            distances.append((0.0 - pose.x) / heading_x)
        if heading_y > 1e-6:
            distances.append((11.0 - pose.y) / heading_y)
        elif heading_y < -1e-6:
            distances.append((0.0 - pose.y) / heading_y)
        forward_distances = [distance for distance in distances if distance >= 0.0]
        if not forward_distances:
            return 0.0
        return min(forward_distances)
    def run_control_step(self):
        if self.latest_pose is None:
            return
        distance_to_wall = self.distance_to_heading_wall(self.latest_pose)
        stopping_margin = 0.5
        effective_distance = distance_to_wall - stopping_margin
        command = Twist()
        command.linear.x = max(0.0, self.kp * effective_distance)
        command.angular.z = 0.0
        self.velocity_publisher.publish(command)
def main():
    rclpy.init()
    node = PController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
if __name__ == "__main__":
    main()
