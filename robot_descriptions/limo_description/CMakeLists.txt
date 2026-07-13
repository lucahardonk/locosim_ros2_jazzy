cmake_minimum_required(VERSION 3.8)
project(limo_description)

# ROS2 migration: catkin -> ament_cmake (resource/description package)
find_package(ament_cmake REQUIRED)

install(DIRECTORY
  launch
  meshes
  rviz
  urdf
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS scripts/remote_bringup.sh
  DESTINATION lib/${PROJECT_NAME})

ament_package()
