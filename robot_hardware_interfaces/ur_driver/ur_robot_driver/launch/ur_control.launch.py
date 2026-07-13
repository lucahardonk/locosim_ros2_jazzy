# ROS2 migration: auto-converted from ur_control.launch (ROS1 XML launch).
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
    # ROS2 migration: fixed arg 'launch_prefix' = ''
    # ROS2 migration: fixed arg 'launch_prefix' = 'gdb --ex run --args'
    actions.append(DeclareLaunchArgument('use_tool_communication', default_value=''))
    actions.append(DeclareLaunchArgument('controller_config_file', default_value=''))
    actions.append(DeclareLaunchArgument('robot_ip', default_value=''))
    actions.append(DeclareLaunchArgument('reverse_ip', default_value=''))
    actions.append(DeclareLaunchArgument('reverse_port', default_value='50001'))
    actions.append(DeclareLaunchArgument('script_sender_port', default_value='50002'))
    actions.append(DeclareLaunchArgument('trajectory_port', default_value='50003'))
    actions.append(DeclareLaunchArgument('kinematics_config', default_value=''))
    actions.append(DeclareLaunchArgument('tf_prefix', default_value=''))
    actions.append(DeclareLaunchArgument('controllers', default_value='joint_state_controller scaled_pos_joint_traj_controller force_torque_sensor_controller robot_status_controller'))
    actions.append(DeclareLaunchArgument('stopped_controllers', default_value='joint_group_vel_controller forward_joint_traj_controller forward_cartesian_traj_controller'))
    actions.append(DeclareLaunchArgument('urscript_file', default_value=[get_package_share_directory('ur_client_library'), '/resources/external_control.urscript']))
    actions.append(DeclareLaunchArgument('rtde_output_recipe_file', default_value=[get_package_share_directory('ur_robot_driver'), '/resources/rtde_output_recipe.txt']))
    actions.append(DeclareLaunchArgument('rtde_input_recipe_file', default_value=[get_package_share_directory('ur_robot_driver'), '/resources/rtde_input_recipe.txt']))
    actions.append(DeclareLaunchArgument('tool_voltage', default_value='0'))
    actions.append(DeclareLaunchArgument('tool_parity', default_value='0'))
    actions.append(DeclareLaunchArgument('tool_baud_rate', default_value='115200'))
    actions.append(DeclareLaunchArgument('tool_stop_bits', default_value='1'))
    actions.append(DeclareLaunchArgument('tool_rx_idle_chars', default_value='1.5'))
    actions.append(DeclareLaunchArgument('tool_tx_idle_chars', default_value='3.5'))
    actions.append(DeclareLaunchArgument('tool_device_name', default_value='/tmp/ttyUR'))
    actions.append(DeclareLaunchArgument('tool_tcp_port', default_value='54321'))
    actions.append(DeclareLaunchArgument('headless_mode', default_value='false'))
    actions.append(DeclareLaunchArgument('servoj_gain', default_value='2000'))
    actions.append(DeclareLaunchArgument('servoj_lookahead_time', default_value='0.03'))
    actions.append(Node(package='ur_robot_driver', executable='ur_robot_driver_node', name='ur_hardware_interface', output='screen', parameters=[{'robot_ip': LaunchConfiguration('robot_ip')}, {'reverse_ip': LaunchConfiguration('reverse_ip')}, {'reverse_port': LaunchConfiguration('reverse_port')}, {'script_sender_port': LaunchConfiguration('script_sender_port')}, {'trajectory_port': LaunchConfiguration('trajectory_port')}, {'script_file': LaunchConfiguration('urscript_file')}, {'output_recipe_file': LaunchConfiguration('rtde_output_recipe_file')}, {'input_recipe_file': LaunchConfiguration('rtde_input_recipe_file')}, {'headless_mode': LaunchConfiguration('headless_mode')}, {'tf_prefix': LaunchConfiguration('tf_prefix')}, {'use_tool_communication': LaunchConfiguration('use_tool_communication')}, {'tool_voltage': LaunchConfiguration('tool_voltage')}, {'tool_parity': LaunchConfiguration('tool_parity')}, {'tool_baud_rate': LaunchConfiguration('tool_baud_rate')}, {'tool_stop_bits': LaunchConfiguration('tool_stop_bits')}, {'tool_rx_idle_chars': LaunchConfiguration('tool_rx_idle_chars')}, {'tool_tx_idle_chars': LaunchConfiguration('tool_tx_idle_chars')}, {'servoj_gain': LaunchConfiguration('servoj_gain')}, {'servoj_lookahead_time': LaunchConfiguration('servoj_lookahead_time')}]))
    actions.append(Node(package='ur_robot_driver', executable='tool_communication', name='ur_tool_communication_bridge', output='screen', parameters=[{'robot_ip': LaunchConfiguration('robot_ip')}, {'reverse_ip': LaunchConfiguration('reverse_ip')}, {'reverse_port': LaunchConfiguration('reverse_port')}, {'script_sender_port': LaunchConfiguration('script_sender_port')}, {'device_name': LaunchConfiguration('tool_device_name')}, {'tcp_port': LaunchConfiguration('tool_tcp_port')}], condition=IfCondition(LaunchConfiguration('use_tool_communication'))))
    # ROS2 migration: <rosparam file=...> -> pass YAML as node parameters (ns=None).
    actions.append(SetParametersFromFile(LaunchConfiguration('controller_config_file')))
    actions.append(Node(package='controller_manager', executable='spawner', name='ros_control_controller_spawner', output='screen', arguments=[LaunchConfiguration('controllers')]))  # ROS2 migration: controller_manager spawner -> per-controller spawner (joint_state_broadcaster, ros_impedance_controller)
    actions.append(Node(package='controller_manager', executable='spawner', name='ros_control_stopped_spawner', output='screen', arguments=['--stopped', LaunchConfiguration('stopped_controllers')]))  # ROS2 migration: controller_manager spawner -> per-controller spawner (joint_state_broadcaster, ros_impedance_controller)
    actions.append(Node(package='controller_stopper', executable='node', name='controller_stopper', output='screen', remappings=[('robot_running', 'ur_hardware_interface/robot_program_running')]))
    actions.append(Node(package='ur_robot_driver', executable='robot_state_helper', name='ur_robot_state_helper', namespace='ur_hardware_interface', output='screen'))
    return LaunchDescription(actions)
