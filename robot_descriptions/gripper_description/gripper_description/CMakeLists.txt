cmake_minimum_required(VERSION 3.8)
project(gripper_description)

# ROS2 migration: catkin -> ament_cmake (resource/description package)
find_package(ament_cmake REQUIRED)

install(DIRECTORY
  launch
  meshes
  rviz
  urdf
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
