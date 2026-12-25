#include "fixture.h"
#include <pxr/exec/execUsd/system.h>
#include <pxr/exec/execUsd/valueKey.h>
#include <pxr/exec/execUsd/cacheView.h>
#include <pxr/exec/execUsd/request.h>
#include <pxr/exec/exec/systemDiagnostics.h>
#include <pxr/exec/ef/timeInterval.h>
#include <pxr/base/trace/trace.h>
#include <pxr/base/trace/reporter.h>
#include <pxr/base/trace/collector.h>
#include <dlfcn.h>
#include <mutex>
#include <sstream>
using namespace lab;

using Counts=std::array<unsigned long,12>;
using Counter=unsigned long (*)(int);
static Counter count;
static Counts snapshot() {
    Counts v{};
    for (int i=0;i<12;i++) v[i]=count(i);
    return v;
}

struct Notices {
    std::mutex lock;
    std::vector<std::string> entries;
    void add(const ExecRequestIndexSet &ids,const EfTimeInterval *interval) {
        std::lock_guard<std::mutex> guard(lock);
        std::ostringstream out;
        out<<"{\"keys\":[";
        bool comma=false;
        for(int i:ids) { if(comma) out<<","; out<<i; comma=true; }
        out<<"],\"kind\":\""<<(interval?"value":"time")<<"\"";
        if(interval) out<<",\"interval\":\""<<*interval<<"\"";
        out<<"}";
        entries.push_back(out.str());
    }
    void emit() {
        std::lock_guard<std::mutex> guard(lock);
        std::cout<<",\"notices\":[";
        for(size_t i=0;i<entries.size();++i) std::cout<<(i?",":"")<<entries[i];
        std::cout<<"]";
        entries.clear();
    }
};
static ExecUsdRequest request(Fixture &f,ExecUsdSystem &sys,Notices &notes) {
    std::vector<ExecUsdValueKey> keys;
    for(auto p:{f.a,f.b})
        for(auto n:{"labPoints","labBounds","labWorld","labFar"})
            keys.emplace_back(p,TfToken(n));
    keys.emplace_back(f.m,TfToken("labWeight"));
    return sys.BuildRequest(std::move(keys),
        [&](const ExecRequestIndexSet &ids,const EfTimeInterval &i){notes.add(ids,&i);},
        [&](const ExecRequestIndexSet &ids){notes.add(ids,nullptr);});
}
template<class T> static T value(const ExecUsdCacheView &view,int i) {
    VtValue v=view.Get(i);
    require(v.IsHolding<T>(),"unexpected output type");
    return v.UncheckedGet<T>();
}
static Values extract(const ExecUsdCacheView &view,int i) {
    return {value<Points>(view,i),value<Points>(view,i+1),
            value<Points>(view,i+2),value<Result>(view,i+3)};
}

