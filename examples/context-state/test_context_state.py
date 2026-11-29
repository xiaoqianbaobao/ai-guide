import unittest

from context_state import ContextState


class ContextStateTests(unittest.TestCase):
    def test_phase_change_preserves_unknown_and_constraints(self):
        state = ContextState("核对", ["不重复发送"], pending=["写入结果未知"])
        state.record_tool_result("lookup", "未查到")
        state.advance_phase("完成一次查询", "继续对账")
        view = state.build()
        self.assertEqual(view["goal"], "继续对账")
        self.assertEqual(view["pending"], ["写入结果未知"])
        self.assertEqual(view["constraints"], ["不重复发送"])
        self.assertEqual(view["untrusted_tool_observations"][0]["result"], "未查到")

    def test_recent_limit_does_not_erase_observations(self):
        state = ContextState("核对")
        for result in ("一", "二", "三"):
            state.record_tool_result("lookup", result)
        self.assertEqual([r["result"] for r in state.build(2)["untrusted_tool_observations"]], ["二", "三"])
        self.assertEqual(len(state.observations), 3)
        self.assertEqual(state.build(0)["untrusted_tool_observations"], [])
        with self.assertRaises(ValueError):
            state.build(-1)

    def test_build_returns_copies(self):
        state = ContextState("核对", ["约束"])
        state.record_tool_result("lookup", "原值")
        view = state.build()
        view["constraints"].clear()
        view["untrusted_tool_observations"][0]["result"] = "被修改"
        self.assertEqual(state.constraints, ["约束"])
        self.assertEqual(state.observations[0]["result"], "原值")


if __name__ == "__main__":
    unittest.main()
