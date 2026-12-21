cmake_minimum_required(VERSION 3.16)
project(tf2 CXX)

# nano-ros port (see UPSTREAM.toml): the header-only `tf2::tf2` target,
# installed where upstream installs it (include/tf2). Its headers include
# `geometry_msgs`, which a nano-ros build supplies from its own message packages;
# the target does not link one, so the consumer's message package is the one
# that compiles. With ament_cmake on the path the package exports the target
# the ament way; without it, a plain CMake package config does the same, so
# `find_package(tf2)` works in a colcon, rosup or plain CMake build alike.

find_package(ament_cmake QUIET)

add_library(tf2 INTERFACE)
add_library(tf2::tf2 ALIAS tf2)
target_include_directories(tf2 INTERFACE
  "$<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>"
  "$<INSTALL_INTERFACE:include/tf2>")
target_compile_features(tf2 INTERFACE cxx_std_17)
install(TARGETS tf2 EXPORT export_tf2)

# The ported headers, exactly the manifest's (scripts/nros/check-port.py).
set(_nros_headers
# nros:headers-begin
include/tf2/LinearMath/Matrix3x3.h
include/tf2/LinearMath/Matrix3x3.hpp
include/tf2/LinearMath/MinMax.h
include/tf2/LinearMath/MinMax.hpp
include/tf2/LinearMath/QuadWord.h
include/tf2/LinearMath/QuadWord.hpp
include/tf2/LinearMath/Quaternion.h
include/tf2/LinearMath/Quaternion.hpp
include/tf2/LinearMath/Scalar.h
include/tf2/LinearMath/Scalar.hpp
include/tf2/LinearMath/Transform.h
include/tf2/LinearMath/Transform.hpp
include/tf2/LinearMath/Vector3.h
include/tf2/LinearMath/Vector3.hpp
include/tf2/convert.h
include/tf2/convert.hpp
include/tf2/impl/convert.h
include/tf2/impl/convert.hpp
include/tf2/impl/utils.h
include/tf2/impl/utils.hpp
include/tf2/utils.h
include/tf2/utils.hpp
include/tf2/visibility_control.h
# nros:headers-end
)
foreach(_h IN LISTS _nros_headers)
  get_filename_component(_d "${_h}" DIRECTORY)
  string(REGEX REPLACE "^include/?" "" _d "${_d}")
  install(FILES "${_h}" DESTINATION "include/tf2/${_d}")
endforeach()

if(ament_cmake_FOUND)
  ament_export_include_directories("include/tf2")
  ament_export_targets(export_tf2)
  ament_package()
else()
  include(CMakePackageConfigHelpers)
  install(EXPORT export_tf2 NAMESPACE tf2:: FILE tf2Targets.cmake
    DESTINATION share/tf2/cmake)
  file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/tf2Config.cmake"
    "include(CMakeFindDependencyMacro)\ninclude(\"\${CMAKE_CURRENT_LIST_DIR}/tf2Targets.cmake\")\n")
  write_basic_package_version_file("${CMAKE_CURRENT_BINARY_DIR}/tf2ConfigVersion.cmake"
    VERSION 0.25.24 COMPATIBILITY SameMajorVersion)
  install(FILES "${CMAKE_CURRENT_BINARY_DIR}/tf2Config.cmake"
    "${CMAKE_CURRENT_BINARY_DIR}/tf2ConfigVersion.cmake"
    DESTINATION share/tf2/cmake)
endif()
