cmake_minimum_required(VERSION 3.16)
project(tf2_geometry_msgs CXX)

# nano-ros port (see UPSTREAM.toml): the header-only `tf2_geometry_msgs::tf2_geometry_msgs` target,
# installed where upstream installs it (include/tf2_geometry_msgs). Its headers include
# `geometry_msgs`, which a nano-ros build supplies from its own message packages;
# the target does not link one, so the consumer's message package is the one
# that compiles. With ament_cmake on the path the package exports the target
# the ament way; without it, a plain CMake package config does the same, so
# `find_package(tf2_geometry_msgs)` works in a colcon, rosup or plain CMake build alike.

find_package(ament_cmake QUIET)
find_package(tf2 REQUIRED)

add_library(tf2_geometry_msgs INTERFACE)
add_library(tf2_geometry_msgs::tf2_geometry_msgs ALIAS tf2_geometry_msgs)
target_include_directories(tf2_geometry_msgs INTERFACE
  "$<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>"
  "$<INSTALL_INTERFACE:include/tf2_geometry_msgs>")
target_compile_features(tf2_geometry_msgs INTERFACE cxx_std_17)
target_link_libraries(tf2_geometry_msgs INTERFACE tf2::tf2)
install(TARGETS tf2_geometry_msgs EXPORT export_tf2_geometry_msgs)

# The ported headers, exactly the manifest's (scripts/nros/check-port.py).
set(_nros_headers
# nros:headers-begin
include/tf2_geometry_msgs/tf2_geometry_msgs.h
include/tf2_geometry_msgs/tf2_geometry_msgs.hpp
# nros:headers-end
)
foreach(_h IN LISTS _nros_headers)
  get_filename_component(_d "${_h}" DIRECTORY)
  string(REGEX REPLACE "^include/?" "" _d "${_d}")
  install(FILES "${_h}" DESTINATION "include/tf2_geometry_msgs/${_d}")
endforeach()

if(ament_cmake_FOUND)
  ament_export_include_directories("include/tf2_geometry_msgs")
  ament_export_targets(export_tf2_geometry_msgs)
  ament_export_dependencies(tf2)
  ament_package()
else()
  include(CMakePackageConfigHelpers)
  install(EXPORT export_tf2_geometry_msgs NAMESPACE tf2_geometry_msgs:: FILE tf2_geometry_msgsTargets.cmake
    DESTINATION share/tf2_geometry_msgs/cmake)
  file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/tf2_geometry_msgsConfig.cmake"
    "include(CMakeFindDependencyMacro)\nfind_dependency(tf2)\ninclude(\"\${CMAKE_CURRENT_LIST_DIR}/tf2_geometry_msgsTargets.cmake\")\n")
  write_basic_package_version_file("${CMAKE_CURRENT_BINARY_DIR}/tf2_geometry_msgsConfigVersion.cmake"
    VERSION 0.25.24 COMPATIBILITY SameMajorVersion)
  install(FILES "${CMAKE_CURRENT_BINARY_DIR}/tf2_geometry_msgsConfig.cmake"
    "${CMAKE_CURRENT_BINARY_DIR}/tf2_geometry_msgsConfigVersion.cmake"
    DESTINATION share/tf2_geometry_msgs/cmake)
endif()
