cmake_minimum_required(VERSION 3.8)
project(set_damping_plugin)

if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()

# ROS2 / Gazebo Harmonic migration: catkin -> ament_cmake + rosidl, Gazebo
# Classic model plugin -> gz-sim8 (Harmonic) system plugin.
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(gz-cmake3 REQUIRED)
find_package(gz-plugin2 REQUIRED COMPONENTS register)
find_package(gz-sim8 REQUIRED)
find_package(gz-transport13 REQUIRED)
find_package(gz-msgs10 REQUIRED)

# Keep the SetFloat service definition available for the optional ROS2 bridge node.
rosidl_generate_interfaces(${PROJECT_NAME}
  srv/SetFloat.srv
)

set(GZ_PLUGIN_VER ${gz-plugin2_VERSION_MAJOR})
set(GZ_SIM_VER ${gz-sim8_VERSION_MAJOR})
set(GZ_TRANSPORT_VER ${gz-transport13_VERSION_MAJOR})
set(GZ_MSGS_VER ${gz-msgs10_VERSION_MAJOR})

add_library(DynamicJointDampingPlugin SHARED src/dynamic_joint_damping_plugin.cpp)
target_link_libraries(DynamicJointDampingPlugin
  gz-sim${GZ_SIM_VER}::gz-sim${GZ_SIM_VER}
  gz-plugin${GZ_PLUGIN_VER}::gz-plugin${GZ_PLUGIN_VER}
  gz-transport${GZ_TRANSPORT_VER}::gz-transport${GZ_TRANSPORT_VER}
  gz-msgs${GZ_MSGS_VER}::gz-msgs${GZ_MSGS_VER})

install(TARGETS DynamicJointDampingPlugin
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION bin)

ament_environment_hooks(
  "${CMAKE_CURRENT_SOURCE_DIR}/hooks/${PROJECT_NAME}.dsv.in")

ament_export_dependencies(rosidl_default_runtime)
ament_package()
