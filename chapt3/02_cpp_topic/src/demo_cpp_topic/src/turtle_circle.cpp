#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include <chrono>
using namespace std::chrono_literals;

class TurtleCircle : public rclcpp::Node
{
private:
    rclcpp::TimerBase::SharedPtr timer_;
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr twist_publisher_;
public:
    explicit TurtleCircle(const std::string& node_name): Node(node_name)
    {
        twist_publisher_ = create_publisher<geometry_msgs::msg::Twist>("turtle1/cmd_vel", 10);
        timer_ = create_wall_timer(2000ms, std::bind(&TurtleCircle::timer_callback, this));
    }

private:
    void timer_callback()
    {
        auto msg = geometry_msgs::msg::Twist();
        msg.linear.x = 2.0;
        msg.angular.z = 1.0;
        twist_publisher_->publish(msg);
    }
};

int main(int argc, char** argv)
{
    rclcpp::init(argc, argv);
    auto turtle_circle = std::make_shared<TurtleCircle>("turtle_circle_node");
    rclcpp::spin(turtle_circle);
    rclcpp::shutdown();
    return 0;
}

