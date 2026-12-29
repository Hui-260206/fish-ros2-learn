from face_interfaces.srv import FaceDetector
from rclpy.node import Node
import rclpy
import cv2
from ament_index_python.packages import get_package_share_directory
from cv_bridge import CvBridge

class FaceDetectClient(Node):
    def __init__(self):
        super().__init__('face_detect_client')
        self.client = self.create_client(FaceDetector,"face_detect") 
        self.bridge = CvBridge()
        self.image_path = get_package_share_directory('demo_python_service') + '/resource/test1.jpeg'
        self.image = cv2.imread(self.image_path)

    def show_result(self, response):
        for i in range(response.number):
            top, right, bottom, left = response.top[i], response.right[i], response.bottom[i], response.left[i]
            cv2.rectangle(self.image, (left, top), (right, bottom), (0, 255, 0), 4)
        cv2.imshow('Face Detection', self.image)
        cv2.waitKey(0)

    def show_result_callback(self, future):
        response = future.result()
        if response is None:
            self.get_logger().error("服务端返回空响应")
            return
        for i in range(response.number):
            top, right, bottom, left = response.top[i], response.right[i], response.bottom[i], response.left[i]
            cv2.rectangle(self.image, (left, top), (right, bottom), (0, 255, 0), 4)
        cv2.imshow('Face Detection', self.image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
        rclpy.shutdown()

    def send_request(self):
        while rclpy.ok() and self.client.wait_for_service(1) is False:
            self.get_logger().info(f"等待服务端上线....")
            
        request = FaceDetector.Request()
        request.image = self.bridge.cv2_to_imgmsg(self.image)
        
        future = self.client.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        response = future.result()
        if response is None:
            self.get_logger().error("服务端返回空响应")
            return
        self.get_logger().info(f"收到响应，共{response.number}个人脸，耗时{response.time}")
        
        self.show_result(response)

    def send_request2(self):
        while rclpy.ok() and self.client.wait_for_service(1) is False:
            self.get_logger().info(f"等待服务端上线....")
            
        request = FaceDetector.Request()
        request.image = self.bridge.cv2_to_imgmsg(self.image)

        self.client.call_async(request).add_done_callback(self.show_result_callback)
        
def main(args=None):
    rclpy.init(args=args) 
    node = FaceDetectClient() 
    node.send_request2()
    rclpy.spin(node)
    rclpy.shutdown() 
