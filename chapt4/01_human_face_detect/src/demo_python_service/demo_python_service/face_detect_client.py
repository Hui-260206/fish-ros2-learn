from face_interfaces.srv import FaceDetector
from rclpy.node import Node, ParameterValue
import rclpy
import cv2
from ament_index_python.packages import get_package_share_directory
from cv_bridge import CvBridge
from rcl_interfaces.srv import SetParameters
from rcl_interfaces.msg import Parameter, ParameterType

class FaceDetectClient(Node):
    def __init__(self):
        super().__init__('face_detect_client')
        self.client = self.create_client(FaceDetector,"face_detect") 
        self.bridge = CvBridge()
        self.image_path = get_package_share_directory('demo_python_service') + '/resource/test1.jpeg'
        self.image = cv2.imread(self.image_path)

    def call_set_parameters(self, parameters):
        """
        调用设置参数服务
        :param parameters: 参数列表，每个参数为{'name': '参数名', 'value': 参数值}
        """
        # 创建参数设置客户端，等待服务端上线
        client = self.create_client(SetParameters, "/face_detect_node/set_parameters")
        while not client.wait_for_service(1):
            self.get_logger().info(f"等待参数设置服务端上线....")
        
        # 构建参数设置请求
        request = SetParameters.Request()
        request.parameters = parameters
        
        # 发送参数设置请求
        future = client.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        response = future.result()
        return response

    def update_detect_model(self, model):
        param = Parameter()
        param.name = "face_model"

        new_model_value = ParameterValue()
        new_model_value.string_value = model
        new_model_value.type = ParameterType.PARAMETER_STRING
        param.value = new_model_value

        response = self.call_set_parameters([param])
        for result in response.results:
            if result.successful:
                self.get_logger().info(f"设置参数{param.name}为{model}成功")
            else:
                self.get_logger().error(f"设置参数失败, 原因为：{result.reason}")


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
        
        #self.show_result(response)

    def send_request2(self):
        while rclpy.ok() and self.client.wait_for_service(1) is False:
            self.get_logger().info(f"等待服务端上线....")
            
        request = FaceDetector.Request()
        request.image = self.bridge.cv2_to_imgmsg(self.image)

        self.client.call_async(request).add_done_callback(self.show_result_callback)
        
def main(args=None):
    rclpy.init(args=args) 
    node = FaceDetectClient() 
    node.update_detect_model("hog")
    node.send_request()
    node.update_detect_model("cnn")
    node.send_request()
    rclpy.spin(node)
    rclpy.shutdown() 
