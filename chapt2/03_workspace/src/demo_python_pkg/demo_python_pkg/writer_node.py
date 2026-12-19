import rclpy
from rclpy.node import Node
from demo_python_pkg.person_node import PersonNode

class WriterNode(PersonNode):
    def __init__(self, book):
        super().__init__('writer_node')
        self.get_logger().info('Hello writer!')
        self.book = book
        
    def write(self):
        self.get_logger().info(f'I am writing {self.book}')

def main():
    rclpy.init()
    node = WriterNode('Python for ROS2')
    node.write()
    rclpy.spin(node)
    rclpy.shutdown()