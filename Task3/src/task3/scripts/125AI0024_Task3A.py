#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import math

class HorizontalInfinityTracer(Node):

    def __init__(self):
        super().__init__('infinity_path_tracer')
        self.velocity_publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.timer_period = 0.01
        self.timer = self.create_timer(self.timer_period, self.timer_callback)
        self.linear_speed = 2.5
        self.radius = 1.8
        self.angular_speed = self.linear_speed / self.radius
        self.time_to_turn_90 = (math.pi / 2) / self.angular_speed
        self.time_per_circle = (2 * math.pi) / self.angular_speed
        self.phase1_end = self.time_to_turn_90 - 0.04
        self.phase2_end = self.phase1_end + self.time_per_circle - 0.08
        self.phase3_end = self.phase2_end + self.time_per_circle - 0.08
        self.phase4_end = self.phase3_end + self.time_to_turn_90 - 0.04
        self.start_time = self.get_clock().now().nanoseconds / 1e9

    def timer_callback(self):
        current_time = self.get_clock().now().nanoseconds / 1e9
        elapsed = current_time - self.start_time
        msg = Twist()
        if elapsed < self.phase1_end:
            msg.linear.x = 0.0
            msg.angular.z = self.angular_speed
        elif elapsed < self.phase2_end:
            msg.linear.x = self.linear_speed
            msg.angular.z = self.angular_speed
        elif elapsed < self.phase3_end:
            msg.linear.x = self.linear_speed
            msg.angular.z = -self.angular_speed
        elif elapsed < self.phase4_end:
            msg.linear.x = 0.0
            msg.angular.z = -self.angular_speed
        else:
            msg.linear.x = 0.0
            msg.angular.z = 0.0
            self.velocity_publisher.publish(msg)
            self.timer.cancel()
            rclpy.shutdown()
            return
        self.velocity_publisher.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = HorizontalInfinityTracer()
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
