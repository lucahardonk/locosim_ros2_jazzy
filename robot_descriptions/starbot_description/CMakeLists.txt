cmake_minimum_required(VERSION 3.8)
project(starbot_description)

# ROS2 migration: catkin -> ament_cmake (resource/description package)
find_package(ament_cmake REQUIRED)

install(DIRECTORY
  config
  launch
  meshes
  robots
  rviz
  urdfs
  gazebo
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS scripts/go0
  DESTINATION lib/${PROJECT_NAME})

ament_package()
