#ifndef CUSTOM_JOINT_PUB_H
#define CUSTOM_JOINT_PUB_H

// ROS2 migration (Jazzy): roscpp -> rclcpp
#include "rclcpp/rclcpp.hpp"
#include "sensor_msgs/msg/joint_state.hpp"
#include "std_msgs/msg/float64_multi_array.hpp"
#include <Eigen/Dense>

typedef Eigen::Matrix<double, 6, 1> JointStateVector;

// Methods
void send_des_jstate(const JointStateVector & joint_pos);
JointStateVector secondOrderFilter(
  const JointStateVector & input, const double rate, const double settling_time);

// Variables
inline JointStateVector q_des = JointStateVector::Zero();
inline JointStateVector q_des0 = JointStateVector::Zero();
inline JointStateVector qd_des = JointStateVector::Zero();
inline JointStateVector tau_ffwd = JointStateVector::Zero();
inline JointStateVector filter_1 = JointStateVector::Zero();
inline JointStateVector filter_2 = JointStateVector::Zero();

inline double loop_time = 0.;
inline double loop_frequency = 1000.;

// ROS2 node + publishers (defined in the .cpp)
extern rclcpp::Node::SharedPtr node;
extern rclcpp::Publisher<sensor_msgs::msg::JointState>::SharedPtr pub_des_jstate;
extern rclcpp::Publisher<std_msgs::msg::Float64MultiArray>::SharedPtr pub_des_jstate_position;

inline sensor_msgs::msg::JointState jointState_msg_torque;
inline std_msgs::msg::Float64MultiArray jointState_msg_position;

inline std::string control_type;

#endif
