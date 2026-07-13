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
    actions.append(DeclareLaunchArgument('sensors', default_value='true'))
    actions.append(DeclareLaunchArgument('robot_name', default_value='aliengo'))
    actions.append(DeclareLaunchArgument('task_period', default_value='0.004'))
    actions.append(DeclareLaunchArgument('arm_enabled', default_value='false'))
    actions.append(DeclareLaunchArgument('arm_name', default_value='kinova'))
    actions.append(DeclareLaunchArgument('urdf_file', default_value=[TextSubstitution(text="$(eval find(arg('robot_name')"), " + '_description') + '/robots/' + arg('robot_name') + '.urdf.xacro')"]))
    actions.append(DeclareLaunchArgument('srdf_file', default_value=[TextSubstitution(text="$(eval find(arg('robot_name')"), " + '_description') + '/robots/' + arg('robot_name') + '.srdf.xacro')"]))
    actions.append(DeclareLaunchArgument('srdf_file_arm', default_value=[TextSubstitution(text="$(eval find(arg('robot_name')"), " + '_description') + '/robots/' + arg('robot_name') + '_' + arg('arm_name') + '.srdf.xacro')"]))
    actions.append(DeclareLaunchArgument('load_force_sensors', default_value='false'))
    actions.append(SetParameter(name='task_period', value=LaunchConfiguration('task_period')))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    actions.append(SetParameter(name='robot_description', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", LaunchConfiguration('urdf_file'), "'         arm_enabled:=", LaunchConfiguration('arm_enabled'), ' arm_name:=', LaunchConfiguration('arm_name'), ' floating_base_link:=true sensors:=', LaunchConfiguration('sensors'), ' task_period:=', LaunchConfiguration('task_period')]])))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    actions.append(SetParameter(name='gazebo_robot_description', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", LaunchConfiguration('urdf_file'), "'         arm_enabled:=", LaunchConfiguration('arm_enabled'), ' arm_name:=', LaunchConfiguration('arm_name'), ' floating_base_link:=false sensors:=', LaunchConfiguration('sensors'), ' task_period:=', LaunchConfiguration('task_period')]])))
    group_1 = []
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    group_1.append(SetParameter(name='robot_semantic_description', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", LaunchConfiguration('srdf_file_arm'), "'"]])))
    actions.append(GroupAction(group_1, condition=IfCondition(LaunchConfiguration('arm_enabled'))))
    group_2 = []
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    group_2.append(SetParameter(name='robot_semantic_description', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", LaunchConfiguration('srdf_file'), "'"]])))
    actions.append(GroupAction(group_2, condition=UnlessCondition(LaunchConfiguration('arm_enabled'))))
    return LaunchDescription(actions)
