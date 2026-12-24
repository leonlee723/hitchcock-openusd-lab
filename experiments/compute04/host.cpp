#include <opendcc/app/core/topology_cache.h>
#include <opendcc/app/core/mesh_bvh.h>
#include <pxr/usd/usdGeom/mesh.h>
#include <fstream>
#include <iostream>
#include <chrono>
PXR_NAMESPACE_USING_DIRECTIVE
int main() {
    auto stage = UsdStage::CreateInMemory();
    auto m = UsdGeomMesh::Define(stage,SdfPath("/Patch"));
    m.CreatePointsAttr().Set(VtVec3fArray{{-1,-.5,0},{1,-.5,0},{1,.5,0},{-1,.5,0}});
    m.CreateFaceVertexCountsAttr().Set(VtIntArray{4});
    m.CreateFaceVertexIndicesAttr().Set(VtIntArray{0,1,2,3});
    m.CreateSubdivisionSchemeAttr().Set(UsdGeomTokens->none);
    OpenDCC::TopologyCache cache;
    auto data=cache.get_topology(m.GetPrim());
    if(!data || data->edge_map.get_edge_count()!=4 || data->face_starts[0]!=0) return 1;
    auto [ids,found]=data->edge_map.get_edge_id_by_edge_vertices(GfVec2i(1,0));
    if(!found || ids.size()!=1 || cache.get_topology(m.GetPrim())!=data) return 2;
    std::cout<<"TopologyCache edges=4 reverse lookup="<<ids[0]<<" cache hit"<<std::endl;
    OpenDCC::MeshBvh bvh(m.GetPrim());
    if(!bvh.is_valid()) return 3;
    GfVec3f p,n;
    auto start=std::chrono::steady_clock::now();
    for(int i=0;i<100;i++){
        if(bvh.cast_ray({3,0,2},{0,0,-1},p,n) || !bvh.cast_ray({.25f,0,2},{0,0,-1},p,n)
           || (p-GfVec3f(.25f,0,0)).GetLength()>1e-6 || n[2]<.99999) return 4;
    }
    std::cout<<"MeshBvh 100 hit/miss pairs, hit "<<p<<" normal "<<n<<" elapsed_us "
             <<std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-start).count()<<"\n";
    std::cout<<std::ifstream("/proc/self/maps").rdbuf();
}
