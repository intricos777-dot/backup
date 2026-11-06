cmake_minimum_required(VERSION 3.16)
project(DivineDirector VERSION 1.0.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Output DLL name
set(TARGET_NAME "DivineDirector")

# Build configuration
if(CMAKE_BUILD_TYPE STREQUAL "Release")
    set(CMAKE_CXX_FLAGS_RELEASE "${CMAKE_CXX_FLAGS_RELEASE} /O2 /Ob2 /DNDEBUG")
    set(CMAKE_SHARED_LINKER_FLAGS_RELEASE "${CMAKE_SHARED_LINKER_FLAGS_RELEASE} /OPT:REF /OPT:ICF")
else()
    set(CMAKE_CXX_FLAGS_DEBUG "${CMAKE_CXX_FLAGS_DEBUG} /Od /Zi /D_DEBUG")
endif()

# Windows DLL settings
if(WIN32)
    add_compile_options(/W4 /WX- /MP /EHsc /MD /D_CRT_SECURE_NO_WARNINGS /DWIN32_LEAN_AND_MEAN)
    set(CMAKE_WINDOWS_EXPORT_ALL_SYMBOLS ON)
    set(CMAKE_SHARED_LINKER_FLAGS "${CMAKE_SHARED_LINKER_FLAGS} /DLL /MACHINE:X86")
    # Force 32-bit for Oblivion
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} /arch:SSE2")
endif()

# Include directories
include_directories(${CMAKE_CURRENT_SOURCE_DIR}/src)
include_directories(${CMAKE_CURRENT_SOURCE_DIR}/include)

# OBSE SDK path - adjust if you have OBSE source elsewhere
set(OBSE_SDK_PATH "${CMAKE_CURRENT_SOURCE_DIR}/obse_sdk" CACHE PATH "Path to OBSE SDK headers")
if(EXISTS "${OBSE_SDK_PATH}")
    include_directories(${OBSE_SDK_PATH}/include)
    message(STATUS "Found OBSE SDK at: ${OBSE_SDK_PATH}")
else()
    message(WARNING "OBSE SDK not found at ${OBSE_SDK_PATH}. Using local headers.")
endif()

# Source files
file(GLOB_RECURSE SOURCES "src/*.cpp")

add_library(${TARGET_NAME} SHARED ${SOURCES})

# Module definition file for exports
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/DivineDirector.def")
    target_link_libraries(${TARGET_NAME} PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/DivineDirector.def")
endif()

# Link libraries
if(WIN32)
    target_link_libraries(${TARGET_NAME} PRIVATE 
        kernel32.lib 
        user32.lib 
        version.lib
        psapi.lib
    )
endif()

# Output to build directory
set_target_properties(${TARGET_NAME} PROPERTIES
    PREFIX ""
    SUFFIX ".dll"
    OUTPUT_NAME "${TARGET_NAME}"
    ARCHIVE_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}"
    RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}"
    POSITION_INDEPENDENT_CODE ON
)

# Post-build copy to Oblivion Data/OBSE/Plugins (adjust path as needed)
# add_custom_command(TARGET ${TARGET_NAME} POST_BUILD
#     COMMAND ${CMAKE_COMMAND} -E copy_if_different
#     $<TARGET_FILE:${TARGET_NAME}>
#     "C:/Games/Oblivion/Data/OBSE/Plugins/${TARGET_NAME}.dll"
# )

# Install target (optional)
install(TARGETS ${TARGET_NAME} DESTINATION ".")