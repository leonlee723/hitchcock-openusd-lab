// The uv distribution's python executable has Python statically linked.
// Start workers through the same shared runtime used by OpenUSD and Studio.
#include <Python.h>
int main(int argc, char **argv) {
    return Py_BytesMain(argc, argv);
}
