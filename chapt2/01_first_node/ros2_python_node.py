import rclpy
from rclpy.node import Node

class main():
    rclpy.init()
    node = Node('my_python_first_node')
    node.get_logger().info('Hello world!')
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()