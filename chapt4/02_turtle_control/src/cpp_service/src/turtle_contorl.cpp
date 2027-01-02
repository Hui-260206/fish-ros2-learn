#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "turtlesim/msg/pose.hpp"
#include <chrono>
#include <cstdint>
#include "turtle_interfaces/srv/patrol.hpp"
using namespace std::chrono_literals;
using Patrol = turtle_interfaces::srv::Patrol;

class TurtleControl : public rclcpp::Node
{
private:
    rclcpp::Subscription<turtlesim::msg::Pose>::SharedPtr pose_subscription_;
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr velocity_publisher_;
    rclcpp::Service<turtle_interfaces::srv::Patrol>::SharedPtr patrol_service_;
    double target_x_{1.0};
    double target_y_{1.0};
    double k_{1.0};
    double max_speed{3.0};
public:
    explicit TurtleControl(const std::string& node_name): Node(node_name)
    {
        velocity_publisher_ = create_publisher<geometry_msgs::msg::Twist>("turtle1/cmd_vel", 10);
        pose_subscription_ = create_subscription<turtlesim::msg::Pose>("turtle1/pose", 10, std::bind(&TurtleControl::pose_callback, this, std::placeholders::_1));
        patrol_service_ = create_service<turtle_interfaces::srv::Patrol>(
            "patrol", 
            [&](const Patrol::Request::SharedPtr request, Patrol::Response::SharedPtr response)
            {
                if ((request->target_x > 0.0 && request->target_x < 12.0f) && 
                    (request->target_y > 0.0 && request->target_y < 12.0f))
                {
                    target_x_ = request->target_x;
                    target_y_ = request->target_y;
                    response->result =  Patrol::Response::SUCCESS;
                } else {
                    response->result =  Patrol::Response::FAIL;
                }
            }
        );
    }

private:
    void pose_callback(const turtlesim::msg::Pose::SharedPtr pose)
    {
        auto message = geometry_msgs::msg::Twist();

        // 计算当前位置到目标位置的向量
        double current_x = pose->x;
        double current_y = pose->y;
        RCLCPP_INFO(this->get_logger(), "Received pose: %f, %f, %f", current_x, current_y, pose->theta);
        
        // 计算距离 和 角度
        double distance = std::sqrt((current_x - target_x_) * (current_x - target_x_) + (current_y - target_y_) * (current_y - target_y_));
        double angle = std::atan2( target_y_ - current_y, target_x_ - current_x) - pose->theta;

        // 控制逻辑
        if (distance > 0.1)
        {
            if (fabs(angle) > 0.2)
            {  
                message.angular.z = fabs(angle);
            }
            else
            {
                message.linear.x = k_ * distance;
            }
        }
        
        if (message.linear.x > max_speed)
        {
            message.linear.x = max_speed;
        }

        velocity_publisher_->publish(message);
    }
};

int main(int argc, char** argv)
{
    rclcpp::init(argc, argv);
    auto turtle_control = std::make_shared<TurtleControl>("turtle_control_node");
    rclcpp::spin(turtle_control);
    rclcpp::shutdown();
    return 0;
}