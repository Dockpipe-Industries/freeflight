# Build the PipeLang compiler for the host. Generated headers stay in the build tree.
FetchContent_Declare(pipelang
    URL https://codeload.github.com/Dockpipe-Industries/pipelang/tar.gz/12c54d3360f3ecd0c78348e452c62ede55facd5a
    URL_HASH SHA256=a3b743df9ac76af4196557fdc7b522aeeeb8c9b094476562d224c5edb90b49fe
    SOURCE_SUBDIR src/native/model-compiler)
FetchContent_MakeAvailable(pipelang)

add_executable(compile-discovery cmake/CompileDiscovery.cpp)
target_include_directories(compile-discovery PRIVATE "${pipelang_SOURCE_DIR}/src/native/model-compiler")
target_link_libraries(compile-discovery PRIVATE pipelang_model_compiler)

function(compile_policy target model)
    set(directory "${CMAKE_CURRENT_BINARY_DIR}/generated/${target}")
    file(MAKE_DIRECTORY "${directory}")
    set(header "${directory}/Discovery.hpp")
    add_custom_command(OUTPUT "${header}"
        COMMAND "${CMAKE_COMMAND}" -E copy_if_different ${ARGN} "${directory}"
        COMMAND compile-discovery "${model}"
        WORKING_DIRECTORY "${directory}"
        DEPENDS compile-discovery ${ARGN}
        VERBATIM)
    target_sources(${target} PRIVATE "${header}")
    target_include_directories(${target} SYSTEM PRIVATE
        "${CMAKE_CURRENT_BINARY_DIR}/generated/${target}"
        "${pipelang_SOURCE_DIR}/sdk/pipeview/model/native/include")
endfunction()

# Only the compiler library is needed at build time. Keep the SDK CLI out of ALL.
set_target_properties(pipelang-modelc PROPERTIES EXCLUDE_FROM_ALL TRUE)

# Embed only source fragments from the hash-pinned SDK. The editor never opens an SDK path.
file(GLOB_RECURSE library_sources RELATIVE "${pipelang_SOURCE_DIR}/sdk/libraries"
    "${pipelang_SOURCE_DIR}/sdk/libraries/*.pipe")
set(fragments "")
foreach(path IN LISTS library_sources)
    file(READ "${pipelang_SOURCE_DIR}/sdk/libraries/${path}" source)
    string(APPEND fragments "{ {}, R\"PL(${source})PL\", \"sdk/${path}\" },\n")
endforeach()
file(CONFIGURE OUTPUT "${CMAKE_CURRENT_BINARY_DIR}/SdkFragments.inc" CONTENT "@fragments@" @ONLY)
add_executable(freeflight-modelc src/discovery/EditorCompiler.cpp)
target_include_directories(freeflight-modelc PRIVATE
    "${CMAKE_CURRENT_BINARY_DIR}" "${pipelang_SOURCE_DIR}/src/native/model-compiler")
target_link_libraries(freeflight-modelc PRIVATE pipelang_model_compiler)
install(TARGETS freeflight-modelc RUNTIME DESTINATION bin)
