/**
 * @file controller.cpp
 * @author Gennaro Raiola, Michele Focchi
 * @date 12 June, 2018
 * @brief Ros impedance controller.
 *
 * ROS2 migration (Jazzy Jalisco): rewritten as a ros2_control
 * controller_interface::ControllerInterface. The PID / impedance maths is kept
 * identical to the ROS1 (ros_control) implementation.
 */

#include "ros_impedance_controller/controller.h"

#include <algorithm>
#include <cstring>
#include <cmath>
#include <functional>
#include <limits>

#include "hardware_interface/types/hardware_interface_type_values.hpp"
#include "pluginlib/class_list_macros.hpp"

namespace ros_impedance_controller
{

const std::string red("\033[0;31m");
const std::string green("\033[1;32m");
const std::string yellow("\033[1;33m");
const std::string cyan("\033[0;36m");
const std::string magenta("\033[0;35m");
const std::string reset("\033[0m");

Controller::Controller()
: controller_interface::ControllerInterface()
{
}

controller_interface::CallbackReturn Controller::on_init()
{
  // Declare the parameters that are read in on_configure(). Per-joint gains are
  // declared lazily in on_configure() once the joint list is known.
  try {
    auto_declare<std::vector<std::string>>("joints", std::vector<std::string>());
    auto_declare<bool>("pid_discrete_implementation", false);
    auto_declare<bool>("verbose", false);
    auto_declare<std::string>("robot_name", std::string());
  } catch (const std::exception & e) {
    RCLCPP_ERROR(get_node()->get_logger(), "Exception during on_init: %s", e.what());
    return controller_interface::CallbackReturn::ERROR;
  }
  return controller_interface::CallbackReturn::SUCCESS;
}

controller_interface::CallbackReturn Controller::on_configure(
  const rclcpp_lifecycle::State & /*previous_state*/)
{
  auto node = get_node();
  RCLCPP_INFO(
    node->get_logger(), "%sROS_IMPEDANCE CONTROLLER: Initialize Ros Impedance Controller%s",
    cyan.c_str(), reset.c_str());

  // --- Load joint list ---
  joint_names_ = node->get_parameter("joints").as_string_array();
  if (joint_names_.empty()) {
    RCLCPP_ERROR(node->get_logger(), "No joints given (parameter 'joints' is empty).");
    return controller_interface::CallbackReturn::ERROR;
  }
  RCLCPP_INFO(
    node->get_logger(), "%sFound %zu joints%s", green.c_str(), joint_names_.size(), reset.c_str());

  discrete_implementation_ = node->get_parameter("pid_discrete_implementation").as_bool();
  verbose_ = node->get_parameter("verbose").as_bool();
  robot_name_ = node->get_parameter("robot_name").as_string();
  if (discrete_implementation_) {
    RCLCPP_INFO(
      node->get_logger(), "%sDiscrete implementation of PID control! (lower the gains)%s",
      green.c_str(), reset.c_str());
  } else {
    RCLCPP_INFO(
      node->get_logger(), "%sContinuous implementation of PID control!%s",
      green.c_str(), reset.c_str());
  }

  const std::size_t n = joint_names_.size();

  // Resize the variables
  des_joint_positions_.setZero(n);
  integral_action_old_.setZero(n);
  des_joint_velocities_.setZero(n);
  des_joint_efforts_.setZero(n);
  des_joint_efforts_pids_.setZero(n);
  measured_joint_position_.setZero(n);
  measured_joint_velocity_.setZero(n);
  joint_positions_old_.setZero(n);

  error_.setZero(n);
  error1_.setZero(n);
  T_i_.setZero(n);
  T_d_.setZero(n);
  proportional_action_.setZero(n);
  integral_action_.setZero(n);
  derivative_action_.setZero(n);
  use_integral_action_.setZero(n);

  joint_type_.assign(n, "revolute");
  joint_p_gain_.assign(n, 0.0);
  joint_i_gain_.assign(n, 0.0);
  joint_d_gain_.assign(n, 0.0);

  // Helper to declare (if needed) and read a double parameter.
  auto declare_get_double = [&](const std::string & name, double def, bool & found) -> double {
      if (!node->has_parameter(name)) {
        node->declare_parameter(name, def);
      }
      rclcpp::Parameter p;
      found = node->get_parameter(name, p);
      if (!found || p.get_type() == rclcpp::PARAMETER_NOT_SET) {
        found = false;
        return def;
      }
      return p.as_double();
    };
  auto declare_get_string = [&](const std::string & name, const std::string & def) -> std::string {
      if (!node->has_parameter(name)) {
        node->declare_parameter(name, def);
      }
      return node->get_parameter(name).as_string();
    };

  for (std::size_t i = 0; i < n; ++i) {
    bool fp = false, fi = false, fd = false;
    // ROS2 uses '.' as the nested-parameter separator (was '/' in ROS1).
    joint_p_gain_[i] = declare_get_double("gains." + joint_names_[i] + ".p", 0.0, fp);
    joint_i_gain_[i] = declare_get_double("gains." + joint_names_[i] + ".i", 0.0, fi);
    joint_d_gain_[i] = declare_get_double("gains." + joint_names_[i] + ".d", 0.0, fd);

    if (!fp || !fi || !fd) {
      RCLCPP_ERROR(
        node->get_logger(), "Missing PID gain for joint '%s' (need gains.%s.{p,i,d}).",
        joint_names_[i].c_str(), joint_names_[i].c_str());
      return controller_interface::CallbackReturn::ERROR;
    }
    if (joint_p_gain_[i] < 0.0 || joint_i_gain_[i] < 0.0 || joint_d_gain_[i] < 0.0) {
      RCLCPP_ERROR(node->get_logger(), "PID gains must be positive!");
      return controller_interface::CallbackReturn::ERROR;
    }
    RCLCPP_DEBUG(node->get_logger(), "P value for joint %zu is: %f", i, joint_p_gain_[i]);
    RCLCPP_DEBUG(node->get_logger(), "I value for joint %zu is: %f", i, joint_i_gain_[i]);
    RCLCPP_DEBUG(node->get_logger(), "D value for joint %zu is: %f", i, joint_d_gain_[i]);

    joint_type_[i] = declare_get_string("joint_type." + joint_names_[i], "revolute");

    // startup home position (TODO: srdf)
    bool fh = false;
    des_joint_positions_[i] = declare_get_double("home." + joint_names_[i], 0.0, fh);

    if (joint_i_gain_[i] == 0.0) {
      use_integral_action_[i] = 0.0;  // false
      T_i_[i] = 0.0;
    } else {
      use_integral_action_[i] = 1.0;  // true
      T_i_[i] = joint_p_gain_[i] / joint_i_gain_[i];
    }

    if (joint_p_gain_[i] == 0.0) {
      T_d_[i] = 0.0;
    } else {
      T_d_[i] = joint_d_gain_[i] / joint_p_gain_[i];
    }
  }

  // --- Create the ROS2 interfaces ---
  rclcpp::QoS command_qos(1);
  command_sub_ = node->create_subscription<sensor_msgs::msg::JointState>(
    "/command", command_qos,
    std::bind(&Controller::commandCallback, this, std::placeholders::_1));

  effort_pid_pub_ = node->create_publisher<ros_impedance_controller::msg::EffortPid>(
    "effort_pid", rclcpp::QoS(1));

  set_pids_srv_ = node->create_service<ros_impedance_controller::srv::SetPids>(
    "/set_pids",
    std::bind(&Controller::setPidsCallback, this, std::placeholders::_1, std::placeholders::_2));

  RCLCPP_INFO(
    node->get_logger(), "%sROS_IMPEDANCE CONTROLLER: ROBOT NAME IS : %s%s",
    cyan.c_str(), robot_name_.c_str(), reset.c_str());

  return controller_interface::CallbackReturn::SUCCESS;
}

controller_interface::InterfaceConfiguration
Controller::command_interface_configuration() const
{
  controller_interface::InterfaceConfiguration config;
  config.type = controller_interface::interface_configuration_type::INDIVIDUAL;
  config.names.reserve(joint_names_.size());
  for (const auto & joint : joint_names_) {
    config.names.push_back(joint + "/" + hardware_interface::HW_IF_EFFORT);
  }
  return config;
}

controller_interface::InterfaceConfiguration
Controller::state_interface_configuration() const
{
  controller_interface::InterfaceConfiguration config;
  config.type = controller_interface::interface_configuration_type::INDIVIDUAL;
  config.names.reserve(joint_names_.size() * 2);
  for (const auto & joint : joint_names_) {
    config.names.push_back(joint + "/" + hardware_interface::HW_IF_POSITION);
  }
  for (const auto & joint : joint_names_) {
    config.names.push_back(joint + "/" + hardware_interface::HW_IF_VELOCITY);
  }
  return config;
}

controller_interface::CallbackReturn Controller::on_activate(
  const rclcpp_lifecycle::State & /*previous_state*/)
{
  joint_effort_command_.clear();
  joint_position_state_.clear();
  joint_velocity_state_.clear();

  // Resolve the loaned interfaces by name so ordering matches joint_names_.
  for (const auto & joint : joint_names_) {
    const std::string cmd_name = joint + "/" + hardware_interface::HW_IF_EFFORT;
    auto cmd_it = std::find_if(
      command_interfaces_.begin(), command_interfaces_.end(),
      [&](const auto & iface) {return iface.get_name() == cmd_name;});
    if (cmd_it == command_interfaces_.end()) {
      RCLCPP_ERROR(
        get_node()->get_logger(), "Missing command interface '%s'", cmd_name.c_str());
      return controller_interface::CallbackReturn::ERROR;
    }
    joint_effort_command_.emplace_back(std::ref(*cmd_it));

    const std::string pos_name = joint + "/" + hardware_interface::HW_IF_POSITION;
    auto pos_it = std::find_if(
      state_interfaces_.begin(), state_interfaces_.end(),
      [&](const auto & iface) {return iface.get_name() == pos_name;});
    if (pos_it == state_interfaces_.end()) {
      RCLCPP_ERROR(
        get_node()->get_logger(), "Missing state interface '%s'", pos_name.c_str());
      return controller_interface::CallbackReturn::ERROR;
    }
    joint_position_state_.emplace_back(std::ref(*pos_it));

    const std::string vel_name = joint + "/" + hardware_interface::HW_IF_VELOCITY;
    auto vel_it = std::find_if(
      state_interfaces_.begin(), state_interfaces_.end(),
      [&](const auto & iface) {return iface.get_name() == vel_name;});
    if (vel_it == state_interfaces_.end()) {
      RCLCPP_ERROR(
        get_node()->get_logger(), "Missing state interface '%s'", vel_name.c_str());
      return controller_interface::CallbackReturn::ERROR;
    }
    joint_velocity_state_.emplace_back(std::ref(*vel_it));
  }

  // reset integrators / derivative memory
  integral_action_old_.setZero();
  integral_action_.setZero();
  derivative_action_.setZero();
  error_.setZero();
  error1_.setZero();

  RCLCPP_DEBUG(get_node()->get_logger(), "Starting Controller");
  return controller_interface::CallbackReturn::SUCCESS;
}

controller_interface::CallbackReturn Controller::on_deactivate(
  const rclcpp_lifecycle::State & /*previous_state*/)
{
  joint_effort_command_.clear();
  joint_position_state_.clear();
  joint_velocity_state_.clear();
  RCLCPP_DEBUG(get_node()->get_logger(), "Stopping Controller");
  return controller_interface::CallbackReturn::SUCCESS;
}

void Controller::setPidsCallback(
  const std::shared_ptr<ros_impedance_controller::srv::SetPids::Request> req,
  std::shared_ptr<ros_impedance_controller::srv::SetPids::Response> res)
{
  // refresh verbose flag from the parameter server
  verbose_ = get_node()->get_parameter("verbose").as_bool();
  res->ack = true;

  for (std::size_t i = 0; i < req->data.size(); ++i) {
    for (std::size_t j = 0; j < joint_names_.size(); ++j) {
      if (std::strcmp(joint_names_[j].c_str(), req->data[i].joint_name.c_str()) == 0) {
        if (req->data[i].p_value >= 0.0) {
          joint_p_gain_[j] = req->data[i].p_value;
          if (verbose_) {
            RCLCPP_INFO(
              get_node()->get_logger(), "Set P gain for joint %s to: %f",
              joint_names_[j].c_str(), joint_p_gain_[j]);
          }
        } else {
          RCLCPP_WARN(get_node()->get_logger(), "P value has to be positive");
          res->ack = false;
        }

        if (req->data[i].i_value >= 0.0) {
          joint_i_gain_[j] = req->data[i].i_value;
          if (verbose_) {
            RCLCPP_INFO(
              get_node()->get_logger(), "Set I gain for joint %s to: %f",
              joint_names_[j].c_str(), joint_i_gain_[j]);
          }
        } else {
          RCLCPP_WARN(get_node()->get_logger(), "I value has to be positive");
          res->ack = false;
        }

        if (req->data[i].d_value >= 0.0) {
          joint_d_gain_[j] = req->data[i].d_value;
          if (verbose_) {
            RCLCPP_INFO(
              get_node()->get_logger(), "Set D gain for joint %s to: %f",
              joint_names_[j].c_str(), joint_d_gain_[j]);
          }
        } else {
          RCLCPP_WARN(get_node()->get_logger(), "D value has to be positive");
          res->ack = false;
        }

        if (joint_i_gain_[j] == 0.0) {
          use_integral_action_[j] = 0.0;
          T_i_[j] = 0.0;
        } else {
          use_integral_action_[j] = 1.0;
          T_i_[j] = joint_p_gain_[j] / joint_i_gain_[j];
        }

        if (joint_p_gain_[j] == 0.0) {
          T_d_[j] = 0.0;
        } else {
          T_d_[j] = joint_d_gain_[j] / joint_p_gain_[j];
        }
      }
    }
  }
}

void Controller::commandCallback(const sensor_msgs::msg::JointState::SharedPtr msg)
{
  const std::size_t n = joint_names_.size();
  if (msg->position.size() == n && msg->velocity.size() == n && msg->effort.size() == n) {
    des_joint_positions_ = Eigen::Map<const Eigen::VectorXd>(msg->position.data(), n);
    des_joint_velocities_ = Eigen::Map<const Eigen::VectorXd>(msg->velocity.data(), n);
    des_joint_efforts_ = Eigen::Map<const Eigen::VectorXd>(msg->effort.data(), n);
  } else {
    RCLCPP_WARN(get_node()->get_logger(), "Wrong dimension!");
  }
}

controller_interface::return_type Controller::update(
  const rclcpp::Time & /*time*/, const rclcpp::Duration & period)
{
  const std::size_t n = joint_names_.size();

  // NOTE: if task_period is smaller than simulator max_step_size (in world file)
  // the period is clamped to that value.
  ros_impedance_controller::msg::EffortPid msg;
  msg.name.resize(n);
  msg.effort_pid.resize(n);

  if (discrete_implementation_) {
    Ts_ = period.seconds();
    // check: http://www.diag.uniroma1.it/deluca/automation/Automazione_RegolazionePID.pdf
    for (std::size_t i = 0; i < n; ++i) {
      const double position = joint_position_state_[i].get().get_value();

      error1_[i] = error_[i];
      error_[i] = des_joint_positions_(i) - position;

      proportional_action_[i] = joint_p_gain_[i] * error_[i];
      if (use_integral_action_[i] != 0.0) {
        integral_action_[i] =
          integral_action_[i] + (joint_p_gain_[i] * Ts_ / T_i_[i]) * error_[i];
      }
      derivative_action_[i] =
        1.0 / (1.0 + T_d_[i] / (N_ * Ts_)) *
        (T_d_[i] / (N_ * Ts_) * derivative_action_[i] +
        joint_p_gain_[i] * T_d_[i] / Ts_ * (error_[i] - error1_[i]));

      des_joint_efforts_pids_(i) =
        proportional_action_[i] + integral_action_[i] + derivative_action_[i];

      msg.name[i] = joint_names_[i];
      msg.effort_pid[i] = des_joint_efforts_pids_(i);
      // PID + FFWD
      joint_effort_command_[i].get().set_value(
        des_joint_efforts_(i) + des_joint_efforts_pids_(i));

      joint_positions_old_[i] = position;
    }
  } else {
    for (std::size_t i = 0; i < n; ++i) {
      measured_joint_position_(i) = joint_position_state_[i].get().get_value();
      measured_joint_velocity_(i) = joint_velocity_state_[i].get().get_value();
      const double joint_pos_error = des_joint_positions_(i) - measured_joint_position_(i);
      const double integral_action =
        integral_action_old_[i] + joint_i_gain_[i] * joint_pos_error * period.seconds();
      // compute PID
      des_joint_efforts_pids_(i) =
        joint_p_gain_[i] * (des_joint_positions_(i) - measured_joint_position_(i)) +
        joint_d_gain_[i] * (des_joint_velocities_(i) - measured_joint_velocity_(i)) +
        integral_action;
      integral_action_old_[i] = integral_action;

      msg.name[i] = joint_names_[i];
      msg.effort_pid[i] = des_joint_efforts_pids_(i);
      // PID + FFWD
      joint_effort_command_[i].get().set_value(
        des_joint_efforts_(i) + des_joint_efforts_pids_(i));
    }
  }

  effort_pid_pub_->publish(msg);
  return controller_interface::return_type::OK;
}

}  // namespace ros_impedance_controller

PLUGINLIB_EXPORT_CLASS(
  ros_impedance_controller::Controller, controller_interface::ControllerInterface)
