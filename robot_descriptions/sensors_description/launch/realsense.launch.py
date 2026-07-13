# ROS2 migration: auto-converted from realsense.launch (ROS1 XML launch).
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
    actions.append(DeclareLaunchArgument('serial_no1', default_value='750612070733'))
    actions.append(DeclareLaunchArgument('serial_no2', default_value='740112071450'))
    actions.append(DeclareLaunchArgument('json_file_path', default_value=''))
    actions.append(DeclareLaunchArgument('manager', default_value='realsense2_camera_manager'))
    actions.append(DeclareLaunchArgument('bond', default_value='false'))
    actions.append(DeclareLaunchArgument('respawn', default_value=LaunchConfiguration('bond')))
    actions.append(DeclareLaunchArgument('launch_robot_state_publisher', default_value='false'))
    actions.append(DeclareLaunchArgument('realsense_front', default_value='true'))
    actions.append(DeclareLaunchArgument('realsense_back', default_value='false'))
    group_1 = []
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    group_1.append(SetParameter(name='robot_description', value=Command([[get_package_share_directory('xacro'), "/xacro --inorder '", get_package_share_directory('sensors_description'), "/urdfs/sensors/standalone_realsense.urdf.xacro' name:=realsense"]])))
    group_1.append(Node(package='robot_state_publisher', executable='state_publisher', name='realsense_state_publisher', output='screen'))
    actions.append(GroupAction(group_1, condition=IfCondition(LaunchConfiguration('launch_robot_state_publisher'))))
    group_2 = []
    group_2.append(PushRosNamespace('realsense/front'))
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    group_2.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py([get_package_share_directory('realsense2_camera'), '/launch/includes/nodelet.launch.xml'])), launch_arguments=[('serial_no', LaunchConfiguration('serial_no1')), ('manager', [LaunchConfiguration('manager'), '_front']), ('json_file_path', LaunchConfiguration('json_file_path')), ('depth_width', '848'), ('depth_height', '480'), ('depth_fps', '90'), ('color_width', '848'), ('color_height', '480'), ('color_fps', '30'), ('enable_depth', 'true'), ('enable_color', 'false'), ('enable_infra1', 'false'), ('enable_infra2', 'false'), ('enable_fisheye', 'false'), ('enable_imu', 'false'), ('enable_pointcloud', 'false'), ('enable_sync', 'true'), ('spatial_filter', 'false'), ('spatial_alpha', '0.5'), ('spatial_delta', '8'), ('spatial_iterations', '5'), ('temporal_filter', 'false'), ('temporal_alpha', '0.5'), ('temporal_delta', '20'), ('temporal_persistence', '7'), ('holes_filter', 'false'), ('holes_filling_mode', '1'), ('decimation_filter', 'false'), ('dec_downsample_scale', '2'), ('base_frame_id', 'front/camera_link'), ('depth_frame_id', 'front/camera_depth_frame'), ('depth_optical_frame_id', 'front/camera_depth_optical_frame')]))
    group_2.append(Node(package='nodelet', executable='nodelet', name='points_xyz_sw_registered', output='screen', arguments=['load', 'depth_image_proc/point_cloud_xyz', LaunchConfiguration('manager'), '_front', LaunchConfiguration('bond')], remappings=[('camera_info', 'depth/camera_info'), ('image_rect', 'depth/image_rect_raw'), ('points', 'depth/points')]))
    actions.append(GroupAction(group_2))
    group_3 = []
    group_3.append(PushRosNamespace('realsense/back'))
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    group_3.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py([get_package_share_directory('realsense2_camera'), '/launch/includes/nodelet.launch.xml'])), launch_arguments=[('serial_no', LaunchConfiguration('serial_no2')), ('manager', [LaunchConfiguration('manager'), '_back']), ('json_file_path', LaunchConfiguration('json_file_path')), ('depth_width', '848'), ('depth_height', '480'), ('depth_fps', '90'), ('color_width', '848'), ('color_height', '480'), ('color_fps', '30'), ('enable_depth', 'true'), ('enable_color', 'false'), ('enable_infra1', 'false'), ('enable_infra2', 'false'), ('enable_fisheye', 'false'), ('enable_imu', 'false'), ('enable_pointcloud', 'false'), ('enable_sync', 'true'), ('spatial_filter', 'false'), ('spatial_alpha', '0.5'), ('spatial_delta', '8'), ('spatial_iterations', '5'), ('temporal_filter', 'false'), ('temporal_alpha', '0.5'), ('temporal_delta', '20'), ('temporal_persistence', '7'), ('holes_filter', 'false'), ('holes_filling_mode', '1'), ('decimation_filter', 'false'), ('dec_downsample_scale', '2'), ('base_frame_id', 'back/camera_link'), ('depth_frame_id', 'back/camera_depth_frame'), ('depth_optical_frame_id', 'back/camera_depth_optical_frame')]))
    group_3.append(Node(package='nodelet', executable='nodelet', name='points_xyz_sw_registered', output='screen', arguments=['load', 'depth_image_proc/point_cloud_xyz', LaunchConfiguration('manager'), '_back', LaunchConfiguration('bond')], remappings=[('camera_info', 'depth/camera_info'), ('image_rect', 'depth/image_rect_raw'), ('points', 'depth/points')]))
    actions.append(GroupAction(group_3, condition=IfCondition(LaunchConfiguration('realsense_back'))))
    return LaunchDescription(actions)
