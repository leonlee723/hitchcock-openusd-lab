// Private child process. Input is a validated triangle or quad view from the provider.
#include <igl/boundary_loop.h>
#include <igl/per_face_normals.h>
#include <opensubdiv/far/topologyDescriptor.h>
#include <opensubdiv/far/primvarRefiner.h>
#include <embree3/rtcore.h>
#include <chrono>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <memory>
#include <set>
#include <sys/resource.h>
using namespace OpenSubdiv;
using Clock=std::chrono::steady_clock;
using namespace std;
static_assert(EIGEN_WORLD_VERSION==3 && EIGEN_MAJOR_VERSION==4 && OPENSUBDIV_VERSION_NUMBER==30601 && RTC_VERSION==31305);
struct Point {
 float x,y,z;
 void Clear(){x=y=z=0;}
 void AddWithWeight(const Point& a,float w){x+=a.x*w;y+=a.y*w;z+=a.z*w;}
};
void check(bool ok){ if(!ok) throw runtime_error("invalid kernel input or result"); }
int indexIn(int limit){int x;cin>>x;check(x>=0 && x<limit);return x;}
float scalar(){float x;cin>>x;check(isfinite(x)&&abs(x)<=10000);return x;}
double elapsed(Clock::time_point t){return chrono::duration<double>(Clock::now()-t).count();}
void subdiv(vector<Point> p,const vector<int>& faces){
 int level=indexIn(3),nc=indexIn(4097);
 vector<int> sizes(faces.size()/4,4),pairs;
 vector<float> weights;
 for(int i=0;i<nc;i++){
  pairs.push_back(indexIn(p.size())); pairs.push_back(indexIn(p.size()));
  weights.push_back(scalar());check(weights.back()>0&&weights.back()<=10);
 }
 Far::TopologyDescriptor d;
 d.numVertices=p.size();d.numFaces=sizes.size();
 d.numVertsPerFace=sizes.data();d.vertIndicesPerFace=faces.data();
 d.numCreases=nc;d.creaseVertexIndexPairs=pairs.data();d.creaseWeights=weights.data();
 Sdc::Options opts;opts.SetVtxBoundaryInterpolation(Sdc::Options::VTX_BOUNDARY_EDGE_ONLY);
 using Factory=Far::TopologyRefinerFactory<Far::TopologyDescriptor>;
 unique_ptr<Far::TopologyRefiner> ref(Factory::Create(d,Factory::Options(Sdc::SCHEME_CATMARK,opts)));
 check(bool(ref));
 if(level)ref->RefineUniform(Far::TopologyRefiner::UniformOptions(level));
 Far::PrimvarRefiner eval(*ref);
 for(int j=1;j<=level;++j){
  vector<Point> tmp(ref->GetLevel(j).GetNumVertices());
  eval.Interpolate(j,p,tmp);p.swap(tmp);
 }
 auto& last=ref->GetLevel(level);
 cout<<p.size()<<" "<<last.GetNumFaces()<<"\n";
 for(auto v:p)cout<<v.x<<" "<<v.y<<" "<<v.z<<"\n";
 for(int i=0;i<last.GetNumFaces();i++){
  auto f=last.GetFaceVertices(i);
  for(int k=0;k<4;k++)cout<<f[k]<<" ";
  cout<<"\n";
 }
}
void iglView(const vector<Point>& p,const vector<int>& faces){
 Eigen::MatrixXd V(p.size(),3),N;
 Eigen::MatrixXi F(faces.size()/3,3);
 for(int i=0;i<V.rows();i++) V.row(i)<<p[i].x,p[i].y,p[i].z;
 for(int i=0;i<F.rows();i++)for(int j=0;j<3;j++) F(i,j)=faces[3*i+j];
 vector<vector<int>> loops;
 igl::boundary_loop(F,loops);igl::per_face_normals(V,F,N);
 check(N.allFinite());
 cout<<loops.size()<<"\n";
 for(auto& loop:loops){for(int i:loop)cout<<i<<" ";cout<<"\n";}
 for(int i=0;i<N.rows();i++)cout<<N(i,0)<<" "<<N(i,1)<<" "<<N(i,2)<<"\n";
}
void rays(const vector<Point>& p,const vector<int>& faces){
 auto start=Clock::now();
 RTCDevice dev=rtcNewDevice("threads=2");check(dev);
 auto scene=rtcNewScene(dev);check(scene);
 rtcSetSceneFlags(scene, RTC_SCENE_FLAG_ROBUST);
 auto geom=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);check(geom);
 rtcSetSharedGeometryBuffer(geom,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,p.data(),0,sizeof(Point),p.size());
 rtcSetSharedGeometryBuffer(geom,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,faces.data(),0,3*sizeof(int),faces.size()/3);
 rtcCommitGeometry(geom);auto id=rtcAttachGeometry(scene,geom);rtcReleaseGeometry(geom);rtcCommitScene(scene);
 check(rtcGetDeviceError(dev)==RTC_ERROR_NONE);
 double build=elapsed(start),cast=0;
 RTCIntersectContext ctx;rtcInitIntersectContext(&ctx);
 int n=indexIn(10001);
 for(int i=0;i<n;i++){
  RTCRayHit hit{};auto& r=hit.ray;
  r.org_x=scalar();r.org_y=scalar();r.org_z=scalar();
  r.dir_x=scalar();r.dir_y=scalar();r.dir_z=scalar();
  r.tnear=scalar();r.tfar=scalar();r.mask=~0u;
  check(r.tnear>=0&&r.tfar>r.tnear);
  hit.hit.geomID=RTC_INVALID_GEOMETRY_ID;
  auto shadow=r;
  auto t=Clock::now();rtcIntersect1(scene,&ctx,&hit);rtcOccluded1(scene,&ctx,&shadow);cast+=elapsed(t);
  auto& h=hit.hit;check((shadow.tfar<0)==(h.geomID==id));
  if(h.geomID!=id)cout<<"-1\n";
  else cout<<h.primID<<" "<<r.tfar<<" "<<h.u<<" "<<h.v<<" "<<h.Ng_x<<" "<<h.Ng_y<<" "<<h.Ng_z<<"\n";
 }
 check(rtcGetDeviceError(dev)==RTC_ERROR_NONE);
 cout<<build<<" "<<cast<<"\n";
 rtcReleaseScene(scene);rtcReleaseDevice(dev);
}
int main() try {
 rlimit mem={2147483648,2147483648};check(setrlimit(RLIMIT_AS,&mem)==0);
 cin.exceptions(ios::badbit|ios::failbit);cin.tie(nullptr);cout<<setprecision(12);
 string op;cin>>op;int n=indexIn(65537),m=indexIn(100001),k=op=="far"?4:3;
 check(n>=3&&m>0&&m*(k-2)<=100000);
 vector<Point> points(n);points.reserve(n+1);vector<int> faces(k*m);
 for(auto& p:points)p={scalar(),scalar(),scalar()};
 for(int i=0;i<m;i++){
  set<int> seen;
  for(int j=0;j<k;j++)check(seen.insert(faces[k*i+j]=indexIn(n)).second);
 }
 if(op=="far")subdiv(points,faces);
 else if(op=="igl")iglView(points,faces);
 else if(op=="rtc")rays(points,faces);
 else return 2;
 ifstream maps("/proc/self/maps");
 string line;
 while(getline(maps,line))if(line.find(".so")!=string::npos)cerr<<line<<"\n";
 return 0;
} catch(const exception& e){cerr<<e.what();return 1;}
