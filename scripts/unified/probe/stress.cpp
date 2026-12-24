#include <pxr/pxr.h>
#include <pxr/usd/usd/stage.h>
#include <pxr/usd/sdf/primSpec.h>
#include <pxr/usd/usd/references.h>
#include <pxr/usd/usdGeom/mesh.h>
#include <pxr/imaging/hd/meshUtil.h>
#include <pxr/imaging/hd/meshTopology.h>
#include <embree3/rtcore.h>
#include <oneapi/tbb/global_control.h>
#include <oneapi/tbb/parallel_for.h>
#include <oneapi/tbb/version.h>
#include <chrono>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <mutex>
#include <set>
#include <stdexcept>
#include <thread>
#include <sys/resource.h>

PXR_NAMESPACE_USING_DIRECTIVE
namespace fs = std::filesystem;
using Clock = std::chrono::steady_clock;
#define CHECK(x) do { if (!(x)) throw std::runtime_error(#x); } while(false)

static void exercise(RTCDevice device, const fs::path& directory, int round) {
    const SdfPath meshPath("/Mesh");
    const std::string base = (directory / "base.usdc").string();
    const std::string file = (directory / "edit.usda").string();
    VtVec3fArray points;
    VtIntArray indices, counts;
    for (int y=0; y<=48; ++y)
        for (int x=0; x<=48; ++x)
            points.push_back(GfVec3f(x,y,0));
    for (int y=0; y<48; ++y)
        for (int x=0; x<48; ++x) {
            int a = y*49+x;
            counts.push_back(4);
            for (int i: {a, a+1, a+50, a+49}) indices.push_back(i);
        }
    {
        auto stage = UsdStage::CreateInMemory();
        auto mesh = UsdGeomMesh::Define(stage, meshPath);
        CHECK(mesh.CreatePointsAttr().Set(points));
        CHECK(mesh.CreateFaceVertexCountsAttr().Set(counts));
        CHECK(mesh.CreateFaceVertexIndicesAttr().Set(indices));
        CHECK(stage->GetRootLayer()->Export(base));
    }
    {
        auto root = SdfLayer::CreateAnonymous(".usda");
        auto stage = UsdStage::Open(root);
        auto prim = stage->OverridePrim(meshPath);
        CHECK(prim.GetReferences().AddReference(base, meshPath));
        CHECK(UsdGeomMesh(prim).AddTranslateOp().Set(GfVec3d(round,0,0)));
        CHECK(root->Export(file));
    }
    auto stage = UsdStage::Open(file);
    auto mesh = UsdGeomMesh::Get(stage, meshPath);
    VtVec3fArray loaded;
    CHECK(mesh && mesh.GetPointsAttr().Get(&loaded) && loaded == points);
    CHECK(mesh.ComputeLocalToWorldTransform(UsdTimeCode::Default()).ExtractTranslation()==GfVec3d(round,0,0));
    CHECK(mesh.GetFaceVertexCountsAttr().Get(&counts) && mesh.GetFaceVertexIndicesAttr().Get(&indices));
    HdMeshTopology topology(TfToken("none"),TfToken("rightHanded"),counts,indices);
    VtVec3iArray triangles;
    VtIntArray params;
    HdMeshUtil(&topology,meshPath).ComputeTriangleIndices(&triangles,&params);
    CHECK(triangles.size()==4608);
    loaded.push_back(GfVec3f(0)); // Embree permits a 16-byte read at the last float3.
    RTCScene scene = rtcNewScene(device);
    RTCGeometry geometry = rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
    rtcSetSharedGeometryBuffer(geometry,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,
                               loaded.cdata(),0,sizeof(GfVec3f),loaded.size()-1);
    rtcSetSharedGeometryBuffer(geometry,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,
                               triangles.cdata(),0,sizeof(GfVec3i),triangles.size());
    rtcCommitGeometry(geometry);
    auto id = rtcAttachGeometry(scene,geometry);
    rtcReleaseGeometry(geometry);
    rtcCommitScene(scene);
    RTCIntersectContext context;
    rtcInitIntersectContext(&context);
    for (int k=0;k<48;k++) {
        RTCRayHit ray{};
        ray.ray.org_x=k+.25f; ray.ray.org_y=k+.5f; ray.ray.org_z=2;
        ray.ray.dir_z=-1; ray.ray.tfar=10; ray.ray.mask=~0u;
        ray.hit.geomID=RTC_INVALID_GEOMETRY_ID;
        rtcIntersect1(scene,&context,&ray);
        CHECK(ray.hit.geomID==id && std::abs(ray.ray.tfar-2.f)<1.e-6f);
    }
    rtcReleaseScene(scene);
    CHECK(rtcGetDeviceError(device)==RTC_ERROR_NONE);
}

