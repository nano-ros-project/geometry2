# A plain CMake consumer of the INSTALLED packages: `find_package` and link
# `tf2_geometry_msgs::tf2_geometry_msgs` / `tf2_eigen::tf2_eigen`, then each
# port's runtime test. The message stand-ins (`tf2-msgs/`) play the part of
# the consumer's message packages. Run by the `install` job of
# .github/workflows/nros.yml.
cmake_minimum_required(VERSION 3.16)
project(geometry2_consumer CXX)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
find_package(tf2 REQUIRED)
find_package(tf2_geometry_msgs REQUIRED)
find_package(tf2_eigen REQUIRED)
set(_tests "${CMAKE_CURRENT_LIST_DIR}/..")

add_executable(tf2_consumer_runtime "${_tests}/tf2_port_runtime.cpp")
target_include_directories(tf2_consumer_runtime PRIVATE "${_tests}" "${_tests}/tf2-msgs")
target_link_libraries(tf2_consumer_runtime PRIVATE tf2_geometry_msgs::tf2_geometry_msgs)

add_executable(tf2_eigen_consumer_runtime "${_tests}/../../../tf2_eigen/test/nros/tf2_eigen_port_runtime.cpp")
target_include_directories(tf2_eigen_consumer_runtime PRIVATE "${_tests}/tf2-msgs")
target_link_libraries(tf2_eigen_consumer_runtime PRIVATE tf2_eigen::tf2_eigen)
