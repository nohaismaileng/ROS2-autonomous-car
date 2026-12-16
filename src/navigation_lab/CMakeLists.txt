cmake_minimum_required(VERSION 3.8)
project(navigation_lab)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
# uncomment the following section in order to fill in
# further dependencies manually.
# find_package(<dependency> REQUIRED)

find_package(nav2_map_server REQUIRED)
find_package(nav2_amcl REQUIRED)

# Navigation2 core
find_package(nav2_bringup REQUIRED)
find_package(nav2_core REQUIRED)
find_package(nav2_util REQUIRED)

# Localization
find_package(nav2_amcl REQUIRED)

# Map & lifecycle management
find_package(lifecycle_msgs REQUIRED)
find_package(rclcpp REQUIRED)

add_executable(cmd_vel_bridge src/cmd_vel_bridge.cpp) 
ament_target_dependencies(cmd_vel_bridge
  "rclcpp"
  "geometry_msgs"
)
install(TARGETS
  cmd_vel_bridge
  DESTINATION lib/${PROJECT_NAME}
)
install(
  DIRECTORY maps/
  DESTINATION share/${PROJECT_NAME}/maps
)

install(
  DIRECTORY launch/
  DESTINATION share/${PROJECT_NAME}/launch
)

install(
  DIRECTORY config/
  DESTINATION share/${PROJECT_NAME}/config
)

install(
  PROGRAMS scripts/make_map_from_sdf.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
