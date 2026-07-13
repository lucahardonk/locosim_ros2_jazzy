# ROS2 migration: auto-converted from zed_no_tf.launch (ROS1 XML launch).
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
    """ROS2 migration helper: a <rosparam file=...> becomes node parameters.
    Placeholder pass-through kept so generated launch files import cleanly; wire
    the YAML into the relevant controller_manager/node `parameters=[...]`."""
    return SetEnvironmentVariable('_ROSPARAM_FILE_PLACEHOLDER', str(path))


def generate_launch_description():
    actions = []
    actions.append(DeclareLaunchArgument('camera_name', default_value='zed2'))
    actions.append(DeclareLaunchArgument('camera_model', default_value='zed2'))
    actions.append(DeclareLaunchArgument('node_name', default_value='zed_node'))
    actions.append(DeclareLaunchArgument('svo_file', default_value=''))
    actions.append(DeclareLaunchArgument('stream', default_value=''))
    actions.append(DeclareLaunchArgument('base_frame', default_value='base_link'))
    actions.append(DeclareLaunchArgument('publish_urdf', default_value='true'))
    actions.append(DeclareLaunchArgument('camera_id', default_value='0'))
    actions.append(DeclareLaunchArgument('gpu_id', default_value='-1'))
    actions.append(DeclareLaunchArgument('cam_pos_x', default_value='0.0'))
    actions.append(DeclareLaunchArgument('cam_pos_y', default_value='0.0'))
    actions.append(DeclareLaunchArgument('cam_pos_z', default_value='0.0'))
    actions.append(DeclareLaunchArgument('cam_roll', default_value='0.0'))
    actions.append(DeclareLaunchArgument('cam_pitch', default_value='0.0'))
    actions.append(DeclareLaunchArgument('cam_yaw', default_value='0.0'))
    group_1 = []
    # ROS2 migration: <param command=...> (e.g. xacro) -> pass robot_description
    # via a robot_state_publisher node parameter using Command([...]).
    group_1.append(SetParameter(name='zed_description', value=Command([[get_package_share_directory('xacro'), "/xacro '", get_package_share_directory('zed_wrapper'), "/urdf/zed_descr.urdf.xacro'                         camera_name:=", LaunchConfiguration('camera_name'), '                         camera_model:=', LaunchConfiguration('camera_model'), '                         base_frame:=', LaunchConfiguration('base_frame'), '                         cam_pos_x:=', LaunchConfiguration('cam_pos_x'), '                         cam_pos_y:=', LaunchConfiguration('cam_pos_y'), '                         cam_pos_z:=', LaunchConfiguration('cam_pos_z'), '                         cam_roll:=', LaunchConfiguration('cam_roll'), '                         cam_pitch:=', LaunchConfiguration('cam_pitch'), '                         cam_yaw:=', LaunchConfiguration('cam_yaw')]])))
    group_1.append(Node(package='robot_state_publisher', executable='robot_state_publisher', name='zed_state_publisher', output='screen', remappings=[('robot_description', 'zed_description')]))
    actions.append(GroupAction(group_1, condition=IfCondition(LaunchConfiguration('publish_urdf'))))
    actions.append(Node(package='zed_wrapper', executable='zed_wrapper_node', name=LaunchConfiguration('node_name'), output='screen', parameters=[{'general/camera_name': LaunchConfiguration('camera_name')}, {'general/base_frame': LaunchConfiguration('base_frame')}, {'svo_file': LaunchConfiguration('svo_file')}, {'stream': LaunchConfiguration('stream')}, {'general/zed_id': LaunchConfiguration('camera_id')}, {'general/gpu_id': LaunchConfiguration('gpu_id')}, {'pos_tracking/publish_tf': 'false'}, {'pos_tracking/publish_map_tf': 'false'}]))
    return LaunchDescription(actions)
