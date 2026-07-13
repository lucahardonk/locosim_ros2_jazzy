/**
 * @file controller.h
 * @author Gennaro Raiola, Michele Focchi
 * @date 12 June, 2018
 * @brief Ros impedance controller.
 *
 * ROS2 migration (Jazzy Jalisco):
 *   ros_control  ->  ros2_control
 *   controller_interface::MultiInterfaceController<EffortJointInterface>
 *       -> controller_interface::ControllerInterface (lifecycle based)
 *   hardware_interface::JointHandle
 *       -> hardware_interface::LoanedCommandInterface / LoanedStateInterface
 */

#ifndef ROS_IMPEDANCE_CONTROLLER__CONTROLLER_H
#define ROS_IMPEDANCE_CONTROLLER__CONTROLLER_H

#include <memory>
#include <string>
#include <vector>

// ROS2
#include "rclcpp/rclcpp.hpp"
#include "rclcpp_lifecycle/state.hpp"

// ros2_control
#include "controller_interface/controller_interface.hpp"
#include "hardware_interface/loaned_command_interface.hpp"
#include "hardware_interface/loaned_state_interface.hpp"

// messages / services
#include "sensor_msgs/msg/joint_state.hpp"
#include "ros_impedance_controller/msg/effort_pid.hpp"
#include "ros_impedance_controller/srv/set_pids.hpp"

// Eigen
#include <Eigen/Dense>

namespace ros_impedance_controller
{

class Controller : public controller_interface::ControllerInterface
{
public:
  Controller();
  ~Controller() override = default;

  /** @brief Declare the command interfaces (effort) required by this controller. */
  controller_interface::InterfaceConfiguration command_interface_configuration() const override;

  /** @brief Declare the state interfaces (position, velocity) required by this controller. */
  controller_interface::InterfaceConfiguration state_interface_configuration() const override;

  /** @brief Read-only initialization: declare parameters. */
  controller_interface::CallbackReturn on_init() override;

  /** @brief Read parameters (joints, gains, home) and create ROS interfaces. */
  controller_interface::CallbackReturn on_configure(
    const rclcpp_lifecycle::State & previous_state) override;

  /** @brief Grab the loaned hardware interfaces. */
  controller_interface::CallbackReturn on_activate(
    const rclcpp_lifecycle::State & previous_state) override;

  /** @brief Release the loaned hardware interfaces. */
  controller_interface::CallbackReturn on_deactivate(
    const rclcpp_lifecycle::State & previous_state) override;

  /** @brief Control loop, called at the controller_manager update rate. */
  controller_interface::return_type update(
    const rclcpp::Time & time, const rclcpp::Duration & period) override;

private:
  // ---- callbacks ----
  void commandCallback(const sensor_msgs::msg::JointState::SharedPtr msg);
  void setPidsCallback(
    const std::shared_ptr<ros_impedance_controller::srv::SetPids::Request> req,
    std::shared_ptr<ros_impedance_controller::srv::SetPids::Response> res);

  // ---- ROS2 interfaces ----
  rclcpp::Subscription<sensor_msgs::msg::JointState>::SharedPtr command_sub_;
  rclcpp::Publisher<ros_impedance_controller::msg::EffortPid>::SharedPtr effort_pid_pub_;
  rclcpp::Service<ros_impedance_controller::srv::SetPids>::SharedPtr set_pids_srv_;

  // ---- loaned hardware interfaces (ordered like joint_names_) ----
  std::vector<std::reference_wrapper<hardware_interface::LoanedCommandInterface>>
    joint_effort_command_;
  std::vector<std::reference_wrapper<hardware_interface::LoanedStateInterface>>
    joint_position_state_;
  std::vector<std::reference_wrapper<hardware_interface::LoanedStateInterface>>
    joint_velocity_state_;

  /** @brief Joint names */
  std::vector<std::string> joint_names_;

  /** @brief Desired joint efforts (feed-forward) */
  Eigen::VectorXd des_joint_efforts_;
  /** @brief Desired joint positions */
  Eigen::VectorXd des_joint_positions_;
  /** @brief Old integral action */
  Eigen::VectorXd integral_action_old_;
  /** @brief Desired joint velocities */
  Eigen::VectorXd des_joint_velocities_;
  /** @brief Proportional action */
  Eigen::VectorXd proportional_action_;
  /** @brief Integral action */
  Eigen::VectorXd integral_action_;
  /** @brief Derivative action */
  Eigen::VectorXd derivative_action_;

  /** @brief Actual P value for the joints PID controller */
  std::vector<double> joint_p_gain_;
  /** @brief Actual I value for the joints PID controller */
  std::vector<double> joint_i_gain_;
  /** @brief Actual D value for the joints PID controller */
  std::vector<double> joint_d_gain_;

  std::vector<std::string> joint_type_;
  Eigen::VectorXd measured_joint_position_;
  Eigen::VectorXd measured_joint_velocity_;
  Eigen::VectorXd joint_positions_old_;

  /** @brief Desired joint efforts computed by the PIDs */
  Eigen::VectorXd des_joint_efforts_pids_;

  /** @brief Discrete implementation variables */
  Eigen::VectorXd error_;
  Eigen::VectorXd error1_;
  Eigen::VectorXd T_d_, T_i_;
  Eigen::VectorXd use_integral_action_;
  const int N_ = 8;
  double Ts_ = 0.;

  bool verbose_ = false;
  bool discrete_implementation_ = false;
  std::string robot_name_;
};

}  // namespace ros_impedance_controller

#endif  // ROS_IMPEDANCE_CONTROLLER__CONTROLLER_H
