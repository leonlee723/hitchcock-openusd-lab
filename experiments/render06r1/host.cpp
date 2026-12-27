// Headless Hydra, explicit plugin and device. Write native buffers before teardown.
#include <pxr/usdImaging/usdImagingGL/engine.h>
#include <pxr/imaging/hd/renderBuffer.h>
#include <pxr/usd/usd/stage.h>
#include <pxr/usd/usdGeom/camera.h>
#include <pxr/base/tf/stringUtils.h>
#include <iostream>
#include <fstream>
#include <thread>
#include <chrono>
#include <set>
PXR_NAMESPACE_USING_DIRECTIVE
int main(int argc,char** argv){
    if(argc!=8) return 2;
    std::cout << std::unitbuf;
    auto opened=std::chrono::steady_clock::now();
    auto stage=UsdStage::Open(argv[1]);
    if(!stage || !stage->GetCompositionErrors().empty()) return 3;
    std::cout<<"stage_seconds "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-opened).count()<<"\n";
    const SdfPath camera(argv[2]);
    if(!UsdGeomCamera::Get(stage,camera)) return 4;
    TfToken plugin("HdCyclesPlugin");
    auto ids=UsdImagingGLEngine::GetRendererPlugins();
    for(auto id:ids) std::cout<<"plugin "<<id<<"\n";
    if(std::find(ids.begin(),ids.end(),plugin)==ids.end()) return 5;
    UsdImagingGLEngine engine(HdDriver(),plugin,false);
    std::cout<<"renderer "<<engine.GetCurrentRendererId()<<"\n";
    if(engine.GetCurrentRendererId()!=plugin) return 6;
    auto device=engine.GetRendererSetting(TfToken("cycles:device"));
    std::cout<<"device "<<device<<"\n";
    if(!device.IsHolding<TfToken>() || device.Get<TfToken>()!=TfToken(argv[6])) return 7;
    TfToken samples("cycles:samples");
    engine.SetRendererSetting(samples,VtValue(std::stoi(argv[7])));
    std::cout<<"samples "<<engine.GetRendererSetting(samples)<<"\n";
    if(engine.GetRendererSetting(samples)!=VtValue(std::stoi(argv[7]))) return 8;
    for(auto setting:{"seed","use_adaptive_sampling","use_denoise","max_bounce"}){
        TfToken key(std::string("cycles:integrator:")+setting);
        auto original=engine.GetRendererSetting(key);
        auto wanted=original;
        if(std::string(setting)=="seed") wanted=VtValue(0);
        if(original.IsHolding<bool>()) wanted=VtValue(false);
        if(!wanted.IsEmpty()) engine.SetRendererSetting(key,wanted);
        auto effective=engine.GetRendererSetting(key);
        std::cout<<key<<" default "<<original<<" effective "<<effective<<"\n";
        if(!original.IsEmpty() && effective!=wanted) return 13;
    }
    engine.SetEnablePresentation(false);
    engine.SetCameraPath(camera);
    int w=std::stoi(argv[4]), h=std::stoi(argv[5]);
    engine.SetRenderViewport(GfVec4d(0,0,w,h));
    TfTokenVector aovs;
    for(auto t:engine.GetRendererAovs()) std::cout<<"available "<<t<<"\n";
    for(auto name:{"color","depth","normal","primId","instanceId"}) aovs.emplace_back(name);
    if(!engine.SetRendererAovs(aovs)) return 9;
    UsdImagingGLRenderParams p;
    p.frame=UsdTimeCode(std::stod(argv[3]));
    p.showRender=true; p.showProxy=false; p.showGuides=false;
    p.enableSceneLights=true; p.enableSceneMaterials=true;
    auto start=std::chrono::steady_clock::now();
    do {
        engine.Render(stage->GetPseudoRoot(),p);
        if(engine.IsConverged()) break;
        std::this_thread::sleep_for(std::chrono::milliseconds(10));
    } while(true);
    std::cout<<"converged "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"\n";
    std::ofstream("maps")<<std::ifstream("/proc/self/maps").rdbuf();
    for(auto name:aovs){
        HdRenderBuffer* b=engine.GetAovRenderBuffer(name);
        if(!b || !b->IsConverged() || b->GetWidth()!=unsigned(w) || b->GetHeight()!=unsigned(h)) return 10;
        b->Resolve();
        auto fmt=b->GetFormat();
        std::cout<<name<<" format "<<int(fmt)<<"\n";
        auto expected=name==TfToken("color")?HdFormatFloat32Vec4:name==TfToken("normal")?HdFormatFloat32Vec3:
                      name==TfToken("depth")?HdFormatFloat32:HdFormatInt32;
        if(fmt!=expected) return 11;
        std::ofstream file(name.GetString()+".bin",std::ios::binary);
        auto pixels=b->Map();
        if(!pixels) return 12;
        file.write(static_cast<char*>(pixels),w*h*HdDataSizeOfFormat(fmt));
        if(name==TfToken("primId")){
            auto p=static_cast<const int*>(pixels);
            std::set<int> seen(p,p+w*h);
            for(auto id:seen) if(id>=0){
                SdfPath path;
                if(engine.DecodeIntersection(id,-1,&path)) std::cout<<"id "<<id<<" "<<path<<"\n";
            }
        }
        b->Unmap();
        file.close();
        if(!file) return 13;
    }
}
