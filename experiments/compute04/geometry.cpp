#include <igl/boundary_loop.h>
#include <igl/per_face_normals.h>
#include <opensubdiv/far/topologyDescriptor.h>
#include <opensubdiv/far/primvarRefiner.h>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <memory>
#include <set>
#include <stdexcept>
#include <sys/resource.h>
using namespace OpenSubdiv;
using Faces = std::vector<int>;
struct Point {
    float x,y,z;
    void Clear(){ x=y=z=0; }
    void AddWithWeight(const Point& p,float w){ x+=w*p.x; y+=w*p.y; z+=w*p.z; }
};
struct Mesh { std::vector<Point> p; Faces q; };
void check(bool ok) { if(!ok) throw std::runtime_error("invalid mesh or unexpected result"); }
void validate(const Mesh& m) {
    check(!m.p.empty() && !m.q.empty() && m.q.size()%4==0);
    for(auto v:m.p) check(std::isfinite(v.x)&&std::isfinite(v.y)&&std::isfinite(v.z));
    for(size_t i=0;i<m.q.size();i+=4){
        std::set<int> face;
        for(int j=0;j<4;++j){
            int id=m.q[i+j];
            check(id>=0 && size_t(id)<m.p.size() && face.insert(id).second);
        }
    }
}
Mesh refine(const Mesh& m,int levels,bool sharp=false){
    validate(m);
    Far::TopologyDescriptor d;
    Faces sizes(m.q.size()/4,4);
    d.numVertices=m.p.size(); d.numFaces=sizes.size();
    d.numVertsPerFace=sizes.data(); d.vertIndicesPerFace=m.q.data();
    int edges[]={0,1,1,2,2,3,3,0};
    float weights[]={10,10,10,10};
    if(sharp){d.numCreases=4;d.creaseVertexIndexPairs=edges;d.creaseWeights=weights;}
    Sdc::Options opts;
    opts.SetVtxBoundaryInterpolation(Sdc::Options::VTX_BOUNDARY_EDGE_ONLY);
    using Factory=Far::TopologyRefinerFactory<Far::TopologyDescriptor>;
    std::unique_ptr<Far::TopologyRefiner> ref(Factory::Create(d,Factory::Options(Sdc::SCHEME_CATMARK,opts)));
    check(bool(ref));
    ref->RefineUniform(Far::TopologyRefiner::UniformOptions(levels));
    Far::PrimvarRefiner eval(*ref);
    Mesh out{m.p,{}};
    for(int l=1;l<=levels;++l){
        std::vector<Point> next(ref->GetLevel(l).GetNumVertices());
        eval.Interpolate(l,out.p,next);
        out.p.swap(next);
    }
    auto& last=ref->GetLevel(levels);
    for(int i=0;i<last.GetNumFaces();++i){
        auto f=last.GetFaceVertices(i);
        check(f.size()==4);
        for(int k=0;k<4;k++) out.q.push_back(f[k]);
    }
    validate(out);
    return out;
}
Eigen::MatrixXd normals(const Mesh& m, int boundary){
    validate(m);
    Eigen::MatrixXd V(m.p.size(),3),N;
    Eigen::MatrixXi F(m.q.size()/2,3);
    for(int i=0;i<V.rows();i++) V.row(i)<<m.p[i].x,m.p[i].y,m.p[i].z;
    for(int i=0;i<F.rows();i+=2){
        auto a=m.q.data()+i*2;
        F.row(i)<<a[0],a[1],a[2];
        F.row(i+1)<<a[0],a[2],a[3];
    }
    for(int i=0;i<F.rows();i++){
        Eigen::Vector3d u=V.row(F(i,1))-V.row(F(i,0)),v=V.row(F(i,2))-V.row(F(i,0));
        check(u.cross(v).norm()>1e-10);
    }
    std::vector<std::vector<int>> loops;
    igl::boundary_loop(F,loops);
    check(boundary ? loops.size()==1 && int(loops[0].size())==boundary : loops.empty());
    igl::per_face_normals(V,F,N);
    check(N.allFinite() && (N.rowwise().norm().array()-1).abs().maxCoeff()<1e-7);
    if(boundary) check((N.col(2).array()-1).abs().maxCoeff()<1e-7);
    return N;
}
int main(int argc,char** argv) try {
    static_assert(EIGEN_WORLD_VERSION==3 && EIGEN_MAJOR_VERSION==4 && OPENSUBDIV_VERSION_NUMBER==30601);
    Mesh patch{{{-1,-.5,0},{1,-.5,0},{1,.5,0},{-1,.5,0}},{0,1,2,3}};
    Mesh cube{{{-1,-1,-1},{1,-1,-1},{1,1,-1},{-1,1,-1},{-1,-1,1},{1,-1,1},{1,1,1},{-1,1,1}},
              {0,3,2,1,4,5,6,7,0,1,5,4,1,2,6,5,2,3,7,6,3,0,4,7}};
    if(argc==2 && std::string(argv[1])=="bake"){
        for(auto& v:patch.p) check(bool(std::cin>>v.x>>v.y>>v.z));
        for(int& i:patch.q) check(bool(std::cin>>i));
        std::cin>>std::ws; check(std::cin.eof());
        check(patch.q==Faces({0,1,2,3}));
        normals(patch,4);
        auto m=refine(patch,6);
        auto n=normals(m,256);
        check(m.p.size()==4225 && m.q.size()==16384);
        std::cout.precision(9);
        for(auto p:m.p) std::cout<<p.x<<" "<<p.y<<" "<<p.z<<"\n";
        for(int i:m.q) std::cout<<i<<" ";
        std::cout<<"\n"<<n<<"\n";
        std::cout.flush(); return std::cout.good()?0:5;
    }
    check(argc==1);
    for(int i=0;i<4;i++){
        Mesh bad=patch;
        if(i==0) bad.p[0].x=NAN;
        if(i==1) bad.q[0]=4;
        if(i==2) bad.q[0]=1;
        if(i==3) bad.p[1]=bad.p[0];
        try{normals(bad,4);return 6;} catch(const std::runtime_error&){}
    }
    using Clock=std::chrono::steady_clock;
    double first=0;
    auto start=Clock::now();
    for(int k=0;k<101;k++){
        normals(patch,4); normals(cube,0);
        auto a=refine(patch,1),b=refine(cube,1),c=refine(cube,1,true);
        check(a.p.size()==9 && a.q.size()==16 && b.p.size()==26 && b.q.size()==96);
        check(std::abs(a.p[0].x+.75)<1e-6 && std::abs(a.p[0].y+.375)<1e-6);
        check(std::abs(b.p[0].z+5./9)<1e-6 && std::abs(c.p[0].z+1)<1e-6);
        if(!k){
            first=std::chrono::duration<double,std::micro>(Clock::now()-start).count();
            std::cout<<"quad 9/4 corner "<<a.p[0].x<<" "<<a.p[0].y<<" cube 26/24 smooth_z "<<b.p[0].z<<" crease_z "<<c.p[0].z<<"\n";
            start=Clock::now();
        }
    }
    rusage r{}; getrusage(RUSAGE_SELF,&r);
    std::cout<<"boundary=4/0 planar normals +Z; rejected=4 ABI="<<_GLIBCXX_USE_CXX11_ABI
             <<" first_us="<<first<<" next100_us="<<std::chrono::duration<double,std::micro>(Clock::now()-start).count()
             <<" maxrss_KiB="<<r.ru_maxrss<<"\n";
    std::cout<<std::ifstream("/proc/self/maps").rdbuf();
} catch(const std::exception& e){ std::cerr<<e.what()<<"\n"; return 2; }
