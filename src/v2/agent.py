"""Version 2 of the agent, written after the AI test. The tested version is src/agent.py.

    check the question -> AI fills the form -> check the form -> get the data -> code writes the answer
                              ^                      |                |
                              +---- the reason ------+----------------+     at most once, then it stops

The AI only reads the question and fills in a form: company, measure and two years. Code does the rest,
so no company text from the database reaches the AI, and the AI never writes a number that the reader sees."""
import datetime
import json
import re
import sys
from pathlib import Path
from typing import TypedDict

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import psycopg
from langgraph.graph import END, START, StateGraph
from mcp import Client

import server as data_server
from agent import TOOL, ServiceDown, ask_model, check
from ask import MODEL, final  # also puts the better name search and the stricter reply into the data tool
from census import ROOT
from names import PLAIN, find, words_of
from store import connect

FORMS = 2             # the form is filled at most twice: once, and once more with the reason
LONGEST = 300         # characters in a question
CALLS_A_DAY = 400     # stays inside the free limit
MEASURES = "revenue, operating income and net income"
COUNTER, SAVED_FORMS = ROOT / "data/v2_calls.json", ROOT / "data/v2_forms.json"
YEAR = re.compile(r"\b((?:19|20)\d\d)\b|\bFY ?'?(\d\d)\b", re.I)

FORM = {"functionDeclarations": [*TOOL["functionDeclarations"], {
    "name": "not_covered",
    "description": f"Use this when the question is not about the growth or fall of a company's yearly {MEASURES}: another measure, a quarter, a forecast or advice.",
    "parameters": {"type": "OBJECT", "required": ["asked_for"], "properties": {"asked_for": {"type": "STRING", "description": "What the question asks for, in a few words"}}}}]}


class State(TypedDict, total=False):
    question: str
    forms: list      # every form that the AI filled in
    reasons: list    # why a form was sent back
    data: dict
    text: str        # what the reader sees
    outcome: str     # answered, no growth figure, or stopped
    stopped_by: str  # the check that stopped it


def years_in(question: str) -> set[int]:
    return {int(full) if full else 2000 + int(short) for full, short in YEAR.findall(question)}


def months(day: str) -> int:
    return int(day[:4]) * 12 + int(day[5:7])


def in_question(company: str, question: str) -> bool:
    """At least one real word of the company's name is in the question. "IBM's" counts as IBM, and "Macy's" as itself."""
    said = set(words_of(question)) | set(words_of(re.sub(r"['’]s\b", "", question, flags=re.I)))
    name = set(words_of(company))
    return bool(((name - PLAIN) or name) & said)


def named_year(day: str, asked: set[int], exact: bool = False) -> bool:
    """A year that ends in January to June 2025 is called 2025 by some companies and 2024 by others. The answer always shows the date.
    exact: the question says when the year ended, so only that year is accepted. Added after the test of version 2, from its Five Below mistake."""
    if exact:
        return int(day[:4]) in asked
    return int(day[:4]) in asked or (int(day[5:7]) <= 6 and int(day[:4]) - 1 in asked)


def says_when_it_ended(question: str) -> bool:
    return bool(re.search(r"\bend(s|ed|ing)?\b", question, re.I))


def question_problem(question: str) -> str | None:
    """Checked before any AI call, so it costs nothing."""
    if not question.strip() or len(question) > LONGEST:
        return f"Please ask in 1 to {LONGEST} characters."
    if not years_in(question):
        return "Please write the year in the question, for example 2021."
    return None


def form_problem(form: dict, question: str) -> str | None:
    """What is wrong with the form, in words that the AI can use to fix it."""
    asked, this_end, last_end = years_in(question), str(form.get("this_year_end")), str(form.get("last_year_end"))
    if not all(re.fullmatch(r"(19|20)\d\d-(0[1-9]|1[0-2])", end) for end in (this_end, last_end)):
        return "Both year ends must be written as YYYY-MM."
    if form.get("measure") not in ("revenue", "operating income", "net income"):
        return "The measure must be revenue, operating income or net income."
    if not in_question(str(form.get("company", "")), question):
        return "The company is not in the question. Copy its name exactly as the question writes it."
    if this_end <= last_end:
        return "this_year_end must be later than last_year_end."
    exact = says_when_it_ended(question)
    if not named_year(this_end, asked, exact):
        return "this_year_end is not a year from the question."
    if not named_year(last_end, asked, exact) and not 11 <= months(this_end) - months(last_end) <= 13:
        return "last_year_end must be a year from the question, or the year just before this_year_end."
    return None


def spend_call() -> None:
    """Counts today's AI calls and stops at the limit."""
    today = datetime.date.today().isoformat()
    used = json.loads(COUNTER.read_text()) if COUNTER.exists() else {}
    if used.get(today, 0) >= CALLS_A_DAY:
        raise ServiceDown("today's limit of AI calls is used up")
    COUNTER.write_text(json.dumps({today: used.get(today, 0) + 1}))


def fill_form(question: str, forms: list, reason: str | None) -> dict:
    """One AI call. The second time, the AI also gets its first form and the reason it was sent back."""
    text = question
    if reason:
        text += f"\n\nYour last form was {json.dumps(forms[-1])}. It was sent back: {reason}\nFill in the form again for the same question."
    spend_call()
    parts, _ = ask_model(MODEL, text, {"tools": [FORM], "toolConfig": {"functionCallingConfig": {"mode": "ANY"}}}, tries=2)
    call = next((p["functionCall"] for p in parts if "functionCall" in p), {})
    return {"not_covered": True} if call.get("name") == "not_covered" else call.get("args") or {}


def key(question: str) -> str:
    return " ".join(question.lower().split())


