import importlib.util
from pathlib import Path

import numpy as np
import pytest

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def load(name):
    spec = importlib.util.spec_from_file_location(name, EXAMPLES / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_retrieval_finds_relevant_chunk():
    rag = load("05_rag_retrieval")
    index = rag.build_index(rag.DOCUMENTS)
    hits = index.search("How fast must on-call respond to a page?")
    assert hits[0][0] == "oncall.md"
    assert "[oncall.md]" in rag.build_prompt("q", hits)


def test_retrieval_no_match_says_so():
    rag = load("05_rag_retrieval")
    index = rag.build_index(rag.DOCUMENTS)
    assert index.search("zebra giraffe") == []
    assert "No relevant documents" in rag.build_prompt("q", [])


def test_agent_uses_tools_and_stops():
    agent_mod = load("06_agent_tool_calling")
    agent = agent_mod.Agent(planner=agent_mod.RulePlanner())
    assert agent.run("Compute: 12 * 7").endswith("84.0")
    assert agent.run("Status of OPS-42?").endswith("in review")
    assert agent.run("Book me a flight") == "I don't have a tool for that."


def test_agent_reports_tool_errors():
    agent_mod = load("06_agent_tool_calling")
    agent = agent_mod.Agent(planner=agent_mod.RulePlanner())
    assert "error" in agent.run("Compute: 1 / 0")


def test_prompt_template_requires_variables():
    prompts = load("07_prompt_templates")
    with pytest.raises(ValueError):
        prompts.CLASSIFY_TICKET.render(ticket="x")


def test_parse_reply_validates():
    prompts = load("07_prompt_templates")
    assert prompts.parse_reply('ok {"category": "bug", "priority": "high"}')["priority"] == "high"
    with pytest.raises(ValueError):
        prompts.parse_reply('{"category": "spam", "priority": "high"}')


def test_logistic_regression_learns():
    lr = load("08_logistic_regression_numpy")
    X, y = lr.make_data()
    model = lr.LogisticRegression().fit(X[:320], y[:320])
    assert model.losses[-1] < model.losses[0]
    assert lr.metrics(y[320:], model.predict(X[320:]))["accuracy"] > 0.85
    assert np.all((model.predict_proba(X) >= 0) & (model.predict_proba(X) <= 1))
