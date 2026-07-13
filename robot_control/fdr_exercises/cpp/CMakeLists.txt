cmake_minimum_required(VERSION 3.8)
project(fdr_exercise)

# ROS2 migration: catkin -> ament_cmake
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(Eigen3 3.3 REQUIRED)

# ROS2 migration: custom_joint_publisher.cpp ported roscpp -> rclcpp.
add_executable(custom_joint_publisher custom_joint_publisher.cpp)
target_include_directories(custom_joint_publisher PRIVATE include ${EIGEN3_INCLUDE_DIRS})
ament_target_dependencies(custom_joint_publisher rclcpp std_msgs sensor_msgs)
install(TARGETS custom_joint_publisher DESTINATION lib/${PROJECT_NAME})

# Install resource dirs if present
install(DIRECTORY include/
  DESTINATION include/${PROJECT_NAME}
  FILES_MATCHING PATTERN "*.h")

ament_package()
