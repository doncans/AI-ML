"""
Prompt Templates and Output Validation
======================================
Treat prompts like code: versioned templates with required variables, and
model output that is parsed and validated before anything uses it.

Concepts covered:
- Templates with required-variable checks
- Few-shot examples
- Parsing JSON out of a model reply
- Validating fields and allowed values, with a retry hint
"""

import json
import re
from dataclasses import dataclass
from string import Template


@dataclass(frozen=True)
class PromptTemplate:
    name: str
    version: str
    text: str

    def variables(self):
        return set(re.findall(r"\$\{?(\w+)\}?", self.text))

    def render(self, **values):
        missing = self.variables() - values.keys()
        if missing:
            raise ValueError(f"missing variables: {sorted(missing)}")
        return Template(self.text).substitute(values)


CLASSIFY_TICKET = PromptTemplate(
    name="classify_ticket",
    version="1.1",
    text=(
        "Classify the support ticket. Reply with JSON only: "
        '{"category": one of $categories, "priority": "low" | "medium" | "high"}.\n\n'
        "$examples\n\nTicket: $ticket\nJSON:"
    ),
)

FEW_SHOT = [
    ("Login page returns 500 for all users", {"category": "bug", "priority": "high"}),
    ("Please add dark mode", {"category": "feature", "priority": "low"}),
]

CATEGORIES = ["bug", "feature", "question"]


def format_examples(examples):
    return "\n".join(f"Ticket: {t}\nJSON: {json.dumps(label)}" for t, label in examples)


def parse_reply(reply):
    """Pull the first JSON object out of a model reply and validate it."""
    match = re.search(r"\{.*?\}", reply, re.DOTALL)
    if not match:
        raise ValueError("no JSON object found; ask the model to reply with JSON only")
    data = json.loads(match.group())
    if data.get("category") not in CATEGORIES:
        raise ValueError(f"category must be one of {CATEGORIES}")
    if data.get("priority") not in {"low", "medium", "high"}:
        raise ValueError("priority must be low, medium or high")
    return data


if __name__ == "__main__":
    prompt = CLASSIFY_TICKET.render(
        categories=json.dumps(CATEGORIES),
        examples=format_examples(FEW_SHOT),
        ticket="Export to CSV drops the last row",
    )
    print(prompt)
    print()
    reply = 'Sure! {"category": "bug", "priority": "medium"}'
    print(parse_reply(reply))
