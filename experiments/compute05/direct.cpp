// Factory discovery follows usdImagingGL/engine.cpp::_CreateExecSceneIndices.
#include "fixture.h"
#include <pxr/usdImaging/usdImaging/stageSceneIndexInterface.h>
#include <pxr/imaging/hd/xformSchema.h>
#include <pxr/imaging/hd/primvarsSchema.h>
using namespace lab;
int main(int argc,char **argv) try {
    require(argc==3,"direct fixture plugin");
    require(configure(argv[2])->Load(),"computation plugin");
    Fixture f(argv[1]);
    auto type=PlugRegistry::FindDerivedTypeByName<UsdImagingStageSceneIndexInterface>(
        "UsdExecImaging_StageSceneIndex");
    require(!type.IsUnknown(),"stage scene index");
    auto factory=type.GetFactory<UsdImagingStageSceneIndexInterfaceFactoryBase>();
    require(factory,"factory");
    auto index=factory->New();
    index->SetStage(f.s);
    index->SetTime(UsdTimeCode::Default());
    for(int i:{0,2,3}) {
        f.change(i);
        index->ApplyPendingUpdates();
        auto data=index->GetPrim(f.a.GetPath()).dataSource;
        require(bool(data),"computed prim");
        auto xform=HdXformSchema::GetFromParent(data);
        require(xform && xform.GetMatrix() && xform.GetResetXformStack(),"computed transform");
        auto matrix=xform.GetMatrix()->GetTypedValue(0);
        require(matrix==shift(i==3?.75:.25) && xform.GetResetXformStack()->GetTypedValue(0),"matrix");
        auto pv=HdPrimvarsSchema::GetFromParent(data);
        bool points=pv && pv.GetPrimvar(TfToken("points"));
        bool authored=UsdGeomMesh(f.a).GetPointsAttr().HasAuthoredValueOpinion();
        std::cout<<"S"<<i<<" x="<<matrix[3][0]<<" computedPoints="<<points
                 <<" authoredPoints="<<authored<<" keys=";
        for(const auto &key:data->GetNames()) std::cout<<key<<" ";
        std::cout<<std::endl;
        require(!authored && !points,"review adapter change");
    }
    maps();
} catch(const std::exception &e) { std::cerr<<e.what()<<std::endl;return 2; }
