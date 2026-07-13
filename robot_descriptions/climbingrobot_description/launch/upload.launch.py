# ROS2 migration: auto-converted from upload.launch (ROS1 XML launch).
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
    actions.append(DeclareLaunchArgument('task_period', default_value='0.004'))
    actions.append(DeclareLaunchArgument('robot_name', default_value='climbingrobot2'))
    actions.append(DeclareLaunchArgument('wall_inclination', default_value='0.0'))
    actions.append(DeclareLaunchArgument('spawn_x', default_value='0.'))
    actions.append(DeclareLaunchArgument('spawn_y', default_value='0.'))
    actions.append(DeclareLaunchArgument('spawn_z', default_value='20.'))
    actions.append(DeclareLaunchArgument('spawn_2x', default_value='0.'))
    actions.append(DeclareLaunchArgument('spawn_2y', default_value='5.'))
    actions.append(DeclareLaunchArgument('spawn_2z', default_value='20'))
    actions.append(DeclareLaunchArgument('obstacle', default_value='false'))
    actions.append(DeclareLaunchArgument('obstacle_location_x', default_value='-0.5'))
    actions.append(DeclareLaunchArgument('obstacle_location_y', default_value='2.5'))
    actions.append(DeclareLaunchArgument('obstacle_location_z', default_value='-6'))
    actions.append(DeclareLaunchArgument('obstacle_size_x', default_value='1.5'))
    actions.append(DeclareLaunchArgument('obstacle_size_y', default_value='1.5'))
    actions.append(DeclareLaunchArgument('obstacle_size_z', default_value='0.866'))
    actions.append(DeclareLaunchArgument('double_propeller', default_value='false'))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    actions.append(SetParameter(name='robot_description', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", get_package_share_directory('climbingrobot_description'), '/urdf/', LaunchConfiguration('robot_name'), ".xacro'        task_period:=", LaunchConfiguration('task_period'), '  anchorX:=', LaunchConfiguration('spawn_x'), '  anchorY:=', LaunchConfiguration('spawn_y'), ' anchorZ:=', LaunchConfiguration('spawn_z'), '         anchor2X:=', LaunchConfiguration('spawn_2x'), '  anchor2Y:=', LaunchConfiguration('spawn_2y'), '  anchor2Z:=', LaunchConfiguration('spawn_2z'), ' double_propeller:=', LaunchConfiguration('double_propeller')]])))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    actions.append(SetParameter(name='robot_semantic_description', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", get_package_share_directory('climbingrobot_description'), '/urdf/', LaunchConfiguration('robot_name'), ".xacro'  "]])))
    group_1 = []
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    group_1.append(SetParameter(name='climb_wall', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", get_package_share_directory('climbingrobot_description'), "/urdf/climb_wall2.xacro'  anchorZ:=", LaunchConfiguration('spawn_z'), '   wall_inclination:=', LaunchConfiguration('wall_inclination'), '              obstacle:=', LaunchConfiguration('obstacle'), ' obstacle_location_x:=', LaunchConfiguration('obstacle_location_x'), '  obstacle_location_y:=', LaunchConfiguration('obstacle_location_y'), '             obstacle_location_z:=', LaunchConfiguration('obstacle_location_z'), ' obstacle_size_x:=', LaunchConfiguration('obstacle_size_x'), '  obstacle_size_y:=', LaunchConfiguration('obstacle_size_y'), ' obstacle_size_z:=', LaunchConfiguration('obstacle_size_z')]])))
    actions.append(GroupAction(group_1, condition=IfCondition(LaunchConfiguration('obstacle'))))
    return LaunchDescription(actions)
