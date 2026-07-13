# ROS2 migration: auto-converted from start_robot.launch (ROS1 XML launch).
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
    actions.append(DeclareLaunchArgument('real_robot', default_value='false'))
    actions.append(DeclareLaunchArgument('robot_name', default_value='limo0'))
    actions.append(DeclareLaunchArgument('odometry', default_value='true'))
    actions.append(DeclareLaunchArgument('sensors', default_value='true'))
    actions.append(DeclareLaunchArgument('teleop_control', default_value='false'))
    # ROS2 migration: fixed arg 'robot_id' = '0'
    actions.append(DeclareLaunchArgument('use_gui', default_value='true'))
    actions.append(DeclareLaunchArgument('use_rviz', default_value='true'))
    actions.append(DeclareLaunchArgument('world_name', default_value='empty.world'))
    actions.append(DeclareLaunchArgument('spawn_x', default_value='0.0'))
    actions.append(DeclareLaunchArgument('spawn_y', default_value='0.0'))
    actions.append(DeclareLaunchArgument('spawn_z', default_value='0.3'))
    actions.append(DeclareLaunchArgument('spawn_R', default_value='0.0'))
    actions.append(DeclareLaunchArgument('spawn_P', default_value='0.0'))
    actions.append(DeclareLaunchArgument('spawn_Y', default_value='0.0'))
    actions.append(SetParameter(name='robot_name', value=LaunchConfiguration('robot_name')))
    group_1 = []
    group_1.append(SetParameter(name='use_sim_time', value='true'))
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    group_1.append(gz_sim_launch([get_package_share_directory('ros_impedance_controller'), '/worlds/', LaunchConfiguration('world_name')]))
    group_2 = []
    group_2.append(PushRosNamespace('limo0'))
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    group_2.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py([get_package_share_directory('limo_description'), '/launch/upload.launch'])), launch_arguments=[('robot_id', LaunchConfiguration('robot_id')), ('sensors', LaunchConfiguration('sensors'))]))
    group_2.append(gz_create('limo$(arg', x=LaunchConfiguration('spawn_x'), y=LaunchConfiguration('spawn_y'), z=LaunchConfiguration('spawn_z'), R=LaunchConfiguration('spawn_R'), P=LaunchConfiguration('spawn_P'), Y=LaunchConfiguration('spawn_Y')))  # ROS2 migration: gazebo_ros spawn_model -> ros_gz_sim 'create' (-topic robot_description / -name); finalized in Gazebo step
    group_2.append(Node(package='robot_state_publisher', executable='robot_state_publisher', name='robot_state_publisher', output='screen', parameters=[{'publish_frequency': '100'}]))
    group_2.append(Node(package='tf2_ros', executable='static_transform_publisher', name=['map_to_limo', LaunchConfiguration('robot_id'), '_odom'], output='screen', arguments=['0', '0', '0', '0', '0', '0', 'map', 'limo$(arg', 'robot_id)/odom']))
    group_1.append(GroupAction(group_2))
    actions.append(GroupAction(group_1, condition=UnlessCondition(LaunchConfiguration('real_robot'))))
    group_3 = []
    group_4 = []
    group_4.append(PushRosNamespace('limo0'))
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    group_4.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py([get_package_share_directory('limo_description'), '/launch/upload.launch'])), launch_arguments=[('robot_id', LaunchConfiguration('robot_id'))]))
    group_4.append(Node(package='tf2_ros', executable='static_transform_publisher', name=['map_to_limo', LaunchConfiguration('robot_id'), '_odom'], output='screen', arguments=['0', '0', '0', '0', '0', '0', 'map', 'limo$(arg', 'robot_id)/odom']))
    group_4.append(Node(package='limo_description', executable='remote_bringup.sh', name='remote_bringup', output='screen', arguments=['limo$(arg', 'robot_id)', LaunchConfiguration('sensors'), LaunchConfiguration('odometry')]))
    group_4.append(Node(package='robot_state_publisher', executable='robot_state_publisher', name='robot_state_publisher', output='screen', parameters=[{'publish_frequency': '100'}, {'use_tf_static': 'true'}]))
    group_3.append(GroupAction(group_4))
    group_5 = []
    group_5.append(Node(package='optitrack_interface', executable='optitrack.py', name=['limo', LaunchConfiguration('robot_id'), '_optitrack_node'], namespace=['limo', LaunchConfiguration('robot_id')], output='screen'))
    group_3.append(GroupAction(group_5, condition=UnlessCondition(LaunchConfiguration('odometry'))))
    actions.append(GroupAction(group_3, condition=IfCondition(LaunchConfiguration('real_robot'))))
    group_6 = []
    group_6.append(Node(package='teleop_twist_keyboard', executable='teleop_twist_keyboard.py', name='teleop_keyboard', output='screen', remappings=[('cmd_vel', '/limo0/cmd_vel')]))
    actions.append(GroupAction(group_6, condition=IfCondition(LaunchConfiguration('teleop_control'))))
    actions.append(Node(package='rviz2', executable='rviz2', name='rviz', output='screen', arguments=['-d', get_package_share_directory('limo_description'), '/rviz/conf.rviz'], condition=IfCondition(LaunchConfiguration('use_rviz'))))
    return LaunchDescription(actions)
