add_custom_command(OUTPUT ${CMAKE_CURRENT_BINARY_DIR}/vulkan.lib
 COMMAND lib.exe /nologo /machine:x64 /def:${CMAKE_SOURCE_DIR}/vulkan.def /out:${CMAKE_CURRENT_BINARY_DIR}/vulkan.lib
 DEPENDS vulkan.def VERBATIM)
add_library(quickmap SHARED compute.cpp ${CMAKE_CURRENT_BINARY_DIR}/vulkan.lib)
target_link_libraries(quickmap PRIVATE ${CMAKE_CURRENT_BINARY_DIR}/vulkan.lib)
