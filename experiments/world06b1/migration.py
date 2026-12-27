from pathlib import Path
import json, sys

a = json.loads(Path(sys.argv[1]).read_bytes())
policies = {}
for name, entry, cmd, scope, mapping, stage in [
    (
        "create",
        "actions/create_prim.py → common_cmds/create_prim.cpp",
        "Create > Geometry > Cube",
        "new immediate Xform and Visual mesh",
        "create_box@1",
        "0.7",
    ),
    (
        "move",
        "common_tools/viewport_move_tool_context.cpp → viewport_move_tool_command.cpp",
        "W / move",
        "single registered box, translation only",
        "translate@1",
        "0.7",
    ),
    (
        "display",
        "usd_details_view.py VariantComboBox.updateVariantSelection",
        "Metadata > displayState",
        "shown / hidden only",
        "visibility@1",
        "0.8",
    ),
    (
        "history",
        "startup.py → app/core/undo/stack.cpp",
        "undo_action / redo_action",
        "session navigation",
        "world.rollback_revision",
        "0.9a",
    ),
    (
        "model",
        "common_cmds entry_point.cpp",
        "create_mesh / duplicate / remove / pivot / rotate / scale / parent",
        "geometry or hierarchy",
        None,
        "0.7",
    ),
    (
        "appearance",
        "common_cmds/assign_material.cpp and create_camera_from_view.cpp",
        "material / lights / camera",
        "looks and optics",
        None,
        "0.8",
    ),
    (
        "outliner",
        "usd_stage_data_source.cpp toggle_column / outliner.py",
        "Delete / cut / copy / paste / rename / visibility",
        "direct prim edits",
        None,
        "0.9a",
    ),
    (
        "files",
        "file_menu.py and layer_cmds",
        "save / export / new / open / reload / layer / edit target / reference",
        "file, session or composition",
        None,
        "0.9a",
    ),
    (
        "plugins",
        "startup.py and package entry points",
        "script editor / plug-in manager / layer text",
        "external execution",
        None,
        "Phase 2 security review",
    ),
    (
        "other",
        "OpenDCC packages",
        "unknown / render / expressions / timeline",
        "unmigrated",
        None,
        "0.9c or animation",
    ),
    ("view", "viewport_gl_widget.cpp", "camera navigation / select", "UI interaction", None, "UI"),
]:
    ok = mapping is not None
    policies[name] = dict(
        entry=entry,
        native=cmd,
        scope=scope,
        sdk=mapping,
        sideEffect="World revision"
        if ok
        else "interaction"
        if name == "view"
        else "potential native writes",
        authorization="enrolled local test review" if ok else "none",
        preview="anonymous layer" if name == "move" else None,
        undo="reviewed restore" if ok else None,
        status="LIMITED" if ok else "UI" if name == "view" else "NOT_MIGRATED",
        managed="reroute" if ok else "viewport only" if name == "view" else "not allowed",
        followup=stage,
        evidence="round1Y/events.jsonl" if ok else "native inventory only",
    )
for row in a["actions"]:
    t = row["text"].lower()
    row["policy"] = (
        "create"
        if t == "cube"
        else "history"
        if t in ["undo", "redo"]
        else "move"
        if t == "move tool"
        else "plugins"
        if "script" in t or "plug-in" in t
        else "files"
        if any(k in t for k in ["layer", "save", "export", "reference", "stage", "edit target"])
        else "appearance"
        if "light" in t or "camera" in t
        else "model"
        if t
        in ["sphere", "cone", "cylinder", "capsule", "center pivot", "scale tool", "rotate tool"]
        else "other"
    )
a["policies"] = policies
a["coverage"] = (
    "Named actions in managed main window at attachment and literal common_cmds/common_tools/layer_cmds registrations. Not a census of dynamic menus, external code or every key combination."
)
Path("docs/sdk/OPENDCC_COMMAND_MIGRATION_MATRIX_0_6B_1.json").write_text(
    json.dumps(a, ensure_ascii=False, indent=2) + "\n"
)
