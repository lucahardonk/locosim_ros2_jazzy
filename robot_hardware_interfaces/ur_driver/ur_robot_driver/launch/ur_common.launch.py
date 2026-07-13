# ROS2 migration: auto-converted from ur_common.launch (ROS1 XML launch).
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
    actions.append(DeclareLaunchArgument('robot_name', default_value='ur5'))
    actions.append(DeclareLaunchArgument('debug', default_value='false'))
    actions.append(DeclareLaunchArgument('use_tool_communication', default_value=''))
    actions.append(DeclareLaunchArgument('controller_config_file', default_value=''))
    actions.append(DeclareLaunchArgument('robot_ip', default_value=''))
    actions.append(DeclareLaunchArgument('reverse_ip', default_value=''))
    actions.append(DeclareLaunchArgument('reverse_port', default_value='50001'))
    actions.append(DeclareLaunchArgument('script_sender_port', default_value='50002'))
    actions.append(DeclareLaunchArgument('trajectory_port', default_value='50003'))
    actions.append(DeclareLaunchArgument('kinematics_config', default_value=''))
    actions.append(DeclareLaunchArgument('tf_prefix', default_value=''))
    actions.append(DeclareLaunchArgument('controllers', default_value='joint_state_controller scaled_pos_joint_traj_controller speed_scaling_state_controller force_torque_sensor_controller robot_status_controller'))
    actions.append(DeclareLaunchArgument('stopped_controllers', default_value='pos_joint_traj_controller joint_group_vel_controller'))
    actions.append(DeclareLaunchArgument('tool_voltage', default_value='0'))
    actions.append(DeclareLaunchArgument('tool_parity', default_value='0'))
    actions.append(DeclareLaunchArgument('tool_baud_rate', default_value='115200'))
    actions.append(DeclareLaunchArgument('tool_stop_bits', default_value='1'))
    actions.append(DeclareLaunchArgument('tool_rx_idle_chars', default_value='1.5'))
    actions.append(DeclareLaunchArgument('tool_tx_idle_chars', default_value='3.5'))
    actions.append(DeclareLaunchArgument('tool_device_name', default_value='/tmp/ttyUR'))
    actions.append(DeclareLaunchArgument('tool_tcp_port', default_value='54321'))
    actions.append(DeclareLaunchArgument('robot_description_file', default_value=''))
    actions.append(DeclareLaunchArgument('headless_mode', default_value='false'))
    actions.append(DeclareLaunchArgument('soft_gripper', default_value='false'))
    actions.append(DeclareLaunchArgument('robotiq_gripper', default_value='false'))
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    actions.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py(LaunchConfiguration('robot_description_file'))), launch_arguments=[('kinematics_params', LaunchConfiguration('kinematics_config')), ('soft_gripper', LaunchConfiguration('soft_gripper')), ('robotiq_gripper', LaunchConfiguration('robotiq_gripper'))]))
    group_1 = []
    group_1.append(PushRosNamespace(LaunchConfiguration('robot_name')))
    group_1.append(Node(package='robot_state_publisher', executable='robot_state_publisher', name='robot_state_publisher', output='screen'))
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    group_1.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py([get_package_share_directory('ur_robot_driver'), '/launch/ur_control.launch'])), launch_arguments=[('debug', LaunchConfiguration('debug')), ('use_tool_communication', LaunchConfiguration('use_tool_communication')), ('controller_config_file', LaunchConfiguration('controller_config_file')), ('robot_ip', LaunchConfiguration('robot_ip')), ('reverse_ip', LaunchConfiguration('reverse_ip')), ('reverse_port', LaunchConfiguration('reverse_port')), ('script_sender_port', LaunchConfiguration('script_sender_port')), ('trajectory_port', LaunchConfiguration('trajectory_port')), ('kinematics_config', LaunchConfiguration('kinematics_config')), ('tf_prefix', LaunchConfiguration('tf_prefix')), ('controllers', LaunchConfiguration('controllers')), ('stopped_controllers', LaunchConfiguration('stopped_controllers')), ('headless_mode', LaunchConfiguration('headless_mode')), ('tool_voltage', LaunchConfiguration('tool_voltage')), ('tool_parity', LaunchConfiguration('tool_parity')), ('tool_baud_rate', LaunchConfiguration('tool_baud_rate')), ('tool_stop_bits', LaunchConfiguration('tool_stop_bits')), ('tool_rx_idle_chars', LaunchConfiguration('tool_rx_idle_chars')), ('tool_tx_idle_chars', LaunchConfiguration('tool_tx_idle_chars')), ('tool_device_name', LaunchConfiguration('tool_device_name')), ('tool_tcp_port', LaunchConfiguration('tool_tcp_port'))]))
    actions.append(GroupAction(group_1))
    return LaunchDescription(actions)
