#include <chrono>
#include <memory>
#include <cmath>

#include "rclcpp/rclcpp.hpp"
#include "tf2_ros/transform_broadcaster.h"
#include "geometry_msgs/msg/transform_stamped.hpp"
#include "tf2/LinearMath/Quaternion.h"

using namespace std::chrono_literals;

class WheelTFPublisher : public rclcpp::Node
{
public:
  WheelTFPublisher() : Node("wheel_tf_publisher"), angle_(0.0), dis_(0.0)
  {
    // Create a TF2 broadcaster
    tf_broadcaster_ = std::make_unique<tf2_ros::TransformBroadcaster>(this);

    // Timer to publish at 20 Hz
    timer_ = this->create_wall_timer(
      50ms, std::bind(&WheelTFPublisher::publish_wheel_tf, this));
  }

private:
  void publish_wheel_tf()
  {
    angle_ += 0.05;  // radians per step
    dis_ += 0.01;    // meters per step

    // Left wheel
    geometry_msgs::msg::TransformStamped t_left;
    t_left.header.stamp = this->now();
    t_left.header.frame_id = "base_link";
    t_left.child_frame_id = "left_wheel";
    t_left.transform.translation.x = 0.8;
    t_left.transform.translation.y = 0.6;
    t_left.transform.translation.z = 0.0;

    tf2::Quaternion q_left;
    q_left.setRPY( 0,angle_, 0);  // rotate around X-axis
    t_left.transform.rotation.x = q_left.x();
    t_left.transform.rotation.y = q_left.y();
    t_left.transform.rotation.z = q_left.z();
    t_left.transform.rotation.w = q_left.w();

    tf_broadcaster_->sendTransform(t_left);

    // Right wheel
    geometry_msgs::msg::TransformStamped t_right;
    t_right.header.stamp = this->now();
    t_right.header.frame_id = "base_link";
    t_right.child_frame_id = "right_wheel";
    t_right.transform.translation.x = 0.8;
    t_right.transform.translation.y = -0.6;
    t_right.transform.translation.z = 0.0;

    tf2::Quaternion q_right;
    q_right.setRPY(0,  angle_,0);  // rotate around X-axis
    t_right.transform.rotation.x = q_right.x();
    t_right.transform.rotation.y = q_right.y();
    t_right.transform.rotation.z = q_right.z();
    t_right.transform.rotation.w = q_right.w();
    tf_broadcaster_->sendTransform(t_right);

    geometry_msgs::msg::TransformStamped t_base;
    t_base.header.stamp = this->now();
    t_base.header.frame_id = "odom";
    t_base.child_frame_id = "base_link";
    t_base.transform.translation.x = dis_;
    t_base.transform.translation.y = 0.0;
    t_base.transform.translation.z = 0.0;
    
    tf_broadcaster_->sendTransform(t_base);
  }

  std::unique_ptr<tf2_ros::TransformBroadcaster> tf_broadcaster_;
  rclcpp::TimerBase::SharedPtr timer_;
  double angle_;
  double dis_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<WheelTFPublisher>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}