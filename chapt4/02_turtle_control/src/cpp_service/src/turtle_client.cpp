#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "turtlesim/msg/pose.hpp"
#include <chrono>
#include <cstdint>
#include "turtle_interfaces/srv/patrol.hpp"
using namespace std::chrono_literals;
using Patrol = turtle_interfaces::srv::Patrol;

class TurtleClient : public rclcpp::Node {
public:
    // 构造函数,有一个参数为节点名称
    TurtleClient(std::string name) : Node(name) {
        // 创建客户端
        client_ = this->create_client<Patrol>("patrol");
        timer = this->create_wall_timer(10s, [this]() {
            send_request();
        });
        srand(time(NULL));
    }

    void send_request() {

        // 1.等待服务端上线
        while (!client_->wait_for_service(std::chrono::seconds(1))) {
            //等待时检测rclcpp的状态
            if (!rclcpp::ok()) {
                RCLCPP_ERROR(this->get_logger(), "等待服务的过程中被打断...");
                return;
            }
            RCLCPP_INFO(this->get_logger(), "等待服务端上线中");
        }

        // 2.构造请求的
        auto request = std::make_shared<Patrol::Request>();
        request->target_x = rand() % 15;
        request->target_y = rand() % 15;

        RCLCPP_INFO(this->get_logger(), "巡逻目标：%f, %f", request->target_x, request->target_y);

        // 3.发送异步请求，然后等待返回，返回时调用回调函数
        client_->async_send_request(request, std::bind(&TurtleClient::result_callback_, this, std::placeholders::_1));
    };

private:
    // 声明客户端
    rclcpp::Client<Patrol>::SharedPtr client_;
    rclcpp::TimerBase::SharedPtr timer;

    void result_callback_(
        rclcpp::Client<Patrol>::SharedFuture
        result_future) {
        auto response = result_future.get();
        if (response->result == Patrol::Response::SUCCESS) {
            RCLCPP_INFO(this->get_logger(), "巡逻成功");
        } else {
            RCLCPP_ERROR(this->get_logger(), "巡逻失败");
        }
    }
};

int main(int argc, char *argv[]) {
    rclcpp::init(argc, argv);
    auto node = std::make_shared<TurtleClient>("turtle_client");
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}