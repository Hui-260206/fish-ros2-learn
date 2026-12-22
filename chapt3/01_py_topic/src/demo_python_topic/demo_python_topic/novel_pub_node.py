import rclpy
from rclpy.node import Node
import requests
from queue import Queue
from example_interfaces.msg import String

class NovelPubNode(Node):
    def __init__(self, node_name = 'novel_pub_node'):
        super().__init__(node_name)
        self.novel_queue = Queue()
        self.novel_pub = self.create_publisher(String, 'novel_topic', 10)
        self.timer = self.create_timer(5, self.timer_callback)

    def timer_callback(self):
        if not self.novel_queue.empty():
            novel = self.novel_queue.get()
            msg = String()
            msg.data = novel
            self.novel_pub.publish(msg)
            self.get_logger().info(f'Publish one line novel: {novel}')

    def download_novel(self, url: str):
        response = requests.get(url)
        response.encoding = 'utf-8'
        self.get_logger().info(f'Finish Download novel from {url}')
        for line in response.text.splitlines():
            self.novel_queue.put(line)

def main():
    rclpy.init()
    node = NovelPubNode()
    node.download_novel('http://localhost:8000/novel3.txt')
    rclpy.spin(node)
    rclpy.shutdown()