# ROS2 migration: auto-converted from single.launch (ROS1 XML launch).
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
    actions.append(DeclareLaunchArgument('markerId', default_value='1'))
    actions.append(DeclareLaunchArgument('markerSize', default_value='0.08'))
    actions.append(DeclareLaunchArgument('marker_frame', default_value='aruco_marker_frame'))
    actions.append(DeclareLaunchArgument('corner_refinement', default_value='LINES'))
    actions.append(DeclareLaunchArgument('ref_frame', default_value=''))
    actions.append(Node(package='aruco_ros', executable='single', name='aruco_single', output='screen', remappings=[('/camera_info', '/ur5/zed_node/rgb/camera_info'), ('/image', '/ur5/zed_node/rgb/image_rect_color')], parameters=[{'image_is_rectified': 'True'}, {'marker_size': LaunchConfiguration('markerSize')}, {'marker_id': LaunchConfiguration('markerId')}, {'reference_frame': LaunchConfiguration('ref_frame')}, {'camera_frame': 'zed2_left_camera_optical_frame'}, {'marker_frame': LaunchConfiguration('marker_frame')}, {'corner_refinement': LaunchConfiguration('corner_refinement')}]))
    return LaunchDescription(actions)
