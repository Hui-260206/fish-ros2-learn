from rclpy.node import Node
import rclpy
import cv2
from face_interfaces.srv import FaceDetector
import face_recognition
from ament_index_python.packages import get_package_share_directory
from cv_bridge import CvBridge
import time

class FaceDetectNode(Node):
    def __init__(self):
        super().__init__('face_detect_node')
        self.server = self.create_service(FaceDetector, 'face_detect', self.detect_face)
        self.default_path = get_package_share_directory('demo_python_service') + '/resource/default.jpeg'
        self.bridge = CvBridge()
        self.model = 'hog'
        self.number_of_times_to_upsample = 1

    def detect_face(self, request, response):
        if request.image.data:
            image = self.bridge.imgmsg_to_cv2(request.image)
        else:
            image = cv2.imread(self.default_path)
        self.get_logger().info(f'加载完图片，开始检测人脸')
        start_time = time.time()
        face_locations = face_recognition.face_locations(image, model=self.model, number_of_times_to_upsample=self.number_of_times_to_upsample)
        end_time = time.time()
        self.get_logger().info(f'检测完成，耗时{end_time - start_time}秒')
        response.number = len(face_locations)
        response.time = end_time - start_time

        for top, right, bottom, left in face_locations:
            response.top.append(top)
            response.right.append(right)
            response.bottom.append(bottom)
            response.left.append(left)
        
        return response

def main():
    rclpy.init()
    face_detect_node = FaceDetectNode()
    rclpy.spin(face_detect_node)
    rclpy.shutdown()
