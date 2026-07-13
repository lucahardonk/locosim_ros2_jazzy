cmake_minimum_required(VERSION 3.8)
project(ros_impedance_controller)

# ROS2 migration: catkin -> ament_cmake
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_lifecycle REQUIRED)
find_package(controller_interface REQUIRED)
find_package(hardware_interface REQUIRED)
find_package(pluginlib REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(std_msgs REQUIRED)
find_package(realtime_tools REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(Eigen3 REQUIRED)

# ROS2 migration: messages/services generated via rosidl (was add_message_files /
# add_service_files / generate_messages)
rosidl_generate_interfaces(${PROJECT_NAME}
  msg/EffortPid.msg
  msg/Pid.msg
  srv/SetPids.srv
  srv/GenericFloat.srv
  DEPENDENCIES std_msgs
)

# ---------------------------------------------------------------------------
# ros2_control controller plugin library
# ---------------------------------------------------------------------------
# NOTE: rosidl_generate_interfaces() above already creates a target named
# ${PROJECT_NAME}, so the C++ library MUST use a different target name to avoid
# the CMake "target already exists" error. The plugin library is therefore
# named ${PROJECT_NAME}_controller -> libros_impedance_controller_controller.so
# (kept in sync with the <library path=...> in controller_plugin.xml).
set(LIBRARY_NAME ${PROJECT_NAME}_controller)

add_library(${LIBRARY_NAME} SHARED
  src/controller.cpp)

target_include_directories(${LIBRARY_NAME} PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>
  ${EIGEN3_INCLUDE_DIRS})

ament_target_dependencies(${LIBRARY_NAME}
  rclcpp
  rclcpp_lifecycle
  controller_interface
  hardware_interface
  pluginlib
  sensor_msgs
  std_msgs
  realtime_tools)

# Link against the message/service typesupport generated in this same package.
rosidl_get_typesupport_target(cpp_typesupport_target ${PROJECT_NAME} rosidl_typesupport_cpp)
target_link_libraries(${LIBRARY_NAME} ${cpp_typesupport_target})

# Export the controller_interface plugin description (was pluginlib for ros_control)
pluginlib_export_plugin_description_file(controller_interface controller_plugin.xml)

install(TARGETS ${LIBRARY_NAME}
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION bin)

install(DIRECTORY include/
  DESTINATION include)

# Install plugin description + resource directories (ROS2 share layout)
install(FILES controller_plugin.xml
  DESTINATION share/${PROJECT_NAME})

install(DIRECTORY launch config worlds
  DESTINATION share/${PROJECT_NAME})

ament_export_include_directories(include)
ament_export_libraries(${LIBRARY_NAME})
ament_export_dependencies(
  rclcpp
  rclcpp_lifecycle
  controller_interface
  hardware_interface
  pluginlib
  sensor_msgs
  std_msgs
  realtime_tools
  rosidl_default_runtime)

ament_package()
