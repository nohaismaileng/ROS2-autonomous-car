# generated from ament/cmake/core/templates/nameConfig.cmake.in

# prevent multiple inclusion
if(_def_controller_CONFIG_INCLUDED)
  # ensure to keep the found flag the same
  if(NOT DEFINED def_controller_FOUND)
    # explicitly set it to FALSE, otherwise CMake will set it to TRUE
    set(def_controller_FOUND FALSE)
  elseif(NOT def_controller_FOUND)
    # use separate condition to avoid uninitialized variable warning
    set(def_controller_FOUND FALSE)
  endif()
  return()
endif()
set(_def_controller_CONFIG_INCLUDED TRUE)

# output package information
if(NOT def_controller_FIND_QUIETLY)
  message(STATUS "Found def_controller: 0.0.0 (${def_controller_DIR})")
endif()

# warn when using a deprecated package
if(NOT "" STREQUAL "")
  set(_msg "Package 'def_controller' is deprecated")
  # append custom deprecation text if available
  if(NOT "" STREQUAL "TRUE")
    set(_msg "${_msg} ()")
  endif()
  # optionally quiet the deprecation message
  if(NOT def_controller_DEPRECATED_QUIET)
    message(DEPRECATION "${_msg}")
  endif()
endif()

# flag package as ament-based to distinguish it after being find_package()-ed
set(def_controller_FOUND_AMENT_PACKAGE TRUE)

# include all config extra files
set(_extras "")
foreach(_extra ${_extras})
  include("${def_controller_DIR}/${_extra}")
endforeach()
