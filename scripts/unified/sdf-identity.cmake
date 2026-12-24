# v26.11.1 retains zero-ref entries below the collection threshold at teardown.
# As in UnregisterOrDelete, a zero refcount permits deletion under _idsMutex.
# Live handles must still be detached and released by their last owner.
function(hitchcock_sdf_identity)
    set(src "${CMAKE_SOURCE_DIR}/pxr/usd/sdf/identity.cpp")
    set(copy "${CMAKE_BINARY_DIR}/identity.cpp")
    file(READ "${src}" text)
    set(needle "            id.second->_Forget();")
    string(FIND "${text}" "${needle}" pos)
    if(pos EQUAL -1)
        message(FATAL_ERROR "Re-evaluate Sdf registry teardown for the selected USD revision")
    endif()
    string(REPLACE "${needle}" [=[            if (id.second->_refCount == 0) {
                delete id.second;
            } else {
                id.second->_Forget();
            }]=] text "${text}")
    file(CONFIGURE OUTPUT "${copy}" CONTENT "@text@" @ONLY)
    set(vfs "${CMAKE_BINARY_DIR}/sdf-identity.json")
    file(WRITE "${vfs}" "{\"version\":0,\"roots\":[{\"type\":\"file\",\"name\":\"${src}\",\"external-contents\":\"${copy}\"}]}")
    set_property(SOURCE "${src}" TARGET_DIRECTORY sdf APPEND PROPERTY COMPILE_OPTIONS -ivfsoverlay "${vfs}")
    set_property(SOURCE "${src}" TARGET_DIRECTORY sdf APPEND PROPERTY OBJECT_DEPENDS "${copy}")
endfunction()
cmake_language(DEFER CALL hitchcock_sdf_identity)
