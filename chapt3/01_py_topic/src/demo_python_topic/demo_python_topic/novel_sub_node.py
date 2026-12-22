import rclpy
from rclpy.node import Node
from example_interfaces.msg import String
import espeakng
import time
from queue import Queue
import threading

class NovelSubNode(Node):
    def __init__(self, node_name = 'novel_sub_node'):
        super().__init__(node_name)
        self.novel_queue = Queue()
        self.novel_sub = self.create_subscription(String, 'novel_topic', self.callback, 10)
        self.speech_thread_ = threading.Thread(target=self.speak_thread)
        self.speech_thread_.start()

    def callback(self, msg: String):
        self.novel_queue.put(msg.data)

    def speak_thread(self):
        speaker = espeakng.Speaker()
        speaker.voice = 'zh'
        while rclpy.ok():
            if not self.novel_queue.empty():
                novel = self.novel_queue.get()
                self.get_logger().info(f'Speak one line novel: {novel}')
                speaker.say(novel)
                speaker.wait()
            else: 
                time.sleep(1)

def main():
    rclpy.init()
    node = NovelSubNode()
    rclpy.spin(node)
    rclpy.shutdown()
