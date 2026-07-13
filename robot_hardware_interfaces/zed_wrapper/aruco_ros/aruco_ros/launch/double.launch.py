# ROS2 migration: auto-converted from double.launch (ROS1 XML launch).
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
    actions.append(DeclareLaunchArgument('marker1Id', default_value='582'))
    actions.append(DeclareLaunchArgument('marker2Id', default_value='26'))
    actions.append(DeclareLaunchArgument('markerSize', default_value='0.04'))
    actions.append(DeclareLaunchArgument('eye', default_value='left'))
    actions.append(DeclareLaunchArgument('dct_normalization', default_value='True'))
    actions.append(DeclareLaunchArgument('dct_filter_size', default_value='2'))
    actions.append(DeclareLaunchArgument('marker1_frame', default_value='marker_hand_frame'))
    actions.append(DeclareLaunchArgument('marker2_frame', default_value='marker_object_frame'))
    actions.append(Node(package='aruco_ros', executable='double', name='aruco_simple', output='screen', remappings=[('/camera_info', ['/stereo/', LaunchConfiguration('eye'), '/camera_info']), ('/image', ['/stereo/', LaunchConfiguration('eye'), '/image_rect_color'])], parameters=[{'image_is_rectified': 'True'}, {'marker_size': LaunchConfiguration('markerSize')}, {'marker_id1': LaunchConfiguration('marker1Id')}, {'marker_id2': LaunchConfiguration('marker2Id')}, {'normalizeImage': LaunchConfiguration('dct_normalization')}, {'dct_components_to_remove': LaunchConfiguration('dct_filter_size')}, {'parent_name': ['stereo_gazebo_', LaunchConfiguration('eye'), '_camera_optical_frame']}, {'child_name1': LaunchConfiguration('marker1_frame')}, {'child_name2': LaunchConfiguration('marker2_frame')}]))
    return LaunchDescription(actions)
