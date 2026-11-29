from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    tenant: str
    query: str
    matches: list[str]
    answer: str

docs = [("support", "退款", "核对订单"), ("hr", "薪酬", "虚构人事规则")]

def search(state: State):
    matches = [text for tenant, title, text in docs
               if tenant == state["tenant"] and state["query"] in title]
    return {"matches": matches}

def answer(state: State):
    return {"answer": state["matches"][0] if state["matches"] else "资料不足"}

builder = StateGraph(State)
builder.add_node("search", search)
builder.add_node("answer", answer)
builder.add_edge(START, "search")
builder.add_edge("search", "answer")
builder.add_edge("answer", END)
graph = builder.compile()

if __name__ == "__main__":
    allowed = graph.invoke({"tenant": "support", "query": "退款"})
    denied = graph.invoke({"tenant": "support", "query": "薪酬"})
    assert allowed["answer"] == "核对订单"
    assert denied["answer"] == "资料不足" and denied["matches"] == []
    print("允许查询:", allowed["answer"])
    print("跨租户查询:", denied["answer"])
