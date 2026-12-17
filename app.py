import re
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

# Skills I know (lowercase). The "keywords" list is what we scan job posts for.
MY_SKILLS = ["java", "spring boot", "rest api", "mysql", "mongodb", "angular",
             "next.js", "typescript", "docker", "python", "git"]
KEYWORDS = MY_SKILLS + ["aws", "junit", "n8n", "langgraph", "react", "kubernetes"]


# 1. STATE: the shared data every node reads and updates
class State(TypedDict):
    job_text: str
    required: list[str]
    matched: list[str]
    missing: list[str]
    score: int
    verdict: str


# 2. NODES: plain functions. Each takes the state and returns only what it changes.
def extract(state: State):
    text = state["job_text"].lower()
    required = [k for k in KEYWORDS if re.search(r"\b" + re.escape(k) + r"s?\b", text)]
    return {"required": required}


def compare(state: State):
    required = state["required"]
    matched = [k for k in required if k in MY_SKILLS]
    missing = [k for k in required if k not in MY_SKILLS]
    score = round(len(matched) / len(required) * 100) if required else 0
    return {"matched": matched, "missing": missing, "score": score}


def strong(state: State):
    return {"verdict": "Strong match: apply!"}


def weak(state: State):
    return {"verdict": "Weak match: only apply if you can learn the missing skills."}


# 3. ROUTER: decides which node runs next, based on the state
def route(state: State):
    return "strong" if state["score"] >= 70 else "weak"


# 4. EDGES: wire the nodes together
graph = StateGraph(State)
graph.add_node("extract", extract)
graph.add_node("compare", compare)
graph.add_node("strong", strong)
graph.add_node("weak", weak)

graph.add_edge(START, "extract")
graph.add_edge("extract", "compare")
graph.add_conditional_edges("compare", route, {"strong": "strong", "weak": "weak"})
graph.add_edge("strong", END)
graph.add_edge("weak", END)

app = graph.compile()

# 5. RUN IT
acme = ("Junior Java Developer at Acme Software Solutions, Makati. Requirements: Java, "
        "Spring Boot, REST APIs, MySQL, Git. Nice to have: Docker, Angular, AWS, "
        "unit testing with JUnit.")
va = ("Web Developer with AI Automation Experience. Tools: n8n, LangGraph and other "
      "automation tools. Build AI-powered automations and integrate APIs.")

for name, text in [("Acme", acme), ("VA Careers", va)]:
    result = app.invoke({"job_text": text})
    print(name, "->", result["score"], result["verdict"])
    print("  matched:", result["matched"])
    print("  missing:", result["missing"])