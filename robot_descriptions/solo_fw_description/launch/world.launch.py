# ROS2 migration: auto-converted from world.launch (ROS1 XML launch).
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
    """ROS2/Gazebo-Harmonic: old <rosparam file=...> placeholder is now a no-op.
    Controller YAMLs are loaded by the controller_manager spawners instead."""
    from launch.actions import GroupAction
    return GroupAction([])


def gz_sim_launch(world_path, gui=True):
    """Start Gazebo Harmonic (gz-sim) with the given world (replaces Classic
    gazebo_ros empty_world.launch)."""
    from launch.actions import IncludeLaunchDescription
    from launch.launch_description_sources import PythonLaunchDescriptionSource
    return IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
        launch_arguments=[('gz_args', ['-r -v4 ', world_path])])


def gz_create(robot_name, x='0.0', y='0.0', z='0.0', R='0.0', P='0.0', Y='0.0'):
    """Spawn a model in Gazebo Harmonic from the robot_description topic
    (replaces the Classic gazebo_ros spawn_model node)."""
    return Node(package='ros_gz_sim', executable='create', name='spawn_model',
                output='screen',
                arguments=['-topic', 'robot_description', '-name', robot_name,
                           '-x', x, '-y', y, '-z', z, '-R', R, '-P', P, '-Y', Y])


def gz_clock_bridge():
    """Bridge Gazebo /clock to ROS2 so use_sim_time works."""
    return Node(package='ros_gz_bridge', executable='parameter_bridge',
                name='gz_clock_bridge', output='screen',
                arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'])


def generate_launch_description():
    actions = []
    actions.append(DeclareLaunchArgument('sensors', default_value='true'))
    actions.append(DeclareLaunchArgument('internal_wrench', default_value='false'))
    actions.append(DeclareLaunchArgument('paused', default_value='true'))
    actions.append(DeclareLaunchArgument('use_sim_time', default_value='true'))
    actions.append(DeclareLaunchArgument('gui', default_value='true'))
    actions.append(DeclareLaunchArgument('headless', default_value='false'))
    actions.append(DeclareLaunchArgument('debug', default_value='false'))
    actions.append(DeclareLaunchArgument('dls_empty_world', default_value='true'))
    actions.append(DeclareLaunchArgument('world_name', default_value='empty.world'))
    actions.append(DeclareLaunchArgument('task_period', default_value='0.004'))
    actions.append(DeclareLaunchArgument('arm', default_value='false'))
    actions.append(DeclareLaunchArgument('full_world_name', default_value=[get_package_share_directory('dls_gazebo'), '/worlds/', LaunchConfiguration('world_name')]))
    actions.append(DeclareLaunchArgument('full_world_name', default_value=['worlds/', LaunchConfiguration('world_name')]))
    group_1 = []
    group_1.append(SetParameter(name='/use_sim_time', value='true'))
    actions.append(GroupAction(group_1, condition=IfCondition(LaunchConfiguration('use_sim_time'))))
    # ROS2 migration: fixed arg 'command_arg1' = ''
    # ROS2 migration: fixed arg 'command_arg1' = '-u'
    # ROS2 migration: fixed arg 'command_arg2' = ''
    # ROS2 migration: fixed arg 'command_arg2' = '-r'
    # ROS2 migration: fixed arg 'script_type' = 'gzserver'
    # ROS2 migration: fixed arg 'script_type' = 'debug'
    actions.append(Node(package='gazebo_ros', executable=LaunchConfiguration('script_type'), name='gazebo', output='screen', arguments=[LaunchConfiguration('command_arg1'), LaunchConfiguration('command_arg2'), LaunchConfiguration('full_world_name')]))
    group_2 = []
    group_2.append(Node(package='gazebo_ros', executable='gzclient', name='gazebo_gui', output='screen'))
    actions.append(GroupAction(group_2, condition=IfCondition(LaunchConfiguration('gui'))))
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    actions.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py([get_package_share_directory('solo_fw_description'), '/launch/upload.launch']))))
    actions.append(gz_create('solo_fw', x='0.0', y='0.0', z='0.65', R='0.0', P='0.0', Y='0.0'))  # ROS2 migration: gazebo_ros spawn_model -> ros_gz_sim 'create' (-topic robot_description / -name); finalized in Gazebo step
    actions.append(Node(package='solo_description', executable='go0', name='goto0', output='screen', arguments=['3.0']))
    return LaunchDescription(actions)
