#include <cmath>
#include <cstddef>
extern "C" int transform(const float *p,float *q,int n){
    if(!p||!q||n<=0||n>1000000) return 1;
    for(int i=0;i<n;++i,p+=3,q+=4){
        q[0]=.25f-p[1]; q[1]=p[0]-.125f; q[2]=p[2]+.5f;
        q[3]=std::sqrt(p[0]*p[0]+p[1]*p[1]+p[2]*p[2]);
    }
    return 0;
}
