// Regression for Clang 14 at -O2 with CPython 3.12's inlined ref counting.
#include <pxr/external/boost/python/args.hpp>
#include <cstring>
PXR_NAMESPACE_USING_DIRECTIVE
using namespace pxr_boost::python;


int main() {
    Py_Initialize();
    int result;
    {
        auto keys = (arg("slope0") = 0.0, arg("slope1") = 0.0);
        result = std::strcmp(keys.elements[0].name, "slope0") ||
                 std::strcmp(keys.elements[1].name, "slope1");
    }
    Py_Finalize();
    return result;
}
