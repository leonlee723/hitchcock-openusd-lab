#include "fixture.h"
using namespace lab;
int main(int argc,char **argv) try {
    require(argc==4,"plain mode fixture plugin");
    auto start=Clock::now();
    std::cout<<std::setprecision(15);
    auto plugin=configure(argv[3]);
    Fixture f(argv[2]);
    require(!plugin->IsLoaded(),"ordinary executor loaded Exec plugin");
    if(std::string(argv[1])=="invalid") {
        for(int i=0;i<6;i++) {
            auto p=corners(2,1);
            Faces q{0,1,2,3};
            if(i==0) p[1]=p[0];
            if(i==1) p[2][1]=NAN;
            if(i==2) q[3]=2;
            if(i==3) q[3]=4;
            if(i==4) p.pop_back();
            try { subdivide(p,q,i==5?30:1); return 3; }
            catch(const std::runtime_error &e) { std::cout<<i<<" rejected "<<e.what()<<"\n"; }
        }
        return 0;
    }
    double setup=us(start);
    bool bench=std::string(argv[1])=="bench";
    for (int i=bench?-1:0;i<(bench?120:9);++i) {
        auto t=Clock::now(); double c=cpu();
        if(bench) mutate(f,i); else f.change(i);
        const auto tc=UsdTimeCode::Default();
        auto begin=Clock::now();
        auto a=sample(f.a,tc),b=sample(f.b,tc);
        auto weight=read<double>(f.m,"lab:weight");
        double marshal=us(begin);
        auto call=Clock::now();
        Frame frame{ordinary(a),ordinary(b),marker(weight)};
        double work=us(call),wall=us(t),cost=cpu()-c;
        std::string step=bench?category(i):"S"+std::to_string(i);
        std::cout<<"{\"step\":\""<<step<<"\",\"setup_us\":"<<setup
                 <<",\"marshal_us\":"<<marshal<<",\"compute_us\":"<<work;
        output(frame,step,!bench);
        measure(wall,cost);
    }
    maps();
} catch(const std::exception &e) { std::cerr<<e.what()<<std::endl;return 2; }
