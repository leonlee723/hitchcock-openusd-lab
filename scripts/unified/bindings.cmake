# The official 6.8 wheels provide headers, libraries and XML but no CMake exports.
if(NOT QT_VERSION_MAJOR EQUAL 6 OR NOT QT_VERSION VERSION_EQUAL "6.8.3"
   OR NOT DCC_QT_INSTALL_PREFIX STREQUAL HITCHCOCK_QT_ROOT)
    message(FATAL_ERROR "Unexpected Qt SDK ${DCC_QT_INSTALL_PREFIX} ${QT_VERSION}")
endif()
set(pyside "${HITCHCOCK_MODULES}/PySide6")
set(shiboken "${HITCHCOCK_MODULES}/shiboken6")
set(generator "${HITCHCOCK_MODULES}/shiboken6_generator")
set(PYSIDE_TYPESYSTEMS "${pyside}/typesystems")
add_library(PySide6::pyside6 SHARED IMPORTED GLOBAL)
set_target_properties(PySide6::pyside6 PROPERTIES IMPORTED_LOCATION "${pyside}/libpyside6.abi3.so.6.8"
    INTERFACE_INCLUDE_DIRECTORIES "${pyside}/include")
add_library(Shiboken6::libshiboken SHARED IMPORTED GLOBAL)
set_target_properties(Shiboken6::libshiboken PROPERTIES IMPORTED_LOCATION "${shiboken}/libshiboken6.abi3.so.6.8"
    INTERFACE_INCLUDE_DIRECTORIES "${generator}/include")
add_executable(Shiboken6::shiboken6 IMPORTED GLOBAL)
set_target_properties(Shiboken6::shiboken6 PROPERTIES IMPORTED_LOCATION "${generator}/shiboken6")
