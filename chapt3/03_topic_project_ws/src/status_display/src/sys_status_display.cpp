#include <QApplication>
#include <QGridLayout>
#include <QLabel>
#include <QMetaObject>
#include <QProgressBar>
#include <QString>
#include <QWidget>

#include "status_interfaces/msg/system_status.hpp"
#include <rclcpp/rclcpp.hpp>

#include <cmath>
#include <sstream>
#include <thread>

using SystemStatus = status_interfaces::msg::SystemStatus;

class SysStatusDisplay : public rclcpp::Node {
public:
  SysStatusDisplay() : rclcpp::Node("sys_status_display") {
    subscription_ = this->create_subscription<SystemStatus>(
        "sys_status", 10, [this](const SystemStatus::SharedPtr msg) {
          label_->setText(updateStatus(msg));
        });
    label_ = new QLabel(updateStatus(std::make_shared<SystemStatus>()));
    label_->show();
  }

private:
  QString updateStatus(const SystemStatus::SharedPtr msg) {
    std::stringstream ss;
    ss << "============ System Status ============" << std::endl;
    ss << "Timestamp: \t" << msg->stamp.sec << "\ts" << std::endl;
    ss << "CPU Percent: \t" << msg->cpu_percent << "\t%" << std::endl;
    ss << "Memory Percent: \t" << msg->memory_percent << "\t%" << std::endl;
    ss << "Memory Total: \t" << msg->memory_total << "\tMB" << std::endl;
    ss << "Memory Free: \t" << msg->memory_available << "\tMB" << std::endl;
    ss << "Net Sent: \t" << msg->net_sent << "\tMB" << std::endl;
    ss << "Net Recv: \t" << msg->net_recv << "\tMB" << std::endl;
    ss << "=======================================" << std::endl;
    return QString::fromStdString(ss.str());
  }

  QLabel *label_;
  rclcpp::Subscription<SystemStatus>::SharedPtr subscription_;
};

int main(int argc, char *argv[]) {
  rclcpp::init(argc, argv);
  QApplication app(argc, argv);

  auto node = std::make_shared<SysStatusDisplay>();

  std::thread ros_thread([node]() { rclcpp::spin(node); });
  ros_thread.detach();
  int ret = app.exec();
  rclcpp::shutdown();
  return ret;
}