source scripts/unified/env.sh
cd "$B"
curl -fsSL --retry 2 https://mirrors.aliyun.com/ubuntu/pool/main/g/google-perftools/libgoogle-perftools4_2.9.1-0ubuntu3_amd64.deb -o profiler.deb
echo "324706ee02b3819422eaa4c6bc3008fe6f67a2bc282b8cc3bb2eac6f37fe8416  profiler.deb" | sha256sum -c
dpkg-deb -x profiler.deb profiler
dir=$B/profiler/usr/lib/x86_64-linux-gnu
cd build-probe
ninja -t commands native-stress|tail -1 |sed "s@ CMakeFiles/native-stress.dir/stress.cpp.o@ -Wl,--no-as-needed $dir/libtcmalloc.so.4 CMakeFiles/native-stress.dir/stress.cpp.o@;s@-o native-stress @-o $B/bin/profile-stress @"|bash -e
export LD_LIBRARY_PATH=$dir:$B/extra/lib:$LD_LIBRARY_PATH PXR_WORK_THREAD_LIMIT=4
HEAPPROFILE=$B/heap HEAP_PROFILE_ALLOCATION_INTERVAL=99999999999 HEAP_PROFILE_TIME_INTERVAL=10 "$B/bin/profile-stress" "$(mktemp -d)/cycles" 45
