cmake_minimum_required(VERSION 3.8)
project(sensors_description)

# ROS2 migration: catkin -> ament_cmake (resource/description package)
find_package(ament_cmake REQUIRED)

install(DIRECTORY
  launch
  meshes
  urdfs
  doc
  include
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
