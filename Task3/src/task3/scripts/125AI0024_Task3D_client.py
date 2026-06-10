#!/usr/bin/env python3

import sys
import rclpy
from rclpy.node import Node
from task3.srv import PrimeFactors

class PrimeFactorsClient(Node):

    def __init__(self):
        super().__init__('prime_factors_client')
        self.cli = self.create_client(PrimeFactors, 'prime_factors')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available, waiting again...')
        self.req = PrimeFactors.Request()

    def send_request(self, num):
        self.req.number = num
        self.future = self.cli.call_async(self.req)
        rclpy.spin_until_future_complete(self, self.future)
        return self.future.result()

def main(args=None):
    rclpy.init(args=args)
    if len(sys.argv) < 2:
        num = 84
    else:
        try:
            num = int(sys.argv[1])
        except ValueError:
            num = 84
    node = PrimeFactorsClient()
    response = node.send_request(num)
    node.get_logger().info(f'Requested number: {num}')
    node.get_logger().info(f'Prime factors returned: {response.factors}')
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
