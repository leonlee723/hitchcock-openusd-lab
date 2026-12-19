#include <cuda_runtime.h>
#include <cstdio>
static_assert(CUDART_VERSION == 12080);
#define CHECK(call) do { auto err = (call); if (err != cudaSuccess) { \
  std::fprintf(stderr, "%s: %s\n", #call, cudaGetErrorString(err)); return 1; } } while (0)

__global__ void square(int *out) { *out = 7 * 7; }
int main() {
    int version = 0, value = 0;
    cudaDeviceProp device{};
    CHECK(cudaRuntimeGetVersion(&version));
    CHECK(cudaGetDeviceProperties(&device, 0));
    int *out = nullptr;
    CHECK(cudaMalloc(&out, sizeof(int)));
    square<<<1, 1>>>(out);
    CHECK(cudaGetLastError());
    CHECK(cudaMemcpy(&value, out, sizeof(value), cudaMemcpyDeviceToHost));
    CHECK(cudaFree(out));
    std::printf("device=%s headers=%d runtime=%d result=%d\n",
                device.name, CUDART_VERSION, version, value);
    return version == 12080 && value == 49 ? 0 : 1;
}
