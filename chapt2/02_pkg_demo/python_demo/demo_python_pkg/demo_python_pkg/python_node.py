import rclpy
from rclpy.node import Node

class main():
    rclpy.init()
    node = Node('my_python_second_node')
    node.get_logger().info("Hello World!")
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()