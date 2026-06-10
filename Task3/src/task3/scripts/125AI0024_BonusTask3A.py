#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import math

class ArchimedeanSpiralTracer(Node):

    def __init__(self):
        super().__init__('archimedean_spiral_tracer')
        self.velocity_publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.timer_period = 0.05
        self.timer = self.create_timer(self.timer_period, self.timer_callback)
        self.linear_speed = 1.2
        self.b = 0.12
        self.start_time = self.get_clock().now().nanoseconds / 1e9
        self.max_duration = 24.0

    def timer_callback(self):
        current_time = self.get_clock().now().nanoseconds / 1e9
        elapsed = current_time - self.start_time
        msg = Twist()
        if elapsed < self.max_duration:
            theta = math.sqrt((2 * self.linear_speed * elapsed) / self.b)
            radius = self.b * theta
            if radius > 0:
                msg.linear.x = self.linear_speed
                msg.angular.z = self.linear_speed / radius
            else:
                msg.linear.x = self.linear_speed
                msg.angular.z = 0.0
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
    node = ArchimedeanSpiralTracer()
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
