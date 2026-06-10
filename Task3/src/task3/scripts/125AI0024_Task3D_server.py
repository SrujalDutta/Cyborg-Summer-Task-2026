#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from task3.srv import PrimeFactors
import math

class PrimeFactorsServer(Node):

    def __init__(self):
        super().__init__("prime_factors_server")
        self.srv = self.create_service(
            PrimeFactors,
            "prime_factors",
            self.compute_factors_callback
        )

    def compute_factors_callback(self, request, response):
        n = request.number
        factors = []
        if n < 2:
            response.factors = factors
            return response
        while n % 2 == 0:
            factors.append(2)
            n //= 2
        for i in range(3, int(math.isqrt(n)) + 1, 2):
            while n % i == 0:
                factors.append(i)
                n //= i
        if n > 1:
            factors.append(n)
        response.factors = factors
        return response

def main(args=None):
    rclpy.init(args=args)
    node = PrimeFactorsServer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            node.destroy_node()
            rclpy.shutdown()

if __name__ == "__main__":
    main()
