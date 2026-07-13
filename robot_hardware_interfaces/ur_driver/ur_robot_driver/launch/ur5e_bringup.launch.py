# ROS2 migration: auto-converted from ur5e_bringup.launch (ROS1 XML launch).
# Common constructs are translated; Gazebo-Harmonic/ros_gz spawn & controller
# spawner specifics are finalized in the dedicated Gazebo migration step.
import os

from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription,
                            GroupAction, SetEnvironmentVariable, ExecuteProcess,
                            TimerAction, OpaqueFunction)
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (LaunchConfiguration, PathJoinSubstitution,
                                  EnvironmentVariable, TextSubstitution, Command,
                                  FindExecutable)
from launch_ros.actions import Node, PushRosNamespace, SetParameter
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory


def _as_launch_py(path):
    """Map a referenced ROS1 .launch path onto its converted .launch.py sibling."""
    if isinstance(path, str) and path.endswith('.launch'):
        return path + '.py'
    return path


def SetParametersFromFile(path):
    """ROS2 migration helper: a <rosparam file=...> becomes node parameters.
    Placeholder pass-through kept so generated launch files import cleanly; wire
    the YAML into the relevant controller_manager/node `parameters=[...]`."""
    return SetEnvironmentVariable('_ROSPARAM_FILE_PLACEHOLDER', str(path))


def generate_launch_description():
    actions = []
    actions.append(DeclareLaunchArgument('debug', default_value='false'))
    actions.append(DeclareLaunchArgument('robot_ip', default_value=''))
    actions.append(DeclareLaunchArgument('reverse_ip', default_value=''))
    actions.append(DeclareLaunchArgument('reverse_port', default_value='50001'))
    actions.append(DeclareLaunchArgument('script_sender_port', default_value='50002'))
    actions.append(DeclareLaunchArgument('trajectory_port', default_value='50003'))
    actions.append(DeclareLaunchArgument('tf_prefix', default_value=''))
    actions.append(DeclareLaunchArgument('controllers', default_value='joint_state_controller scaled_pos_joint_traj_controller speed_scaling_state_controller force_torque_sensor_controller'))
    actions.append(DeclareLaunchArgument('stopped_controllers', default_value='pos_joint_traj_controller joint_group_vel_controller'))
    actions.append(DeclareLaunchArgument('controller_config_file', default_value=[get_package_share_directory('ur_robot_driver'), '/config/ur5e_controllers.yaml']))
    actions.append(DeclareLaunchArgument('kinematics_config', default_value=[get_package_share_directory('ur_description'), '/config/ur5e/default_kinematics.yaml']))
    actions.append(DeclareLaunchArgument('use_tool_communication', default_value='false'))
    actions.append(DeclareLaunchArgument('tool_voltage', default_value='0'))
    actions.append(DeclareLaunchArgument('tool_parity', default_value='0'))
    actions.append(DeclareLaunchArgument('tool_baud_rate', default_value='115200'))
    actions.append(DeclareLaunchArgument('tool_stop_bits', default_value='1'))
    actions.append(DeclareLaunchArgument('tool_rx_idle_chars', default_value='1.5'))
    actions.append(DeclareLaunchArgument('tool_tx_idle_chars', default_value='3.5'))
    actions.append(DeclareLaunchArgument('tool_device_name', default_value='/tmp/ttyUR'))
    actions.append(DeclareLaunchArgument('tool_tcp_port', default_value='54321'))
    actions.append(DeclareLaunchArgument('headless_mode', default_value='false'))
    actions.append(DeclareLaunchArgument('robot_name', default_value='ur5'))
    actions.append(DeclareLaunchArgument('gazebo', default_value='false'))
    actions.append(DeclareLaunchArgument('vision_sensor', default_value='true'))
    actions.append(DeclareLaunchArgument('soft_gripper', default_value='false'))
    actions.append(DeclareLaunchArgument('robotiq_gripper', default_value='true'))
    actions.append(DeclareLaunchArgument('robot_description_file', default_value=[get_package_share_directory('ur_description'), '/launch/upload.launch']))
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    actions.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py([get_package_share_directory('ur_robot_driver'), '/launch/ur_common.launch']))))
    group_1 = []
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    group_1.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py([get_package_share_directory('ur_description'), '/sensors/zed2/real/zed2.launch']))))
    actions.append(GroupAction(group_1, condition=IfCondition(LaunchConfiguration('vision_sensor'))))
    return LaunchDescription(actions)
