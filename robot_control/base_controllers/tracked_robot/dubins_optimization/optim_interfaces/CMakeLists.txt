cmake_minimum_required(VERSION 3.8)
project(optim_interfaces)

# ROS2 migration: catkin -> ament_cmake + rosidl
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  srv/Optim.srv
)

ament_export_dependencies(rosidl_default_runtime)
ament_package()
