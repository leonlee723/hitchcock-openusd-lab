#include <cuda_runtime.h>
#include <cstdio>
#define CHECK(expr) do { auto rc=(expr); if (rc!=cudaSuccess) { std::fprintf(stderr,"%s: %s\n",#expr,cudaGetErrorString(rc));return 2;} } while(0)
__global__ void square(int *p){int i=threadIdx.x;p[i]=i*i;}
int main(){
    int v,d,h[32],*p; cudaDeviceProp prop;
    CHECK(cudaGetDeviceProperties(&prop,0));
    CHECK(cudaRuntimeGetVersion(&v)); CHECK(cudaDriverGetVersion(&d));
    CHECK(cudaMalloc(&p,sizeof h)); square<<<1,32>>>(p);
    CHECK(cudaGetLastError()); CHECK(cudaDeviceSynchronize());
    CHECK(cudaMemcpy(h,p,sizeof h,cudaMemcpyDeviceToHost)); CHECK(cudaFree(p));
    for(int i=0;i<32;i++) if(h[i]!=i*i) return 3;
    std::printf("%s sm%d%d runtime=%d driverAPI=%d square31=%d\n",prop.name,prop.major,prop.minor,v,d,h[31]);
    return v==12080?0:4;
}
