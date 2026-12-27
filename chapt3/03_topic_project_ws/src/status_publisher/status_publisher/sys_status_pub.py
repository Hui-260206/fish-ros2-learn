import socket
import psutil
import rclpy
from rclpy.node import Node
from status_interfaces.msg import SystemStatus


class SysStatusPub(Node):

    def __init__(self):
        super().__init__('sys_status_pub')
        self.publisher = self.create_publisher(SystemStatus, 'sys_status', 10)
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.last_net_io = psutil.net_io_counters()
        self.last_time = self.get_clock().now()

    def timer_callback(self):
        now = self.get_clock().now()

        cpu_percent = psutil.cpu_percent()
        memory_info = psutil.virtual_memory()

        net_io = psutil.net_io_counters()
        elapsed = (now - self.last_time).nanoseconds / 1e9
        if elapsed > 0:
            net_sent = (net_io.bytes_sent - self.last_net_io.bytes_sent) / elapsed / 1024.0
            net_recv = (net_io.bytes_recv - self.last_net_io.bytes_recv) / elapsed / 1024.0
        else:
            net_sent = 0.0
            net_recv = 0.0
        self.last_net_io = net_io
        self.last_time = now

        status = SystemStatus()
        status.stamp = now.to_msg()
        status.host_name = socket.gethostname()
        status.cpu_percent = float(cpu_percent)
        status.memory_percent = float(memory_info.percent)
        status.memory_total = float(memory_info.total) / 1024.0 / 1024.0
        status.memory_available = float(memory_info.available) / 1024.0 / 1024.0
        status.net_sent = float(net_sent)
        status.net_recv = float(net_recv)

        self.publisher.publish(status)
        self.get_logger().info(
            f'主机名: {status.host_name}, CPU: {status.cpu_percent:.1f}%, '
            f'内存: {status.memory_percent:.1f}% '
            f'({status.memory_available:.1f}/{status.memory_total:.1f} MB), '
            f'网络发送: {status.net_sent:.1f} KB/s, 接收: {status.net_recv:.1f} KB/s'
        )


def main(args=None):
    rclpy.init(args=args)
    node = SysStatusPub()
    rclpy.spin(node)
    rclpy.shutdown()