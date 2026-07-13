# ROS2 migration: auto-converted from zed2.launch (ROS1 XML launch).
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
    actions.append(DeclareLaunchArgument('svo_file', default_value=''))
    actions.append(DeclareLaunchArgument('stream', default_value=''))
    actions.append(DeclareLaunchArgument('node_name', default_value='zed_node'))
    actions.append(DeclareLaunchArgument('camera_model', default_value='zed2'))
    actions.append(DeclareLaunchArgument('publish_urdf', default_value='true'))
    actions.append(DeclareLaunchArgument('camera_name', default_value='zed2'))
    actions.append(DeclareLaunchArgument('base_frame', default_value='root_camera_frame'))
    actions.append(DeclareLaunchArgument('cam_pos_x', default_value='0.0'))
    actions.append(DeclareLaunchArgument('cam_pos_y', default_value='0.0'))
    actions.append(DeclareLaunchArgument('cam_pos_z', default_value='0.0'))
    actions.append(DeclareLaunchArgument('cam_roll', default_value='0.0'))
    actions.append(DeclareLaunchArgument('cam_pitch', default_value='0.0'))
    actions.append(DeclareLaunchArgument('cam_yaw', default_value='0.0'))
    actions.append(DeclareLaunchArgument('rviz', default_value='false'))
    group_1 = []
    group_1.append(PushRosNamespace(LaunchConfiguration('camera_name')))
    # ROS2 migration: <include> -> IncludeLaunchDescription (referenced .launch converted to .launch.py)
    group_1.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(_as_launch_py([get_package_share_directory('zed_wrapper'), '/launch/include/zed_camera.launch.xml'])), launch_arguments=[('camera_name', LaunchConfiguration('camera_name')), ('svo_file', LaunchConfiguration('svo_file')), ('stream', LaunchConfiguration('stream')), ('node_name', LaunchConfiguration('node_name')), ('camera_model', LaunchConfiguration('camera_model')), ('base_frame', LaunchConfiguration('base_frame')), ('publish_urdf', LaunchConfiguration('publish_urdf')), ('cam_pos_x', LaunchConfiguration('cam_pos_x')), ('cam_pos_y', LaunchConfiguration('cam_pos_y')), ('cam_pos_z', LaunchConfiguration('cam_pos_z')), ('cam_roll', LaunchConfiguration('cam_roll')), ('cam_pitch', LaunchConfiguration('cam_pitch')), ('cam_yaw', LaunchConfiguration('cam_yaw'))]))
    actions.append(GroupAction(group_1))
    actions.append(Node(package='tf', executable='static_transform_publisher', name='world_to_base_link', output='screen', arguments=['1.00689257', '-0.21422226', '0.34962005', '-0.02216', '-0.40428', '0.0211', 'root_camera_frame', 'base_link', '1']))
    actions.append(Node(package='rviz2', executable='rviz2', name='rviz', output='screen', arguments=['-d', get_package_share_directory('zed_wrapper'), '/cfg/conf.rviz', '-f', 'base_link'], condition=IfCondition(LaunchConfiguration('rviz'))))
    return LaunchDescription(actions)
