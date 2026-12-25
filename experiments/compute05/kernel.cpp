#include "kernel.h"
#include "far04.inc"

namespace lab {
Points corners(double w, double h) {
    require(sizeOk(w) && sizeOk(h), "dimensions");
    float x = w/2, y = h/2;
    return {{-x,-y,0},{x,-y,0},{x,y,0},{-x,y,0}};
}

Points bounds(const Points &p) {
    require(!p.empty(),"empty points");
    Points box{p.front(),p.front()};
    for (const auto &v:p) {
        for (int j=0;j<3;++j) {
            require(std::isfinite(v[j]),"nonfinite");
            box[0][j]=std::min(box[0][j],v[j]);
            box[1][j]=std::max(box[1][j],v[j]);
        }
    }
    return box;
}

Points translate(Points box, const GfMatrix4d &xf) {
    require(box.size()==2 && std::isfinite(xf[3][0]) && std::abs(xf[3][0])<=100 &&
            xf==GfMatrix4d(1).SetTranslate(GfVec3d(xf[3][0],0,0)), "translation only");
    for (auto &v:box) v[0]+=float(xf[3][0]);
    return box;
}

double marker(double v) {
    require(std::isfinite(v) && std::abs(v)<=100, "weight");
    return v*2;
}

Result subdivide(const Points &p, const Faces &q, int levels) {
    require(levels>=1 && levels<=6,"level budget");
    require(p.size()==4 && q==Faces({0,1,2,3}),"quad topology");
    auto box=bounds(p);
    require(p==corners(2.*box[1][0],2.*box[1][1]),"expected centered rectangle");
    Mesh m;
    for (const auto &v:p) m.p.push_back({v[0],v[1],v[2]});
    m.q.assign(q.begin(),q.end());
    const auto refined=refine(m,levels);
    const size_t side=1u<<levels;
    require(refined.p.size()==(side+1)*(side+1) && refined.q.size()==4*side*side,"Far result");
    Result r;
    r.vertices.reserve(refined.p.size());
    for (auto v:refined.p) r.vertices.push_back(GfVec3f(v.x,v.y,v.z));
    r.indices.assign(refined.q.begin(),refined.q.end());
    return r;
}
}

// Local benchmark only. Copy into caller-owned arrays. No C++ object crosses ctypes.
extern "C" int far05(double w,double h,int level,float *xyz,int *indices,int n,int m) noexcept {
    try {
        auto r=lab::subdivide(lab::corners(w,h),lab::Faces{0,1,2,3},level);
        if(!xyz || !indices || n!=3*r.vertices.size() || m!=r.indices.size()) return 1;
        for(const auto &p:r.vertices) for(int k=0;k<3;k++) *xyz++=p[k];
        for(int i:r.indices) *indices++=i;
        return 0;
    } catch(...) { return 2; }
}
