# ROS2 migration: auto-converted from rviz.launch (ROS1 XML launch).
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
    actions.append(DeclareLaunchArgument('rviz_conf', default_value=[get_package_share_directory('tractor_description'), '/rviz/conf.rviz']))
    actions.append(DeclareLaunchArgument('arm', default_value='false'))
    actions.append(DeclareLaunchArgument('mesh_name', default_value='terrain.stl'))
    actions.append(DeclareLaunchArgument('terrain_scale_x', default_value='1'))
    actions.append(DeclareLaunchArgument('terrain_scale_y', default_value='1'))
    actions.append(DeclareLaunchArgument('terrain_scale_z', default_value='1'))
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    actions.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py([get_package_share_directory('tractor_description'), '/launch/upload.launch'])), launch_arguments=[('arm', LaunchConfiguration('arm'))]))
    actions.append(Node(package='tf', executable='static_transform_publisher', name='world_broadcaster', output='screen', arguments=['0', '0', '0', '0', '0', '0', '/base_link', '/world', '1000']))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    actions.append(SetParameter(name='terrain_description', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", get_package_share_directory('tractor_description'), "/robots/terrain.urdf.xacro'  mesh_name:=", LaunchConfiguration('mesh_name'), ' terrain_scale_x:=', LaunchConfiguration('terrain_scale_x'), '                  terrain_scale_y:=', LaunchConfiguration('terrain_scale_y'), ' terrain_scale_z:=', LaunchConfiguration('terrain_scale_z')]])))
    actions.append(Node(package='tf', executable='static_transform_publisher', name='terrain_broadcaster', output='screen', arguments=['0', '0', '0', '0', '0', '0', '/base_link', '/terrain', '1000']))
    actions.append(Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui', name='joint_state_publisher', output='screen'))
    actions.append(Node(package='robot_state_publisher', executable='robot_state_publisher', name='robot_state_publisher', output='screen', parameters=[{'publish_frequency': '1000'}, {'rate': '1000'}]))
    actions.append(Node(package='rviz2', executable='rviz2', name='rviz', output='screen', arguments=['-d', LaunchConfiguration('rviz_conf'), '-f', 'world']))
    return LaunchDescription(actions)