int main(int argc,char **argv) try {
    require(argc==4,"graph mode fixture plugin");
    static_assert(_GLIBCXX_USE_CXX11_ABI==1);
    std::cout<<std::setprecision(15);
    std::string mode=argv[1];
    bool trace=mode=="trace" || mode=="stable",bench=mode=="bench",timed=mode=="time";
    auto start=Clock::now();
    auto plugin=configure(argv[3]);
    require(plugin->Load(),"plugin load");
    void *handle=dlopen(plugin->GetPath().c_str(),RTLD_NOLOAD|RTLD_LAZY);
    require(handle,"plugin handle");
    count=reinterpret_cast<Counter>(dlsym(handle,"labCount"));
    require(count,"counter symbol");
    double pluginUs=us(start);
    Fixture f(argv[2]);
    if(mode=="stable") {
        // Control for the first stronger session opinion on each existing input.
        f.change(7);
        edit(f.m,"lab:unused",10.);
    }
    if(timed) {
        edit(f.a,"lab:width",2.5,UsdTimeCode(1.));
        edit(f.a,"lab:width",3.5,UsdTimeCode(2.));
    }
    Notices notes;
    ExecUsdSystem sys(f.s);
    double setup=us(start);
    auto t=Clock::now();
    auto req=request(f,sys,notes);
    double build=us(t);
    require(req.IsValid(),"request");
    if(trace) TraceCollector::GetInstance().SetEnabled(true);
    int serial=1;
    auto step=[&](const std::string &name,auto change,bool prepare,bool save) {
        TRACE_SCOPE_DYNAMIC(name);
        auto prior=snapshot();
        auto begin=Clock::now();
        double c=cpu();
        change();
        double editUs=us(begin);
        require(req.IsValid(),"expired");
        auto tick=Clock::now();
        if(prepare) sys.PrepareRequest(req);
        double prep=prepare?us(tick):0;
        require(req.IsValid(),"invalid after prepare");
        tick=Clock::now();
        auto view=sys.Compute(req);
        double compute=us(tick);
        tick=Clock::now();
        Frame result{extract(view,0),extract(view,4),value<double>(view,8)};
        double marshal=us(tick), wall=us(begin),cost=cpu()-c;
        auto after=snapshot();
        if(after[9]) {
            std::cerr<<"callback errors "<<after[9]<<" node deltas";
            for(int i=0;i<9;++i) std::cerr<<" "<<(after[i]-prior[i]);
            std::cerr<<std::endl;
            throw std::runtime_error("callback failed");
        }
        auto points=UsdGeomMesh(f.a).GetPointsAttr();
        VtVec3fArray authored;
        require(!points.HasAuthoredValueOpinion() && !points.Get(&authored),"unexpected points");
        std::cout<<"{\"step\":\""<<name<<"\",\"pid\":"<<getpid()
                 <<",\"request\":"<<serial<<",\"setup_us\":"<<setup<<",\"plugin_us\":"<<pluginUs
                 <<",\"build_us\":"<<build<<",\"edit_us\":"<<editUs
                 <<",\"prepare_us\":"<<prep<<",\"compute_us\":"<<compute
                 <<",\"marshal_us\":"<<marshal<<",\"before\":";
        array(prior);std::cout<<",\"after\":";array(after);
        notes.emit();
        output(result,name,save);
        measure(wall,cost);
    };
    if (mode=="load") {
        step("ready",[]{},true,false);
        maps();
        for(unsigned int i=0;;++i) {
            edit(f.a,"lab:width",i%2?2.:3.);
            auto view=sys.Compute(req);
            auto result=value<Result>(view,3);
            require(result.vertices.size()==4225 && count(9)==0,"load");
            if(i%100==99) std::cout<<"{\"iterations\":"<<i+1<<",\"far\":"<<count(3)<<"}"<<std::endl;
        }
    } else if(mode=="bad-edit") {
        step("valid",[]{},true,false);
        step("invalid",[&]{edit(f.a,"lab:width",-2.);},false,false);
        return 3;
    } else if(bench) {
        for(int i=-1;i<120;++i) step(category(i),[&]{mutate(f,i);},i==-1,false);
    } else if(timed) {
        step("Default",[&]{sys.ChangeTime(UsdTimeCode::Default());},true,false);
        for(int i:{1,2,2}) step("T"+std::to_string(i),[&]{sys.ChangeTime(UsdTimeCode(i));},false,false);
    } else if(mode=="cold") {
        step("S9",[]{},true,true);
    } else if(mode=="structure") {
        step("initial",[]{},true,false);
        require(f.b.SetActive(false),"deactivate");
        require(!req.IsValid(),"provider request should expire");
        std::cout<<"{\"step\":\"expired\",\"valid\":false";notes.emit();std::cout<<"}"<<std::endl;
        require(f.b.SetActive(true),"reactivate");
        f.b=f.s->GetPrimAtPath(SdfPath("/World/B"));
        t=Clock::now();
        req=request(f,sys,notes);
        ++serial;build=us(t);
        step("rebuild",[]{},true,false);
    } else {
        require(mode=="steps" || trace,"mode");
        for(int i=0;i<=8;i++)
            step("S"+std::to_string(i),[&]{f.change(i);},i==0,!trace);
        for(int i=0;i<4;i++) step("S8",[]{},false,false);
    }
    if(trace) {
        TraceCollector::GetInstance().SetEnabled(false);
        std::ofstream report("trace.json");
        TraceReporter::GetGlobalReporter()->ReportChromeTracing(report);
        ExecSystem::Diagnostics(&sys).GraphNetwork("network.dot");
    }
    maps();
    require(!f.s->GetRootLayer()->IsDirty(),"fixture changed");
} catch(const std::exception &e) { std::cerr<<e.what()<<std::endl;return 2; }
