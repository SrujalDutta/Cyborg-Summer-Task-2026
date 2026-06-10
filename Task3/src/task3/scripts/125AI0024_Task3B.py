#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
import math

class WaypointNavigator(Node):

    def __init__(self):
        super().__init__('waypoint_navigator')
        self.velocity_publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pose_subscriber = self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        self.waypoints = [
            [5.5, 9.5],
            [7.0, 5.5],
            [10.0, 5.5],
            [7.8, 3.0],
            [9.0, 0.5],
            [5.5, 2.5],
            [2.0, 0.5],
            [3.2, 3.0],
            [1.0, 5.5],
            [4.0, 5.5],
            [5.5, 9.5]
        ]
        self.current_idx = 0
        self.kp_linear = 2.0
        self.kp_angular = 7.0
        self.distance_tolerance = 0.05

    def pose_callback(self, data):
        if self.current_idx >= len(self.waypoints):
            msg = Twist()
            msg.linear.x = 0.0
            msg.angular.z = 0.0
            self.velocity_publisher.publish(msg)
            rclpy.shutdown()
            return
        target_x = self.waypoints[self.current_idx][0]
        target_y = self.waypoints[self.current_idx][1]
        dx = target_x - data.x
        dy = target_y - data.y
        distance = math.sqrt(dx**2 + dy**2)
        if distance < self.distance_tolerance:
            self.current_idx += 1
            return
        msg = Twist()
        desired_heading = math.atan2(dy, dx)
        heading_error = desired_heading - data.theta
        while heading_error > math.pi:
            heading_error -= 2.0 * math.pi
        while heading_error < -math.pi:
            heading_error += 2.0 * math.pi
        if abs(heading_error) > 0.15:
            msg.linear.x = 0.0
            msg.angular.z = self.kp_angular * heading_error
        else:
            msg.linear.x = self.kp_linear * distance
            msg.angular.z = self.kp_angular * heading_error
        self.velocity_publisher.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = WaypointNavigator()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            node.destroy_node()
            rclpy.shutdown()

if __name__ == '__main__':
    main()
