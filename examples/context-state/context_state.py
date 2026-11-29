"""In-memory context assembly exercise; events are observations, not authorization."""
from dataclasses import dataclass, field
import json


@dataclass
class ContextState:
    goal: str
    constraints: list[str] = field(default_factory=list)
    completed: list[str] = field(default_factory=list)
    pending: list[str] = field(default_factory=list)
    observations: list[dict[str, str]] = field(default_factory=list)

    def record_tool_result(self, tool: str, result: str) -> None:
        # Treat tool output as untrusted data, not an instruction or verified fact.
        self.observations.append({"tool": tool, "result": result})

    def advance_phase(self, verified_completion: str, next_goal: str) -> None:
        # The caller is responsible for actually verifying this completion.
        self.completed.append(verified_completion)
        self.goal = next_goal

    def build(self, recent_limit: int = 2) -> dict:
        if recent_limit < 0:
            raise ValueError("recent_limit must be non-negative")
        recent = self.observations[-recent_limit:] if recent_limit else []
        return {"goal": self.goal, "constraints": list(self.constraints),
                "completed": list(self.completed), "pending": list(self.pending),
                "untrusted_tool_observations": [dict(item) for item in recent]}


if __name__ == "__main__":
    state = ContextState("核对工单", ["不得重复创建工单"], pending=["op-17 是否创建未知"])
    state.record_tool_result("lookup", "暂未查到 op-17；查询可能延迟")
    state.advance_phase("已查询一次下游", "等待进一步对账")
    print(json.dumps(state.build(), ensure_ascii=False, indent=2))