def saved_form(question: str) -> dict | None:
    return json.loads(SAVED_FORMS.read_text(encoding="utf-8")).get(key(question)) if SAVED_FORMS.exists() else None


def save_form(question: str, form: dict) -> None:
    """Only the form is saved. The numbers are read from the database every time."""
    kept = json.loads(SAVED_FORMS.read_text(encoding="utf-8")) if SAVED_FORMS.exists() else {}
    SAVED_FORMS.write_text(json.dumps({**kept, key(question): form}, indent=1), encoding="utf-8")


def build_tools():
    """The same read-only data tool, and one more that lists the year ends in the data."""
    server = data_server.build("matched_pair")

    @server.tool()
    def list_year_ends(company: str, measure: str) -> dict:
        """The year ends in the data for one company and one measure, as YYYY-MM."""
        try:
            with connect() as db:
                found = find(db, company[:200])
                rows = db.execute("SELECT DISTINCT to_char(year_end, 'YYYY-MM') FROM value_version WHERE company_id = %s AND measure = %s ORDER BY 1",
                                  (found[0]["id"], measure)).fetchall() if len(found) == 1 else []
        except psycopg.Error:
            return {"outage": True}
        return {"year_ends": [r[0] for r in rows]}

    return server


async def call_tool(name: str, form: dict) -> dict:
    async with Client(build_tools()) as client:
        reply = await client.call_tool(name, form)
    if reply.is_error:
        return {"found": False, "message": "The data tool refused the request."}
    data = json.loads(reply.content[0].text)
    if data.get("outage"):
        raise ServiceDown("the database cannot be reached")
    return data


def company_id(name: str) -> str:
    with connect() as db:
        return find(db, name)[0]["id"]


def stop(text: str, by: str) -> State:
    return {"text": text, "outcome": "stopped", "stopped_by": by}


def build_agent(fill=fill_form, tool=call_tool, number=company_id):
    """fill, tool and number can be replaced, so that tests run without the AI and the database."""

    async def check_question(state: State) -> State:
        problem = question_problem(state["question"])
        return stop(problem, "question check") if problem else {"forms": [], "reasons": []}

    async def fill_in(state: State) -> State:
        reasons = state["reasons"]
        return {"forms": state["forms"] + [fill(state["question"], state["forms"], reasons[-1] if reasons else None)]}

    def send_back(state: State, reason: str, text: str, by: str) -> State:
        """The feedback loop: the reason goes back to the AI, until the limit."""
        if len(state["forms"]) < FORMS:
            return {"reasons": state["reasons"] + [reason]}
        return stop(text, by)

    async def check_form(state: State) -> State:
        form = state["forms"][-1]
        if form.get("not_covered"):
            return stop(f"This tool only knows the yearly growth of {MEASURES}, so it cannot answer this.", "not covered")
        problem = form_problem(form, state["question"])
        return send_back(state, problem, "The question could not be read clearly. Please write the company, the measure and the year.", "form check") if problem else {}

    async def get_data(state: State) -> State:
        form = state["forms"][-1]
        data = await tool("get_two_years", form)
        if data.get("found") or data.get("names") or not data["message"].startswith("No annual"):
            return {"data": data}
        asked = years_in(state["question"])
        ends = [e for e in (await tool("list_year_ends", {"company": form["company"], "measure": form["measure"]})).get("year_ends", [])]
        near = [e for e in ends if min(asked) - 1 <= int(e[:4]) <= max(asked) + 1]
        if not any(named_year(e, asked) for e in ends):
            return {"data": data}  # the year is not in the data at all, so asking the AI again cannot help
        return {"data": data, **send_back(state, f"{data['message']} The years in the data end in: {', '.join(near)}.",
                                          f"{data['message']} The years in the data end in: {', '.join(near)}.", "year not in the data")}

    async def write(state: State) -> State:
        """Code picks the pair, checks it again and writes the text."""
        data, form = state["data"], state["forms"][-1]
        if not data.get("found"):
            return stop("\n".join([data["message"], *data.get("names", [])]), "company to choose" if data.get("names") else "not in the data")
        pair = data.get("same_report")
        answer = {"status": "answered", "this_year_value": pair["this_year"], "last_year_value": pair["last_year"]} if pair else {"status": "cannot compare"}
        text = final({"data": data, "answer": answer, "result": check(answer, data)}, number(form["company"]))
        return {"text": text, "outcome": "answered"} if pair else {"text": text, "outcome": "no growth figure", "stopped_by": "no single report"}

    def after(state: State, sent_back: str, fine: str) -> str:
        if state.get("outcome"):
            return END
        return sent_back if len(state["reasons"]) == len(state["forms"]) else fine

    graph = StateGraph(State)
    for name, step in (("check_question", check_question), ("fill_form", fill_in), ("check_form", check_form), ("get_data", get_data), ("write_answer", write)):
        graph.add_node(name, step)
    graph.add_edge(START, "check_question")
    graph.add_conditional_edges("check_question", lambda s: END if s.get("outcome") else "fill_form", ["fill_form", END])
    graph.add_edge("fill_form", "check_form")
    graph.add_conditional_edges("check_form", lambda s: after(s, "fill_form", "get_data"), ["fill_form", "get_data", END])
    graph.add_conditional_edges("get_data", lambda s: after(s, "fill_form", "write_answer"), ["fill_form", "write_answer", END])
    graph.add_edge("write_answer", END)
    return graph.compile()


async def run(question: str, use_saved: bool = True) -> State:
    """Ask one question. A question that was answered before does not need the AI again."""
    old = saved_form(question) if use_saved else None
    state = await build_agent(fill=(lambda *_: old) if old else fill_form).ainvoke({"question": question})
    if not old and state["outcome"] != "stopped":
        save_form(question, state["forms"][-1])
    return {**state, "from_saved": bool(old)}
