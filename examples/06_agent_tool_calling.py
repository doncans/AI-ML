"""
Agent Tool-Calling Loop
=======================
The core loop behind LLM agents: the model either answers or asks for a
tool, the program runs the tool and feeds the result back, and the loop
stops at an answer or a step limit. A small rule-based planner stands in
for the LLM so the example runs offline; swap `RulePlanner` for a real
model client that returns the same JSON shape.

Concepts covered:
- Tool registry with descriptions and argument validation
- Structured (JSON) tool calls
- Observation feedback and a step limit
- Handling unknown tools and tool errors
"""

import json
import operator
import re
from dataclasses import dataclass, field

TOOLS = {}


def tool(description):
    """Register a function as a tool the agent may call."""
    def register(func):
        TOOLS[func.__name__] = {"func": func, "description": description}
        return func
    return register


@tool("Evaluate a binary arithmetic expression like '12 * 7'.")
def calculator(expression):
    ops = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}
    left, op, right = expression.split()
    if op not in ops:
        raise ValueError(f"unsupported operator {op!r}")
    return ops[op](float(left), float(right))


@tool("Look up a ticket's status by its id, like 'OPS-42'.")
def ticket_status(ticket_id):
    tickets = {"OPS-42": "in review", "OPS-43": "done"}
    return tickets.get(ticket_id, "not found")


class RulePlanner:
    """Stand-in for an LLM: returns a JSON tool call or a final answer."""

    def next_step(self, task, history):
        if history:
            last = history[-1]
            return json.dumps({"answer": f"{task} -> {last['observation']}"})
        ticket = re.search(r"\b[A-Z]+-\d+\b", task)
        if ticket:
            return json.dumps({"tool": "ticket_status", "args": {"ticket_id": ticket.group()}})
        math = re.search(r"-?\d+(?:\.\d+)? [-+*/] -?\d+(?:\.\d+)?", task)
        if math:
            return json.dumps({"tool": "calculator", "args": {"expression": math.group()}})
        return json.dumps({"answer": "I don't have a tool for that."})


@dataclass
class Agent:
    planner: object
    max_steps: int = 5
    history: list = field(default_factory=list)

    def run(self, task):
        self.history = []
        for _ in range(self.max_steps):
            step = json.loads(self.planner.next_step(task, self.history))
            if "answer" in step:
                return step["answer"]
            name, args = step["tool"], step.get("args", {})
            if name not in TOOLS:
                observation = f"error: unknown tool {name}"
            else:
                try:
                    observation = TOOLS[name]["func"](**args)
                except Exception as exc:  # report tool errors back to the model
                    observation = f"error: {exc}"
            self.history.append({"tool": name, "args": args, "observation": observation})
        return "Stopped: step limit reached."


if __name__ == "__main__":
    agent = Agent(planner=RulePlanner())
    for task in ["Compute: 12 * 7", "What is the status of OPS-42?", "Book me a flight"]:
        print(agent.run(task))
        print("  steps:", agent.history)
