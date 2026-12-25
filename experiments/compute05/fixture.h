#pragma once
#include "kernel.h"
#include <pxr/base/plug/plugin.h>
#include <pxr/base/plug/registry.h>
#include <pxr/usd/usd/stage.h>
#include <pxr/usd/usdGeom/mesh.h>
#include <pxr/usd/usdGeom/metrics.h>
#include <pxr/base/gf/vec3d.h>
#include <chrono>
#include <ctime>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <array>
#include <filesystem>
#include <unistd.h>
#include <sys/resource.h>

namespace lab {
namespace fs=std::filesystem;
using Clock=std::chrono::steady_clock;
inline double us(Clock::time_point t) {
    return std::chrono::duration<double,std::micro>(Clock::now()-t).count();
}
inline GfMatrix4d shift(double x) { return GfMatrix4d(1).SetTranslate(GfVec3d(x,0,0)); }
template<class T>
T read(const UsdPrim &p,const char *name,UsdTimeCode t=UsdTimeCode::Default()) {
    T v;
    auto attr=p.GetAttribute(TfToken(name));
    require(attr && attr.HasAuthoredValueOpinion() && attr.Get(&v,t),name);
    return v;
}
template<class T>
void edit(UsdPrim p,const char *name,T value,UsdTimeCode t=UsdTimeCode::Default()) {
    require(p.GetAttribute(TfToken(name)).Set(value,t),name);
}

struct Input {
    double w,h;
    GfMatrix4d xf;
    Faces faces;
    int level;
};
inline Input sample(UsdPrim p,UsdTimeCode t) {
    return {read<double>(p,"lab:width",t),read<double>(p,"lab:height",t),
            read<GfMatrix4d>(p,"xformOp:transform",t),read<Faces>(p,"faceVertexIndices",t),
            read<int>(p,"lab:levels",t)};
}
struct Fixture {
    UsdStageRefPtr s;
    UsdPrim a,b,m;
    explicit Fixture(const char *file) {
        s=UsdStage::Open(file);
        require(s && s->GetCompositionErrors().empty() && s->GetFramesPerSecond()==24 &&
                s->GetTimeCodesPerSecond()==24 && UsdGeomGetStageMetersPerUnit(s)==1 &&
                UsdGeomGetStageUpAxis(s)==TfToken("Y"),"stage");
        a=s->GetPrimAtPath(SdfPath("/World/A"));
        b=s->GetPrimAtPath(SdfPath("/World/B"));
        m=s->GetPrimAtPath(SdfPath("/World/Marker"));
        for (const auto &p:{a,b}) {
            require(p && p.HasAPI(TfToken("LabPatchAPI")) && p.IsA<UsdGeomMesh>() &&
                    !UsdGeomMesh(p).GetPointsAttr().HasAuthoredValueOpinion(),"patch schema");
            require(read<Faces>(p,"faceVertexCounts")==Faces{4},"single face");
            require(read<VtArray<TfToken>>(p,"xformOpOrder")==VtArray<TfToken>{TfToken("xformOp:transform")},"order");
            auto in=sample(p,UsdTimeCode::Default());
            require(in.level>=1 && in.level<=6 && in.faces==Faces({0,1,2,3}) &&
                    sizeOk(in.w) && sizeOk(in.h),"input budget or value");
            translate(Points(2),in.xf);
        }
        require(m && m.HasAPI(TfToken("LabMarkerAPI")),"marker schema");
        marker(read<double>(m,"lab:weight"));
        s->GetRootLayer()->SetPermissionToSave(false);
        s->SetEditTarget(s->GetSessionLayer());
    }
    void change(int i) {
        if (i==2) edit(a,"lab:width",3.);
        if (i==3) edit(a,"xformOp:transform",shift(.75));
        if (i==4) edit(m,"lab:weight",.75);
        if (i==5) edit(m,"lab:unused",42.);
        if (i==6) edit(a,"lab:height",2.);
        if (i==7) {
            edit(a,"lab:width",2.); edit(a,"lab:height",1.);
            edit(a,"xformOp:transform",shift(.25)); edit(m,"lab:weight",.25);
        }
    }
};

struct Values {
    Points points,local,world;
    Result far;
};
struct Frame {
    Values a,b;
    double mark;
};
inline Values ordinary(const Input &in) {
    auto p=corners(in.w,in.h);
    auto box=bounds(p);
    return {p,box,translate(box,in.xf),subdivide(p,in.faces,in.level)};
}

inline void writeMesh(const std::string &name,const Result &r) {
    static_assert(sizeof(float)==4 && sizeof(int)==4);
    require(!fs::exists(name),"existing output");
    std::ofstream f(name,std::ios::binary);
    auto write=[&](auto x){f.write(reinterpret_cast<const char*>(&x),sizeof(x));};
    write(int(r.vertices.size())); write(int(r.indices.size()));
    for (const auto &p:r.vertices) for (int i=0;i<3;i++) write(p[i]);
    for (int i:r.indices) write(i);
    f.close();
    require(bool(f),"output");
}

template<class A> void array(const A &a) {
    std::cout<<"[";
    bool comma=false;
    for (const auto &v:a) {
        if (comma) std::cout<<",";
        std::cout<<v;
        comma=true;
    }
    std::cout<<"]";
}
inline void vectors(const Points &p) {
    std::cout<<"[";
    for (size_t i=0;i<p.size();++i) {
        if (i) std::cout<<",";
        array(std::array<float,3>{p[i][0],p[i][1],p[i][2]});
    }
    std::cout<<"]";
}
inline void describe(const Values &v) {
    std::cout<<"{\"points\":"; vectors(v.points);
    std::cout<<",\"local\":"; vectors(v.local);
    std::cout<<",\"world\":"; vectors(v.world);
    std::cout<<",\"n\":"<<v.far.vertices.size()<<",\"faces\":"<<v.far.indices.size()/4<<"}";
}
inline void output(const Frame &frame,const std::string &step,bool save) {
    require(!frame.a.far.vertices.empty() && !frame.b.far.vertices.empty(),"empty output");
    auto t=Clock::now();
    if (save) {
        writeMesh(step+"-A.bin",frame.a.far);
        writeMesh(step+"-B.bin",frame.b.far);
    }
    std::cout<<",\"io_us\":"<<us(t)<<",\"A\":";describe(frame.a);
    std::cout<<",\"B\":";describe(frame.b);
    std::cout<<",\"marker\":"<<frame.mark;
}
inline void measure(double wall,double cpu) {
    rusage r{};getrusage(RUSAGE_SELF,&r);
    std::cout<<",\"wall_us\":"<<wall<<",\"cpu_us\":"<<cpu
             <<",\"peak_KiB\":"<<r.ru_maxrss<<"}"<<std::endl;
}
inline double cpu(){return 1e6*std::clock()/CLOCKS_PER_SEC;}
inline void maps(){
    std::ofstream("loaded.maps")<<std::ifstream("/proc/self/maps").rdbuf();
}
inline PlugPluginPtr configure(const char *folder) {
    const auto plugins=PlugRegistry::GetInstance().RegisterPlugins(folder);
    require(plugins.size()==2,"plugin discovery");
    for (const auto &p:plugins)
        if (p->GetName()=="Hitchcock05Computations") return p;
    throw std::runtime_error("missing plugin");
}
inline void mutate(Fixture &f,int i) {
    if(i<30) return;
    if(i<60) edit(f.a,"lab:width",i%2?2.:3.);
    else if(i<90) edit(f.a,"xformOp:transform",shift(i%2?.25:.75));
    else edit(f.m,"lab:weight",i%2?.25:.75);
}
inline std::string category(int i) {
    return i<0?"cold":i<30?"repeat":i<60?"width":i<90?"transform":"marker";
}
}
