#include "rclcpp/rclcpp.hpp"

class PersonNode : public rclcpp::Node
{
    std::string _node_name;
    int _age;
public:
    PersonNode(const std::string& node_name, int age) : Node(node_name), _node_name(node_name), _age(age)
    {
        RCLCPP_INFO(get_logger(), "你好！%s", _node_name.c_str());
    }

    void eat(const std::string& food)
    {
        RCLCPP_INFO(get_logger(), "我是%s，今年%d岁， 正在吃 %s", _node_name.c_str(), _age, food.c_str());
    }
};

int main(int argc, char *argv[])
{
    rclcpp::init(argc, argv);
    auto node = std::make_shared<PersonNode>("my_cpp_first_node", 18);
    node->eat("鱼香肉丝");
    //RCLCPP_INFO(node->get_logger(), "我是%s，今年%d岁", _node_name.c_str(), _age);
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}