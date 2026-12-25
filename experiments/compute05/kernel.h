#pragma once
#include <pxr/pxr.h>
#include <pxr/base/gf/matrix4d.h>
#include <pxr/base/gf/vec3f.h>
#include <pxr/base/vt/array.h>
#include <stdexcept>
#include <cmath>
#include <vector>

namespace lab {
PXR_NAMESPACE_USING_DIRECTIVE
using Points = std::vector<GfVec3f>;
using Faces = VtArray<int>;
struct Result {
    Points vertices;
    Faces indices;
    bool operator==(const Result &b) const {
        return vertices == b.vertices && indices == b.indices;
    }
};
inline void require(bool ok, const char *why) {
    if (!ok) throw std::runtime_error(why);
}
inline bool sizeOk(double n) { return std::isfinite(n) && n >= 1e-3 && n <= 100.; }
Points corners(double width, double height);
Points bounds(const Points &p);
Points translate(Points box, const GfMatrix4d &xf);
Result subdivide(const Points &p, const Faces &q, int levels);
double marker(double v);
}
