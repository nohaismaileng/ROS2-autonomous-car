#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist_stamped.hpp"
#include "std_msgs/msg/float64_multi_array.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "tf2/LinearMath/Quaternion.h"
#include "tf2_ros/transform_broadcaster.h"
#include "geometry_msgs/msg/transform_stamped.hpp"
#include <chrono>
#include <cmath>
#include <memory>

using namespace std::chrono_literals;

class DiffDriveController : public rclcpp::Node
{
public:
  DiffDriveController() : Node("diff_drive_controller"), x_(0.0), y_(0.0), theta_(0.0),
                          left_wheel_angle_(0.0), right_wheel_angle_(0.0)
  {
    // Parameters
    this->declare_parameter("wheel_radius", 0.4);
    this->declare_parameter("wheel_separation", 1.2);

    wheel_radius_ = this->get_parameter("wheel_radius").as_double();
    wheel_separation_ = this->get_parameter("wheel_separation").as_double();

    RCLCPP_INFO(this->get_logger(),
                "wheel_radius=%.3f, wheel_separation=%.3f",
                wheel_radius_, wheel_separation_);

    // Publisher (wheel velocities)
    wheel_pub_ = this->create_publisher<std_msgs::msg::Float64MultiArray>(
        "/wheel_controller/commands", 10);

    // Subscriber (cmd_vel)
    cmd_sub_ = this->create_subscription<geometry_msgs::msg::TwistStamped>(
        "/cmd_vel", 10,
        std::bind(&DiffDriveController::cmdCallback, this, std::placeholders::_1));

    // Odometry publisher
    odom_pub_ = this->create_publisher<nav_msgs::msg::Odometry>("/odom", 10);

    // TF broadcaster
    tf_broadcaster_ = std::make_unique<tf2_ros::TransformBroadcaster>(this);

    // Timer for odometry integration and TF publishing
    timer_ = this->create_wall_timer(
        20ms, std::bind(&DiffDriveController::updateOdometry, this));
  }

private:
  void cmdCallback(const geometry_msgs::msg::TwistStamped::SharedPtr msg)
  {
    double v = msg->twist.linear.x;
    double w = msg->twist.angular.z;

    // Convert to wheel velocities
    w_r_ = (v + (wheel_separation_ / 2.0) * w) / wheel_radius_;
    w_l_ = (v - (wheel_separation_ / 2.0) * w) / wheel_radius_;

    std_msgs::msg::Float64MultiArray out;
    out.data = { w_l_, w_r_ };

    wheel_pub_->publish(out);
  }

  void updateOdometry()
  {
    // Time step
    double dt = 0.02; // 50 Hz timer

    // Robot velocities
    double v = wheel_radius_ * (w_r_ + w_l_) / 2.0;
    double omega = wheel_radius_ * (w_r_ - w_l_) / wheel_separation_;

    // Integrate pose
    x_ += v * std::cos(theta_) * dt;
    y_ += v * std::sin(theta_) * dt;
    theta_ += omega * dt;

    // Broadcast base_link TF
    geometry_msgs::msg::TransformStamped odom_tf;
    odom_tf.header.stamp = this->get_clock()->now();
    odom_tf.header.frame_id = "odom";
    odom_tf.child_frame_id = "base_link";
    odom_tf.transform.translation.x = x_;
    odom_tf.transform.translation.y = y_;
    odom_tf.transform.translation.z = 0.0;

    tf2::Quaternion q;
    q.setRPY(0, 0, theta_);
    odom_tf.transform.rotation.x = q.x();
    odom_tf.transform.rotation.y = q.y();
    odom_tf.transform.rotation.z = q.z();
    odom_tf.transform.rotation.w = q.w();

    tf_broadcaster_->sendTransform(odom_tf);

    // Update wheel angles
    left_wheel_angle_ += w_l_ * dt;
    right_wheel_angle_ += w_r_ * dt;

    // Publish left wheel TF
    geometry_msgs::msg::TransformStamped left_tf;
    left_tf.header.stamp = this->get_clock()->now();
    left_tf.header.frame_id = "base_link";
    left_tf.child_frame_id = "left_wheel";
    left_tf.transform.translation.x = 0.8;
    left_tf.transform.translation.y = wheel_separation_ / 2.0;
    left_tf.transform.translation.z = 0.0;
    tf2::Quaternion ql;
    ql.setRPY(0,left_wheel_angle_,  0); // rotate around X
    left_tf.transform.rotation.x = ql.x();
    left_tf.transform.rotation.y = ql.y();
    left_tf.transform.rotation.z = ql.z();
    left_tf.transform.rotation.w = ql.w();

    // Publish right wheel TF
    geometry_msgs::msg::TransformStamped right_tf;
    right_tf.header.stamp = this->get_clock()->now();
    right_tf.header.frame_id = "base_link";
    right_tf.child_frame_id = "right_wheel";
    right_tf.transform.translation.x = 0.8;
    right_tf.transform.translation.y = -wheel_separation_ / 2.0;
    right_tf.transform.translation.z = 0.0;
    tf2::Quaternion qr;
    qr.setRPY(0,right_wheel_angle_,  0); // rotate around X
    right_tf.transform.rotation.x = qr.x();
    right_tf.transform.rotation.y = qr.y();
    right_tf.transform.rotation.z = qr.z();
    right_tf.transform.rotation.w = qr.w();

    tf_broadcaster_->sendTransform(left_tf);
    tf_broadcaster_->sendTransform(right_tf);

    // Publish /odom topic
    nav_msgs::msg::Odometry odom_msg;
    odom_msg.header.stamp = this->get_clock()->now();
    odom_msg.header.frame_id = "odom";
    odom_msg.child_frame_id = "base_link";
    odom_msg.pose.pose.position.x = x_;
    odom_msg.pose.pose.position.y = y_;
    odom_msg.pose.pose.position.z = 0.0;
    odom_msg.pose.pose.orientation.x = q.x();
    odom_msg.pose.pose.orientation.y = q.y();
    odom_msg.pose.pose.orientation.z = q.z();
    odom_msg.pose.pose.orientation.w = q.w();
    odom_msg.twist.twist.linear.x = v;
    odom_msg.twist.twist.angular.z = omega;

    odom_pub_->publish(odom_msg);
  }

  // Parameters
  double wheel_radius_;
  double wheel_separation_;

  // Wheel velocities
  double w_l_ = 0.0;
  double w_r_ = 0.0;

  // Robot pose
  double x_, y_, theta_;

  // Wheel angles
  double left_wheel_angle_;
  double right_wheel_angle_;

  // ROS interfaces
  rclcpp::Subscription<geometry_msgs::msg::TwistStamped>::SharedPtr cmd_sub_;
  rclcpp::Publisher<std_msgs::msg::Float64MultiArray>::SharedPtr wheel_pub_;
  rclcpp::Publisher<nav_msgs::msg::Odometry>::SharedPtr odom_pub_;
  std::shared_ptr<tf2_ros::TransformBroadcaster> tf_broadcaster_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char **argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<DiffDriveController>());
  rclcpp::shutdown();
  return 0;
}