#include <pxr/pxr.h>
#include <pxr/usd/usd/stage.h>
#include <pxr/usd/usdGeom/mesh.h>
#include <pxr/usd/usdGeom/cube.h>
#include <pxr/usd/usdGeom/metrics.h>
#include <pxr/usd/usdGeom/primvarsAPI.h>
#include <pxr/usd/usdShade/materialBindingAPI.h>
#include <pxr/usd/usdShade/material.h>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>

PXR_NAMESPACE_USING_DIRECTIVE
namespace fs = std::filesystem;
#define CHECK(expr) do { if (!(expr)) throw std::runtime_error(#expr); } while (false)

int main(int argc, char** argv) try {
    CHECK(argc == 2);
    const auto sdk = fs::canonical("/proc/self/exe").parent_path().parent_path() / "sdk";
    std::ifstream maps("/proc/self/maps");
    std::string line;
    bool found = false;
    while (std::getline(maps, line)) {
        auto slash = line.find('/');
        if (slash == std::string::npos) continue;
        fs::path file = line.substr(slash);
        if (file.filename().string().find("libtbb.so") == 0) CHECK(file.filename().string().find("libtbb.so.12") == 0);
        if (file.filename() == "libusd_usd.so" || file.filename().string().find("libtbb.so.12") == 0) {
            CHECK(file.parent_path() == sdk / "lib");
            if (file.filename() == "libusd_usd.so") found = true;
            if (line.find(" 00000000 ") != std::string::npos) std::cout << file << '\n';
        }
    }
    CHECK(found && PXR_VERSION == 2611);
    std::cout << SDK_ID << " PXR_VERSION=" << PXR_VERSION << " ABI=" << _GLIBCXX_USE_CXX11_ABI << '\n';
    const auto dir = fs::canonical(argv[1]);
    auto cpp = (dir / "cpp.usda").string();
    CHECK(!fs::exists(cpp) && !fs::is_symlink(cpp));
    {
        auto stage = UsdStage::CreateNew(cpp);
        CHECK(stage && UsdGeomCube::Define(stage, SdfPath("/Cube")));
        CHECK(stage->GetRootLayer()->Save());
    }
    CHECK(UsdGeomCube::Get(UsdStage::Open(cpp), SdfPath("/Cube")));
    const auto file = dir / "work.usda";
    CHECK(fs::is_regular_file(file) && !fs::is_symlink(file) && fs::hard_link_count(file) == 1);
    auto stage = UsdStage::Open(file.string());
    CHECK(stage && stage->GetDefaultPrim().GetPath() == SdfPath("/World"));
    CHECK(UsdGeomGetStageUpAxis(stage) == UsdGeomTokens->z && UsdGeomGetStageMetersPerUnit(stage) == 1);
    CHECK(stage->GetFramesPerSecond() == 24 && stage->GetTimeCodesPerSecond() == 24);
    auto root = stage->GetRootLayer();
    CHECK(root->GetSubLayerPaths().size() == 1 && root->GetSubLayerPaths()[0] == std::string("fixture.usda"));
    auto tile = UsdGeomMesh::Get(stage, SdfPath("/World/Props/Tile"));
    auto cube = UsdGeomCube::Get(stage, SdfPath("/World/Props/Marker"));
    CHECK(tile && cube && cube.ComputeLocalToWorldTransform(UsdTimeCode::Default()).ExtractTranslation() == GfVec3d(1.5,0,0));
    VtIntArray faces, indices;
    VtVec3fArray points;
    CHECK(tile.GetPointsAttr().Get(&points) && points.size()==4 && points[0] == GfVec3f(-1,-.5,0));
    CHECK(tile.GetFaceVertexCountsAttr().Get(&faces) && faces == VtIntArray({4}));
    CHECK(tile.GetFaceVertexIndicesAttr().Get(&indices) && indices == VtIntArray({0,1,2,3}));
    float weight = 0;
    CHECK(UsdGeomPrimvarsAPI(tile).GetPrimvar(TfToken("weight")).Get(&weight) && weight == .25f);
    auto material = UsdShadeMaterialBindingAPI(tile.GetPrim()).ComputeBoundMaterial();
    CHECK(material && material.GetPath() == SdfPath("/World/Looks/Blue"));
    auto translate = tile.GetPrim().GetAttribute(TfToken("xformOp:translate"));
    GfVec3d pos;
    CHECK(translate.Get(&pos) && pos == GfVec3d(0));
    stage->SetEditTarget(root);
    CHECK(translate.Set(GfVec3d(-.5,0,0)) && root->Save());
    std::cout << "C++ reopen OK, Python fixture OK, Tile x=0 -> -0.5, Marker x=1.5\n";
    return 0;
} catch (const std::exception &e) { std::cerr << e.what() << '\n'; return 1; }
