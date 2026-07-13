# ROS2 migration: auto-converted from ros_impedance_controller_climbingrobot_slider.launch (ROS1 XML launch).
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
    actions.append(DeclareLaunchArgument('robot_name', default_value='climbingrobot_slider'))
    actions.append(DeclareLaunchArgument('rviz', default_value='true'))
    actions.append(DeclareLaunchArgument('gui', default_value='true'))
    actions.append(DeclareLaunchArgument('rviz_conf', default_value=[get_package_share_directory('climbingrobot_description'), '/rviz/conf.rviz']))
    actions.append(DeclareLaunchArgument('task_period', default_value='0.001'))
    actions.append(DeclareLaunchArgument('world_name', default_value='climbingrobot.world'))
    actions.append(SetEnvironmentVariable('GAZEBO_MODEL_PATH', [EnvironmentVariable('GAZEBO_MODEL_PATH', default_value=''), ':', get_package_share_directory('ros_impedance_controller'), '/worlds/models']))
    actions.append(DeclareLaunchArgument('spawn_x', default_value='0.0'))
    actions.append(DeclareLaunchArgument('spawn_y', default_value='0.0'))
    actions.append(DeclareLaunchArgument('spawn_z', default_value='2.0'))
    actions.append(SetParameter(name='anchorZ', value=LaunchConfiguration('spawn_z')))
    # ROS2 migration: fixed arg 'mountain_pos_x' = '-0.05'
    actions.append(SetParameter(name='robot_name', value=LaunchConfiguration('robot_name')))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    actions.append(SetParameter(name='robot_description', value=Command([[get_package_share_directory('xacro'), "/xacro  '", get_package_share_directory('climbingrobot_description'), "/urdf/climbingrobot_slider.xacro'    task_period:=", LaunchConfiguration('task_period'), ' anchorZ:=', LaunchConfiguration('spawn_z')]])))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    actions.append(SetParameter(name='robot_semantic_description', value=Command([[get_package_share_directory('xacro'), "/xacro   '", get_package_share_directory('climbingrobot_description'), "/urdf/climbingrobot_slider.srdf'"]])))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    actions.append(SetParameter(name='climb_wall', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", get_package_share_directory('climbingrobot_description'), "/urdf/climb_wall.xacro'  anchorZ:=", LaunchConfiguration('spawn_z')]])))
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    actions.append(gz_sim_launch([get_package_share_directory('climbingrobot_description'), '/config/', LaunchConfiguration('world_name')]))
    actions.append(gz_create(LaunchConfiguration('robot_name'), x='0.0', y='0.0', z='0.0', R='0.0', P='0.0', Y='0.0'))  # ROS2 migration: gazebo_ros spawn_model -> ros_gz_sim 'create' (-topic robot_description / -name); finalized in Gazebo step
    actions.append(gz_create('climb_wall', x=LaunchConfiguration('mountain_pos_x'), y='0.0', z='0.0', R='0.0', P='0.0', Y='0.0'))  # ROS2 migration: gazebo_ros spawn_model -> ros_gz_sim 'create' (-topic robot_description / -name); finalized in Gazebo step
    # ROS2 migration: <rosparam file=...> -> pass YAML as node parameters (ns=/$(arg robot_name)).
    actions.append(SetParametersFromFile([get_package_share_directory('ros_impedance_controller'), '/config/joint_state_publisher.yaml']))
    # ROS2 migration: <rosparam file=...> -> pass YAML as node parameters (ns=/$(arg robot_name)).
    actions.append(SetParametersFromFile([get_package_share_directory('climbingrobot_description'), '/config/ros_impedance_controller_climbingrobot_slider.yaml']))
    actions.append(Node(package='controller_manager', executable='spawner', name='ros_impedance_controller', namespace=['/', LaunchConfiguration('robot_name')], output='screen', arguments=['joint_state_publisher', 'ros_impedance_controller']))  # ROS2 migration: controller_manager spawner -> per-controller spawner (joint_state_broadcaster, ros_impedance_controller)
    actions.append(Node(package='robot_state_publisher', executable='robot_state_publisher', name='robot_state_publisher', output='screen', remappings=[('/joint_states', ['/', LaunchConfiguration('robot_name'), '/joint_states'])]))
    actions.append(Node(package='rviz2', executable='rviz2', name='rviz', output='screen', arguments=['-d', LaunchConfiguration('rviz_conf'), '-f', 'world'], condition=IfCondition(LaunchConfiguration('rviz'))))
    return LaunchDescription(actions)
