"""Strands tool definitions live in Core. No OpenHands or pxr imports."""
from strands import tool

from .protocol import Failure


def tools_for(job):
    async def call(name, fn, *args):
        job.record("tool.selected", {"name": name})
        try:
            return await fn(*args)
        except Failure as exc:
            job.record("tool.failed", {"name": name, "code": exc.code})
            return {"status": "error", "code": exc.code}

    @tool
    async def plan_desk(width: float, depth: float, height: float) -> dict:
        """Record the user's desk dimensions in metres once before delegating."""
        async def plan():
            return job.plan(width, depth, height)
        return await call("plan_desk", plan)

    @tool
    async def openhands(instructions: str) -> dict:
        """Delegate coding or regeneration. Give concise direction or corrective feedback (max 900 characters)."""
        return await call("openhands", job.code, instructions)

    @tool
    async def usd_build(case: str) -> dict:
        """Execute the current generator for one new case: desk, repeat or wide."""
        return await call("usd_build", job.usd, "usd.build", case)

    @tool
    async def usd_validate(case: str) -> dict:
        """Inspect one built case via independent pxr. Returns validation status or correction details."""
        return await call("usd_validate", job.usd, "usd.validate", case)

    enabled = job.registry.info("prop")["tools"]
    return [fn for key, fn in (("plan_desk", plan_desk), ("openhands", openhands),
            ("usd.build", usd_build), ("usd.validate", usd_validate)) if key in enabled]
