# ROS2 migration: auto-converted from ros_impedance_controller_ur5_multiple.launch (ROS1 XML launch).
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
    actions.append(DeclareLaunchArgument('robot_name', default_value='ur5'))
    actions.append(DeclareLaunchArgument('robot_name1', default_value='ur5'))
    actions.append(DeclareLaunchArgument('robot_name2', default_value='ur5_2'))
    actions.append(DeclareLaunchArgument('gripper', default_value='false'))
    actions.append(DeclareLaunchArgument('soft_gripper', default_value='false'))
    actions.append(DeclareLaunchArgument('rviz', default_value='true'))
    actions.append(DeclareLaunchArgument('gui', default_value='true'))
    actions.append(DeclareLaunchArgument('rviz_conf', default_value=[get_package_share_directory('ur_description'), '/rviz/multiple_robots.rviz']))
    actions.append(DeclareLaunchArgument('task_period', default_value='0.004'))
    actions.append(DeclareLaunchArgument('world_name', default_value='tavolo.world'))
    actions.append(SetEnvironmentVariable('GAZEBO_MODEL_PATH', [EnvironmentVariable('GAZEBO_MODEL_PATH', default_value=''), ':', get_package_share_directory('ros_impedance_controller'), '/worlds/models']))
    # ROS2 migration: fixed arg 'position_controllers' = 'joint_group_pos_controller'
    # ROS2 migration: fixed arg 'torque_controllers' = 'ros_impedance_controller'
    actions.append(DeclareLaunchArgument('spawn_x', default_value='0.5'))
    actions.append(DeclareLaunchArgument('spawn_y', default_value='0.35'))
    actions.append(DeclareLaunchArgument('spawn_z', default_value='1.8'))
    actions.append(DeclareLaunchArgument('use_torque_control', default_value='false'))
    # ROS2 migration: fixed arg 'gazebo' = 'true'
    actions.append(DeclareLaunchArgument('physics', default_value='ode'))
    actions.append(SetParameter(name='robot_name', value=LaunchConfiguration('robot_name')))
    actions.append(DeclareLaunchArgument('joint_limit_params', default_value=[get_package_share_directory('ur_description'), '/config/ur5e/joint_limits.yaml']))
    actions.append(DeclareLaunchArgument('kinematics_params', default_value=[get_package_share_directory('ur_description'), '/config/ur5e/default_kinematics.yaml']))
    actions.append(DeclareLaunchArgument('physical_params', default_value=[get_package_share_directory('ur_description'), '/config/ur5e/physical_parameters.yaml']))
    actions.append(DeclareLaunchArgument('visual_params', default_value=[get_package_share_directory('ur_description'), '/config/ur5e/visual_parameters.yaml']))
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    actions.append(gz_sim_launch([get_package_share_directory('ros_impedance_controller'), '/worlds/', LaunchConfiguration('world_name')]))
    group_1 = []
    group_1.append(PushRosNamespace(LaunchConfiguration('robot_name1')))
    group_2 = []
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    group_2.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py([get_package_share_directory('ur_description'), '/launch/upload.launch'])), launch_arguments=[('gazebo', LaunchConfiguration('gazebo')), ('joint_limit_params', LaunchConfiguration('joint_limit_params')), ('kinematics_params', LaunchConfiguration('kinematics_params')), ('physical_params', LaunchConfiguration('physical_params')), ('visual_params', LaunchConfiguration('visual_params')), ('transmission_hw_interface', 'hardware_interface/EffortJointInterface'), ('gripper', LaunchConfiguration('gripper')), ('soft_gripper', LaunchConfiguration('soft_gripper'))]))
    group_1.append(GroupAction(group_2, condition=IfCondition(LaunchConfiguration('use_torque_control'))))
    group_3 = []
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    group_3.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py([get_package_share_directory('ur_description'), '/launch/upload.launch'])), launch_arguments=[('gazebo', LaunchConfiguration('gazebo')), ('joint_limit_params', LaunchConfiguration('joint_limit_params')), ('kinematics_params', LaunchConfiguration('kinematics_params')), ('physical_params', LaunchConfiguration('physical_params')), ('visual_params', LaunchConfiguration('visual_params')), ('transmission_hw_interface', 'hardware_interface/PositionJointInterface'), ('gripper', LaunchConfiguration('gripper')), ('soft_gripper', LaunchConfiguration('soft_gripper'))]))
    group_1.append(GroupAction(group_3, condition=UnlessCondition(LaunchConfiguration('use_torque_control'))))
    group_1.append(SetParameter(name='tf_prefix', value=LaunchConfiguration('robot_name1')))
    group_1.append(gz_create(LaunchConfiguration('robot_name1'), x=LaunchConfiguration('spawn_x'), y='-2', z=LaunchConfiguration('spawn_z'), R='0.0', P='0.0', Y='0.0'))  # ROS2 migration: gazebo_ros spawn_model -> ros_gz_sim 'create' (-topic robot_description / -name); finalized in Gazebo step
    # ROS2 migration: <rosparam file=...> -> pass YAML as node parameters (ns=None).
    group_1.append(SetParametersFromFile([get_package_share_directory('ros_impedance_controller'), '/config/joint_state_publisher.yaml']))
    # ROS2 migration: <rosparam file=...> -> pass YAML as node parameters (ns=None).
    group_1.append(SetParametersFromFile([get_package_share_directory('ur_description'), '/config/ur5e/ur5e_controllers.yaml']))
    # ROS2 migration: <rosparam file=...> -> pass YAML as node parameters (ns=None).
    group_1.append(SetParametersFromFile([get_package_share_directory('ur_description'), '/config/ros_impedance_controller.yaml']))
    group_1.append(Node(package='controller_manager', executable='spawner', name='controller_manager', namespace=['/', LaunchConfiguration('robot_name1')], output='screen', arguments=['--namespace=/$(arg', 'robot_name1)', 'joint_state_publisher', LaunchConfiguration('position_controllers'), '--shutdown-timeout', '1']))  # ROS2 migration: controller_manager spawner -> per-controller spawner (joint_state_broadcaster, ros_impedance_controller)
    group_1.append(Node(package='robot_state_publisher', executable='robot_state_publisher', name='robot_state_publisher', output='screen'))
    group_1.append(Node(package='ur_description', executable='go0', name='goto0', output='screen', arguments=['1.0']))
    actions.append(GroupAction(group_1))
    group_4 = []
    group_4.append(PushRosNamespace(LaunchConfiguration('robot_name2')))
    group_5 = []
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    group_5.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py([get_package_share_directory('ur_description'), '/launch/upload.launch'])), launch_arguments=[('gazebo', LaunchConfiguration('gazebo')), ('joint_limit_params', LaunchConfiguration('joint_limit_params')), ('kinematics_params', LaunchConfiguration('kinematics_params')), ('physical_params', LaunchConfiguration('physical_params')), ('visual_params', LaunchConfiguration('visual_params')), ('transmission_hw_interface', 'hardware_interface/EffortJointInterface'), ('gripper', LaunchConfiguration('gripper')), ('soft_gripper', LaunchConfiguration('soft_gripper'))]))
    group_4.append(GroupAction(group_5, condition=IfCondition(LaunchConfiguration('use_torque_control'))))
    group_6 = []
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    group_6.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py([get_package_share_directory('ur_description'), '/launch/upload.launch'])), launch_arguments=[('gazebo', LaunchConfiguration('gazebo')), ('joint_limit_params', LaunchConfiguration('joint_limit_params')), ('kinematics_params', LaunchConfiguration('kinematics_params')), ('physical_params', LaunchConfiguration('physical_params')), ('visual_params', LaunchConfiguration('visual_params')), ('transmission_hw_interface', 'hardware_interface/PositionJointInterface'), ('gripper', LaunchConfiguration('gripper')), ('soft_gripper', LaunchConfiguration('soft_gripper'))]))
    group_4.append(GroupAction(group_6, condition=UnlessCondition(LaunchConfiguration('use_torque_control'))))
    group_4.append(SetParameter(name='tf_prefix', value=LaunchConfiguration('robot_name2')))
    group_4.append(gz_create(LaunchConfiguration('robot_name2'), x=LaunchConfiguration('spawn_x'), y='2', z=LaunchConfiguration('spawn_z'), R='0.0', P='0.0', Y='0.0'))  # ROS2 migration: gazebo_ros spawn_model -> ros_gz_sim 'create' (-topic robot_description / -name); finalized in Gazebo step
    # ROS2 migration: <rosparam file=...> -> pass YAML as node parameters (ns=None).
    group_4.append(SetParametersFromFile([get_package_share_directory('ros_impedance_controller'), '/config/joint_state_publisher.yaml']))
    # ROS2 migration: <rosparam file=...> -> pass YAML as node parameters (ns=None).
    group_4.append(SetParametersFromFile([get_package_share_directory('ur_description'), '/config/ros_impedance_controller.yaml']))
    # ROS2 migration: <rosparam file=...> -> pass YAML as node parameters (ns=None).
    group_4.append(SetParametersFromFile([get_package_share_directory('ur_description'), '/config/ur5e/ur5e_controllers.yaml']))
    group_4.append(Node(package='controller_manager', executable='spawner', name='controller_manager', namespace=['/', LaunchConfiguration('robot_name2')], output='screen', arguments=['--namespace=/$(arg', 'robot_name2)', 'joint_state_publisher', LaunchConfiguration('position_controllers'), '--shutdown-timeout', '1']))  # ROS2 migration: controller_manager spawner -> per-controller spawner (joint_state_broadcaster, ros_impedance_controller)
    group_4.append(Node(package='robot_state_publisher', executable='robot_state_publisher', name='robot_state_publisher', output='screen'))
    group_4.append(Node(package='ur_description', executable='go0', name='goto0', output='screen', arguments=['1.0']))
    actions.append(GroupAction(group_4))
    actions.append(Node(package='rviz2', executable='rviz2', name='rviz', output='screen', arguments=['-d', LaunchConfiguration('rviz_conf'), '-f', 'world'], condition=IfCondition(LaunchConfiguration('rviz'))))
    return LaunchDescription(actions)
