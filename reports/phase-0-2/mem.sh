source scripts/unified/env.sh
export LD_LIBRARY_PATH=$B/extra/lib:$LD_LIBRARY_PATH PXR_WORK_THREAD_LIMIT=4
# Separate, short diagnostic. Do not alter the acceptance binary.
sed -e '1i #include <malloc.h>\n#include <cstdlib>' \
 -e '/    loaded.push_back/i\    if (std::getenv("SKIP_RAY")) return;' \
 -e 's/elapsed+30/elapsed+10/g' \
 -e '/            struct rusage/i\            malloc_trim(0); std::cout << "heap=" << mallinfo2().uordblks << " ";' \
 -e 's/auto stage = UsdStage::CreateInMemory();/auto stage = std::getenv("DISK") ? UsdStage::CreateNew(base) : UsdStage::CreateInMemory();/' \
 -e 's/auto root = SdfLayer::CreateAnonymous(".usda");/auto root = std::getenv("DISK") ? SdfLayer::CreateNew(file) : SdfLayer::CreateAnonymous(".usda");/' \
 -e 's/CHECK(stage->GetRootLayer()->Export(base));/CHECK(std::getenv("DISK") ? stage->GetRootLayer()->Save() : stage->GetRootLayer()->Export(base));/' \
 -e 's/CHECK(root->Export(file));/CHECK(std::getenv("DISK") ? root->Save() : root->Export(file));/' scripts/unified/probe/stress.cpp >$B/mem.cpp
cd "$B/build-probe"
ninja -t commands native-stress |sed -e "s@$R/scripts/unified/probe/stress.cpp@$B/mem.cpp@g;s@CMakeFiles/native-stress.dir/stress.cpp.o@$B/mem.o@g;s@-o native-stress @-o $B/bin/mem @" |bash -e
ulimit -c 0
for mode in SKIP_RAY DISK NORMAL; do
  env "$mode=1" "$B/bin/mem" "$(mktemp -d)/test" 60 >"$B/mem-$mode.log" 2>&1 || echo "failed $mode"
done
