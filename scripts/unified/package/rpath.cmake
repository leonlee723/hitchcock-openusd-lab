# Modify staging copies only. Launchers set the remaining search paths per process.
if(new STREQUAL "")
    file(RPATH_REMOVE FILE "${binary}")
else()
    file(RPATH_CHANGE FILE "${binary}" OLD_RPATH "${old}" NEW_RPATH "${new}")
endif()
