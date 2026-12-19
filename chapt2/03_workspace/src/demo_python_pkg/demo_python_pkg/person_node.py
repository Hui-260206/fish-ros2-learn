import rclpy
from rclpy.node import Node

class PersonNode(Node):
    def __init__(self, name = 'person_node'):
        super().__init__(name)
        self.get_logger().info(f'Hello {name}!')
        self.name = name

    def eat(self):
        self.get_logger().info('I am eating!')

def main():
    rclpy.init()
    node = PersonNode('helixschen')
    node.eat()
    rclpy.spin(node)
    rclpy.shutdown()
        