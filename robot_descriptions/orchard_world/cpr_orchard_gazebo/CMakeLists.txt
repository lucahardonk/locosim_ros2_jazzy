cmake_minimum_required(VERSION 3.8)
project(cpr_orchard_gazebo)

# ROS2 migration: catkin -> ament_cmake (resource/description package)
find_package(ament_cmake REQUIRED)

install(DIRECTORY
  launch
  meshes
  rviz
  urdf
  worlds
  blender
  docs
  images
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
