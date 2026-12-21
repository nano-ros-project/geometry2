cmake_minimum_required(VERSION 3.16)
project(tf2_eigen CXX)

# nano-ros port (see UPSTREAM.toml): the header-only `tf2_eigen::tf2_eigen` target,
# installed where upstream installs it (include/tf2_eigen). Its headers include
# `geometry_msgs`, which a nano-ros build supplies from its own message packages;
# the target does not link one, so the consumer's message package is the one
# that compiles. With ament_cmake on the path the package exports the target
# the ament way; without it, a plain CMake package config does the same, so
# `find_package(tf2_eigen)` works in a colcon, rosup or plain CMake build alike.

find_package(ament_cmake QUIET)
find_package(tf2 REQUIRED)
find_package(Eigen3 REQUIRED NO_MODULE)

add_library(tf2_eigen INTERFACE)
add_library(tf2_eigen::tf2_eigen ALIAS tf2_eigen)
target_include_directories(tf2_eigen INTERFACE
  "$<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>"
  "$<INSTALL_INTERFACE:include/tf2_eigen>")
target_compile_features(tf2_eigen INTERFACE cxx_std_17)
target_link_libraries(tf2_eigen INTERFACE tf2::tf2 Eigen3::Eigen)
install(TARGETS tf2_eigen EXPORT export_tf2_eigen)

# The ported headers, exactly the manifest's (scripts/nros/check-port.py).
set(_nros_headers
# nros:headers-begin
include/tf2_eigen/tf2_eigen.h
include/tf2_eigen/tf2_eigen.hpp
# nros:headers-end
)
foreach(_h IN LISTS _nros_headers)
  get_filename_component(_d "${_h}" DIRECTORY)
  string(REGEX REPLACE "^include/?" "" _d "${_d}")
  install(FILES "${_h}" DESTINATION "include/tf2_eigen/${_d}")
endforeach()

if(ament_cmake_FOUND)
  ament_export_include_directories("include/tf2_eigen")
  ament_export_targets(export_tf2_eigen)
  ament_export_dependencies(tf2 Eigen3)
  ament_package()
else()
  include(CMakePackageConfigHelpers)
  install(EXPORT export_tf2_eigen NAMESPACE tf2_eigen:: FILE tf2_eigenTargets.cmake
    DESTINATION share/tf2_eigen/cmake)
  file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/tf2_eigenConfig.cmake"
    "include(CMakeFindDependencyMacro)\nfind_dependency(tf2)\nfind_dependency(Eigen3 NO_MODULE)\ninclude(\"\${CMAKE_CURRENT_LIST_DIR}/tf2_eigenTargets.cmake\")\n")
  write_basic_package_version_file("${CMAKE_CURRENT_BINARY_DIR}/tf2_eigenConfigVersion.cmake"
    VERSION 0.25.24 COMPATIBILITY SameMajorVersion)
  install(FILES "${CMAKE_CURRENT_BINARY_DIR}/tf2_eigenConfig.cmake"
    "${CMAKE_CURRENT_BINARY_DIR}/tf2_eigenConfigVersion.cmake"
    DESTINATION share/tf2_eigen/cmake)
endif()
