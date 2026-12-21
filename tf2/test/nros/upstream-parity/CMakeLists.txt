# A port's runtime test, built unchanged against the ROS 2 install's OWN
# package, the way an ament package reaches it (`find_package` +
# `ament_target_dependencies`). The test file is the one the `port` job
# builds against this repository, so the two runs check one set of call sites
# and expected values against both implementations. Run by the `parity` job of
# .github/workflows/nros.yml, which also fails if a compile line reaches this
# repository's headers.
cmake_minimum_required(VERSION 3.16)
project(nros_upstream_parity CXX)

set(PORT "" CACHE STRING "the ported package: tf2 or tf2_eigen")
set(_repo "${CMAKE_CURRENT_LIST_DIR}/../../../..")

if(PORT STREQUAL "tf2")
    set(_deps tf2 tf2_geometry_msgs geometry_msgs)
elseif(PORT STREQUAL "tf2_eigen")
    set(_deps tf2_eigen geometry_msgs Eigen3)
else()
    message(FATAL_ERROR "PORT must be tf2 or tf2_eigen, not '${PORT}'")
endif()

find_package(ament_cmake REQUIRED)
foreach(_d IN LISTS _deps)
    find_package(${_d} REQUIRED)
endforeach()

add_executable(${PORT}_upstream_runtime "${_repo}/${PORT}/test/nros/${PORT}_port_runtime.cpp")
target_compile_features(${PORT}_upstream_runtime PRIVATE cxx_std_17)
# Only for `tf2_upstream_call_sites.hpp`, which sits beside the tf2 test. The
# message stand-ins are in `tf2-msgs/`, a subdirectory, so they stay off the
# path and the install's own geometry_msgs is what compiles.
target_include_directories(${PORT}_upstream_runtime PRIVATE "${_repo}/tf2/test/nros")
ament_target_dependencies(${PORT}_upstream_runtime ${_deps})
