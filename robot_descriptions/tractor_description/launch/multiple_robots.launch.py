# ROS2 migration: auto-converted from multiple_robots.launch (ROS1 XML launch).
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
    actions.append(DeclareLaunchArgument('robot_name1', default_value='tractor0'))
    actions.append(DeclareLaunchArgument('robot_name2', default_value='tractor1'))
    actions.append(DeclareLaunchArgument('robot_name3', default_value='tractor2'))
    actions.append(DeclareLaunchArgument('robot_name4', default_value='tractor3'))
    actions.append(DeclareLaunchArgument('robot_name5', default_value='tractor4'))
    actions.append(DeclareLaunchArgument('test', default_value='false'))
    actions.append(DeclareLaunchArgument('task_period', default_value='0.004'))
    actions.append(DeclareLaunchArgument('arm', default_value='false'))
    actions.append(DeclareLaunchArgument('rviz_conf', default_value=[get_package_share_directory('tractor_description'), '/rviz/multiple_robots.rviz']))
    group_1 = []
    group_1.append(PushRosNamespace(LaunchConfiguration('robot_name2')))
    group_1.append(SetParameter(name='tf_prefix', value=LaunchConfiguration('robot_name1')))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    group_1.append(SetParameter(name='robot_description', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", get_package_share_directory('tractor_description'), "/robots/tractor.urdf.xacro' task_period:=", LaunchConfiguration('task_period'), ' arm:=', LaunchConfiguration('arm')]])))
    group_1.append(Node(package='robot_state_publisher', executable='robot_state_publisher', name='robot_state_publisher', output='screen'))
    group_2 = []
    group_2.append(Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui', name='joint_state_publisher', output='screen'))
    group_1.append(GroupAction(group_2, condition=IfCondition(LaunchConfiguration('test'))))
    actions.append(GroupAction(group_1))
    group_3 = []
    group_3.append(PushRosNamespace(LaunchConfiguration('robot_name3')))
    group_3.append(SetParameter(name='tf_prefix', value=LaunchConfiguration('robot_name2')))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    group_3.append(SetParameter(name='robot_description', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", get_package_share_directory('tractor_description'), "/robots/tractor.urdf.xacro' task_period:=", LaunchConfiguration('task_period'), ' arm:=', LaunchConfiguration('arm')]])))
    group_3.append(Node(package='robot_state_publisher', executable='robot_state_publisher', name='robot_state_publisher', output='screen'))
    group_4 = []
    group_4.append(Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui', name='joint_state_publisher', output='screen'))
    group_3.append(GroupAction(group_4, condition=IfCondition(LaunchConfiguration('test'))))
    actions.append(GroupAction(group_3))
    group_5 = []
    group_5.append(PushRosNamespace(LaunchConfiguration('robot_name1')))
    group_5.append(SetParameter(name='tf_prefix', value=LaunchConfiguration('robot_name3')))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    group_5.append(SetParameter(name='robot_description', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", get_package_share_directory('tractor_description'), "/robots/tractor.urdf.xacro' task_period:=", LaunchConfiguration('task_period'), ' arm:=', LaunchConfiguration('arm')]])))
    group_5.append(Node(package='robot_state_publisher', executable='robot_state_publisher', name='robot_state_publisher', output='screen'))
    group_6 = []
    group_6.append(Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui', name='joint_state_publisher', output='screen'))
    group_5.append(GroupAction(group_6, condition=IfCondition(LaunchConfiguration('test'))))
    actions.append(GroupAction(group_5))
    group_7 = []
    group_7.append(PushRosNamespace(LaunchConfiguration('robot_name4')))
    group_7.append(SetParameter(name='tf_prefix', value=LaunchConfiguration('robot_name4')))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    group_7.append(SetParameter(name='robot_description', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", get_package_share_directory('tractor_description'), "/robots/tractor.urdf.xacro' task_period:=", LaunchConfiguration('task_period'), ' arm:=', LaunchConfiguration('arm')]])))
    group_7.append(Node(package='robot_state_publisher', executable='robot_state_publisher', name='robot_state_publisher', output='screen'))
    group_8 = []
    group_8.append(Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui', name='joint_state_publisher', output='screen'))
    group_7.append(GroupAction(group_8, condition=IfCondition(LaunchConfiguration('test'))))
    actions.append(GroupAction(group_7))
    group_9 = []
    group_9.append(PushRosNamespace(LaunchConfiguration('robot_name5')))
    group_9.append(SetParameter(name='tf_prefix', value=LaunchConfiguration('robot_name5')))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    group_9.append(SetParameter(name='robot_description', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", get_package_share_directory('tractor_description'), "/robots/tractor.urdf.xacro' task_period:=", LaunchConfiguration('task_period'), ' arm:=', LaunchConfiguration('arm')]])))
    group_9.append(Node(package='robot_state_publisher', executable='robot_state_publisher', name='robot_state_publisher', output='screen'))
    group_10 = []
    group_10.append(Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui', name='joint_state_publisher', output='screen'))
    group_9.append(GroupAction(group_10, condition=IfCondition(LaunchConfiguration('test'))))
    actions.append(GroupAction(group_9))
    actions.append(Node(package='rviz2', executable='rviz2', name='rviz', output='screen', arguments=['-d', LaunchConfiguration('rviz_conf'), '-f', 'world']))
    group_11 = []
    group_11.append(Node(package='tf', executable='static_transform_publisher', name='world_broadcaster1', output='screen', arguments=['0', '0', '0.25', '0', '0', '0', '1', 'world', LaunchConfiguration('robot_name1'), '/base_link', '100']))
    group_11.append(Node(package='tf', executable='static_transform_publisher', name='world_broadcaster2', output='screen', arguments=['1', '0', '0.25', '0', '0', '0', '1', 'world', LaunchConfiguration('robot_name2'), '/base_link', '100']))
    group_11.append(Node(package='tf', executable='static_transform_publisher', name='world_broadcaster3', output='screen', arguments=['-1', '0', '0.25', '0', '0', '0', '1', 'world', LaunchConfiguration('robot_name3'), '/base_link', '100']))
    group_11.append(Node(package='tf', executable='static_transform_publisher', name='world_broadcaster4', output='screen', arguments=['0', '-1', '0.25', '0', '0', '0', '1', 'world', LaunchConfiguration('robot_name4'), '/base_link', '100']))
    group_11.append(Node(package='tf', executable='static_transform_publisher', name='world_broadcaster5', output='screen', arguments=['0', '1', '0.25', '0', '0', '0', '1', 'world', LaunchConfiguration('robot_name5'), '/base_link', '100']))
    actions.append(GroupAction(group_11, condition=IfCondition(LaunchConfiguration('test'))))
    return LaunchDescription(actions)
