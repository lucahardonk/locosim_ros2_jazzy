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
    actions.append(DeclareLaunchArgument('gazebo', default_value='false'))
    actions.append(DeclareLaunchArgument('gripper', default_value='false'))
    actions.append(DeclareLaunchArgument('soft_gripper', default_value='true'))
    actions.append(DeclareLaunchArgument('robotiq_gripper', default_value='false'))
    actions.append(DeclareLaunchArgument('vision_sensor', default_value='true'))
    actions.append(DeclareLaunchArgument('robot_name', default_value='ur5'))
    actions.append(DeclareLaunchArgument('joint_limit_params', default_value=[get_package_share_directory('ur_description'), '/config/ur5e/joint_limits.yaml']))
    actions.append(DeclareLaunchArgument('kinematics_params', default_value=[get_package_share_directory('ur_description'), '/config/ur5e/default_kinematics.yaml']))
    actions.append(DeclareLaunchArgument('physical_params', default_value=[get_package_share_directory('ur_description'), '/config/ur5e/physical_parameters.yaml']))
    actions.append(DeclareLaunchArgument('visual_params', default_value=[get_package_share_directory('ur_description'), '/config/ur5e/visual_parameters.yaml']))
    actions.append(DeclareLaunchArgument('transmission_hw_interface', default_value='hardware_interface/EffortJointInterface'))
    actions.append(DeclareLaunchArgument('safety_limits', default_value='false'))
    actions.append(DeclareLaunchArgument('safety_pos_margin', default_value='0.15'))
    actions.append(DeclareLaunchArgument('safety_k_position', default_value='20'))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    actions.append(SetParameter(name='$(arg robot_name)/robot_description', value=Command([[get_package_share_directory('xacro'), "/xacro '", get_package_share_directory('ur_description'), "/urdf/ur5.urdf.xacro'     joint_limit_params:=", LaunchConfiguration('joint_limit_params'), '     kinematics_params:=', LaunchConfiguration('kinematics_params'), '     physical_params:=', LaunchConfiguration('physical_params'), '     visual_params:=', LaunchConfiguration('visual_params'), '     transmission_hw_interface:=', LaunchConfiguration('transmission_hw_interface'), '     safety_limits:=', LaunchConfiguration('safety_limits'), '     safety_pos_margin:=', LaunchConfiguration('safety_pos_margin'), '     safety_k_position:=', LaunchConfiguration('safety_k_position'), '     vision_sensor:=', LaunchConfiguration('vision_sensor'), '     gazebo:=', LaunchConfiguration('gazebo'), '     gripper:=', LaunchConfiguration('gripper'), '     soft_gripper:=', LaunchConfiguration('soft_gripper'), '     robotiq_gripper:=', LaunchConfiguration('robotiq_gripper')]])))
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    actions.append(SetParameter(name='robot_semantic_description', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", get_package_share_directory('ur_description'), "/urdf/ur5.srdf.xacro'"]])))
    actions.append(SetParameter(name='soft_gripper', value=LaunchConfiguration('soft_gripper')))
    return LaunchDescription(actions)
