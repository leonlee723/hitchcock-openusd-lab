#include "kernel.h"
#include <pxr/exec/exec/builtinComputations.h>
#include <pxr/exec/exec/registerSchema.h>
#include <pxr/exec/exec/typeRegistry.h>
#include <pxr/exec/vdf/context.h>
#include <pxr/exec/vdf/readIterator.h>
#include <pxr/usd/sdf/path.h>
#include <atomic>

PXR_NAMESPACE_USING_DIRECTIVE
using namespace lab;
namespace {
std::atomic<unsigned long> counts[12]{};
const TfToken width("lab:width"), height("lab:height"), levels("lab:levels"),
    indices("faceVertexIndices"), matrix("xformOp:transform"), weight("lab:weight"),
    pts("labPoints"), local("labBounds"), world("labWorld"), smooth("labFar"),
    mark("labWeight");

template<class T, class F>
T guarded(const VdfContext &c, int offset, F f) noexcept {
    try {
        auto path=c.GetInputValue<SdfPath>(ExecBuiltinComputations->computePath);
        int slot=path==SdfPath("/World/A") ? 0 : path==SdfPath("/World/B") ? 4 : 8;
        require((slot<8 && offset<4) || (slot==8 && offset==0 &&
                path==SdfPath("/World/Marker")),"provider");
        ++counts[slot+offset];
        return f();
    } catch (...) {
        ++counts[9];
        return T{};
    }
}
}
extern "C" unsigned long labCount(int i) { return counts[i].load(); }

TF_REGISTRY_FUNCTION(ExecTypeRegistry) {
    ExecTypeRegistry::RegisterType(Points{});
    ExecTypeRegistry::RegisterType(Result{});
}

EXEC_REGISTER_COMPUTATIONS_FOR_SCHEMA(HitchcockLabPatchAPI) {
    ++counts[10];
    self.PrimComputation(pts)
        .Callback(+[](const VdfContext &c) {
            return guarded<Points>(c,0,[&] {
                return corners(c.GetInputValue<double>(width),c.GetInputValue<double>(height));
            });
        }).Inputs(AttributeValue<double>(width),AttributeValue<double>(height),
                  Computation<SdfPath>(ExecBuiltinComputations->computePath));
    self.PrimComputation(local)
        .Callback(+[](const VdfContext &c) {
            return guarded<Points>(c,1,[&] {return bounds(c.GetInputValue<Points>(pts));});
        }).Inputs(Computation<Points>(pts),Computation<SdfPath>(ExecBuiltinComputations->computePath));
    self.PrimComputation(world)
        .Callback(+[](const VdfContext &c) {
            return guarded<Points>(c,2,[&] {
                return translate(c.GetInputValue<Points>(local),c.GetInputValue<GfMatrix4d>(matrix));
            });
        }).Inputs(Computation<Points>(local),AttributeValue<GfMatrix4d>(matrix),
                  Computation<SdfPath>(ExecBuiltinComputations->computePath));
    self.PrimComputation(smooth)
        .Callback(+[](const VdfContext &c) {
            return guarded<Result>(c,3,[&] {
                Faces faces;
                for (VdfReadIterator<int> it(c,indices); !it.IsAtEnd(); ++it) {
                    require(faces.size()<4,"index budget");
                    faces.push_back(*it);
                }
                return subdivide(c.GetInputValue<Points>(pts),faces,
                                 c.GetInputValue<int>(levels));
            });
        }).Inputs(Computation<Points>(pts),AttributeValue<int>(indices),AttributeValue<int>(levels),
                  Computation<SdfPath>(ExecBuiltinComputations->computePath));
}

EXEC_REGISTER_COMPUTATIONS_FOR_SCHEMA(HitchcockLabMarkerAPI) {
    ++counts[11];
    self.PrimComputation(mark)
        .Callback(+[](const VdfContext &c) {
            return guarded<double>(c,0,[&] {return marker(c.GetInputValue<double>(weight));});
        }).Inputs(AttributeValue<double>(weight),Computation<SdfPath>(ExecBuiltinComputations->computePath));
}