int main(int argc,char** argv) try {
    CHECK(argc==3);
    fs::path dir=fs::absolute(argv[1]);
    CHECK(fs::create_directory(dir));
    int seconds=std::stoi(argv[2]);
    CHECK(seconds>=0 && seconds<=1800);
    const auto prefix=fs::canonical("/proc/self/exe").parent_path().parent_path();
    tbb::global_control limit(tbb::global_control::max_allowed_parallelism,4);
    // Hold a live spec across registry teardown. It must become dormant safely.
    {
        SdfPrimSpecHandle held;
        {
            auto layer=SdfLayer::CreateAnonymous(".usda");
            held=SdfCreatePrimInLayer(layer,SdfPath("/Held"));
            CHECK(held && held->GetPath()==SdfPath("/Held"));
        }
        CHECK(!held);
    }
    RTCDevice device=rtcNewDevice("threads=4");
    CHECK(device && rtcGetDeviceProperty(device,RTC_DEVICE_PROPERTY_VERSION)==RTC_VERSION);
    CHECK(TBB_runtime_interface_version()==TBB_INTERFACE_VERSION);
    std::cout<<SDK_ID<<" TBB "<<TBB_runtime_version()<<" interface "<<TBB_runtime_interface_version()
             <<" Embree "<<RTC_VERSION_STRING<<" threads<=4"<<std::endl;
    std::mutex guard;
    std::set<std::thread::id> workers;
    for(int i=0;i<8;i++) fs::create_directory(dir/std::to_string(i));
    const auto start=Clock::now();
    double elapsed=0, next=0;
    int rounds=0;
    do {
        tbb::parallel_for(0,8,[&](int i){
            { std::lock_guard<std::mutex> lock(guard); workers.insert(std::this_thread::get_id()); }
            exercise(device,dir/std::to_string(i),rounds+i);
        });
        ++rounds;
        elapsed=std::chrono::duration<double>(Clock::now()-start).count();
        if (elapsed>=next || rounds==30 || elapsed>=seconds) {
            struct rusage r{};
            getrusage(RUSAGE_SELF,&r);
            std::string line;
            std::ifstream status("/proc/self/status");
            while(std::getline(status,line)) if(line.rfind("VmRSS:",0)==0) std::cout<<line<<" ";
            std::cout<<"elapsed="<<elapsed<<" cycles="<<rounds*8<<" threads="<<workers.size()
                     <<" peakKiB="<<r.ru_maxrss<<std::endl;
            next=elapsed+30;
        }
    } while(rounds<30 || elapsed<seconds);
    CHECK(workers.size()>1);
    rtcReleaseDevice(device);
    std::set<fs::path> paths;
    std::ifstream maps("/proc/self/maps");
    std::string line;
    bool tbbFound=false, embreeFound=false;
    while(std::getline(maps,line)) {
        auto i=line.find('/');
        if(i==std::string::npos) continue;
        fs::path f=line.substr(i);
        auto name=f.filename().string();
        if(name.rfind("libtbb.so",0)==0) {
            CHECK(f.parent_path()==prefix/"sdk/lib" && name.rfind("libtbb.so.12",0)==0);
            tbbFound=true;
        } else if(name.rfind("libembree",0)==0) {
            CHECK(f.parent_path()==prefix/"extra/lib" || f.parent_path()==prefix/"lib");
            embreeFound=true;
        } else if(name.rfind("libusd_",0)==0) CHECK(f.parent_path()==prefix/"sdk/lib");
        else continue;
        paths.insert(f);
    }
    CHECK(tbbFound && embreeFound);
    for(auto& p:paths) std::cout<<p<<'\n';
    return 0;
} catch(const std::exception& e) {std::cerr<<e.what()<<'\n';return 1;}
