"""Offline integration test of four unmodified upstream prompt modules."""
from joint_agent.prompts.library import load_prompt
from joint_agent.prompts.matching import lookup_robot_id
from joint_agent.prompts.rendering import (
    render_analysis_system_prompt, render_segment_inference_system_prompt,
)
from joint_agent.prompts.schema import RobotPromptEntry
from pydantic import ValidationError

for query, expected in (("UR-10e", "ur10e"), ("书桌", None), ("帮我分析 UR10e 的关节", "ur10e"), ("analyze UR10e joints", None), ("不要用 UR10e", "ur10e")):
    found = lookup_robot_id(asset_subtype=query)
    print(repr(query), "=>", found)
    assert found == expected
entry = load_prompt("ur10e")
for render in (render_analysis_system_prompt, render_segment_inference_system_prompt):
    result = render("BASE", entry)
    assert result.startswith("BASE") and all(name in result for name in entry.component_names)
    print(render.__name__, len(result), "chars", len(entry.component_names), "names")
try:
    RobotPromptEntry.model_validate(entry.model_dump() | {"visual_cues": {}})
except ValidationError:
    print("missing cues rejected")
else:
    raise AssertionError("missing cues accepted")
