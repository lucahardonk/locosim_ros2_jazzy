// ROS2 migration (Jazzy): roscpp -> rclcpp
#include <custom_joint_publisher.h>
#include <math.h>

rclcpp::Node::SharedPtr node;
rclcpp::Publisher<sensor_msgs::msg::JointState>::SharedPtr pub_des_jstate;
rclcpp::Publisher<std_msgs::msg::Float64MultiArray>::SharedPtr pub_des_jstate_position;

void send_des_jstate(const JointStateVector & joint_pos)
{
  std::cout << "q_des " << joint_pos.transpose() << std::endl;
  if (control_type == "position") {
    for (int i = 0; i < joint_pos.size(); i++) {
      jointState_msg_position.data[i] = joint_pos[i];
    }
    pub_des_jstate_position->publish(jointState_msg_position);
  } else {
    for (int i = 0; i < joint_pos.size(); i++) {
      jointState_msg_torque.position[i] = joint_pos[i];
      jointState_msg_torque.velocity[i] = 0.0;
      jointState_msg_torque.effort[i] = 0.0;
    }
    pub_des_jstate->publish(jointState_msg_torque);
  }
}

void initFilter(const JointStateVector & joint_pos)
{
  filter_1 = joint_pos;
  filter_2 = joint_pos;
}

JointStateVector secondOrderFilter(
  const JointStateVector & input, const double rate, const double settling_time)
{
  double dt = 1 / rate;
  double gain = dt / (0.1 * settling_time + dt);
  filter_1 = (1 - gain) * filter_1 + gain * input;
  filter_2 = (1 - gain) * filter_2 + gain * filter_1;
  return filter_2;
}

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  node = std::make_shared<rclcpp::Node>("custom_joint_publisher");

  // ROS2: parameters must be declared before they can be read.
  node->declare_parameter<std::string>("control_type", "torque");
  node->get_parameter("control_type", control_type);

  if (control_type == "position") {
    pub_des_jstate_position = node->create_publisher<std_msgs::msg::Float64MultiArray>(
      "/ur5/joint_group_pos_controller/command", 1);
  } else {
    pub_des_jstate = node->create_publisher<sensor_msgs::msg::JointState>("/command", 1);
  }

  rclcpp::Rate loop_rate(loop_frequency);

  jointState_msg_torque.position.resize(6);
  jointState_msg_torque.velocity.resize(6);
  jointState_msg_torque.effort.resize(6);
  jointState_msg_position.data.resize(6);

  q_des0 << -0.3223527113543909, -0.7805794638446351, -2.5675506591796875,
    -1.6347843609251917, -1.5715253988849085, -1.0017417112933558;
  initFilter(q_des0);

  JointStateVector amp;
  JointStateVector freq;
  amp << 0.3, 0.0, 0.0, 0.0, 0.0, 0.0;
  freq << 0.2, 0.0, 0.0, 0.0, 0., 0.0;

  while (rclcpp::ok()) {
    // sine reference
    q_des = q_des0.array() + amp.array() * (2 * M_PI * freq * loop_time).array().sin();

    loop_time += (double)1 / loop_frequency;
    send_des_jstate(q_des);

    rclcpp::spin_some(node);
    loop_rate.sleep();
  }

  rclcpp::shutdown();
  return 0;
}
