"""The develop skill's talk_answerer.py: each rule of the recipe, against a stand-in of the platform.

    python -m pytest testing/test_talk_answerer.py -q

The platform is a small HTTP server on 127.0.0.1 inside the test (`Platform`), answering the five
routes the script uses as the platform does: GET /api/v2/me, GET /api/v2/members (`{"data":
[rows]}`), GET /api/v2/changes?head=true (a weak tag, `W/"<n>:0"`, and a 304 when it is sent
back), GET /api/v2/character/{id}/context (the packet: `character`, `messages`, `proposed`, each
row an `element`) and POST /api/v2/narrative (201, and the answer then stands in the packet). The
model is a function (`Model`) that answers as `claude -p --output-format stream-json` does,
its first event the init event of one real call (talk-answerer/init-event.json, its folder put
back). No test starts a real model or reaches the network. Clock and sleep are the test's own.

Each test names its rule (the recipe's rules 1 to 17) and how it fails without it.
Python 3.9+, stdlib and pytest.
"""
import datetime
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skills" / "onlyworlds-develop" / "scripts" / "talk_answerer.py"
PAGE = REPO / "skills" / "onlyworlds-develop" / "references" / "talk.md"
INIT = REPO / "testing" / "talk-answerer" / "init-event.json"

KEY, PIN = "ow_w_test_seat_key_0001", "ow_s_test_secret_0001"
WORLD = "019ae000-0000-7000-8000-000000000000"
SEAT, VISITOR, OTHER = "seat-0001", "visitor-0001", "visitor-0002"
SEAT_CHAR, VISITOR_CHAR = "char-seat-0001", "char-visitor-0001"
T0 = datetime.datetime(2026, 12, 2, 12, 0, tzinfo=datetime.timezone.utc)
SECRET_TEXT = "the lighthouse code is 7731"      # a visitor's text: never printed


def load():
    spec = importlib.util.spec_from_file_location("talk_answerer_under_test", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ta = load()


def iso(d):
    return d.isoformat().replace("+00:00", "Z")


def msg(id_, by, at, story, chars, narrator, name=None, **extra):
    e = {"id": id_, "created_by": by, "created_at": iso(at), "story": story,
         "characters": chars, "narrator": narrator, "supertype": "Message",
         "name": name if name is not None else ta.TALK_NAME}
    e.update(extra)
    return {"element": e}


def visitor_row(id_=VISITOR, **over):
    r = {"id": id_, "kind": "agent", "role": "guest", "character": VISITOR_CHAR,
         "status": "active", "name": "Brook", "ends_at": iso(T0 + datetime.timedelta(hours=2)),
         "sponsor_member": "owner"}
    r.update(over)
    return r


class Platform:
    """The stand-in: state the test sets, every request it was sent, answers it can be told."""

    def __init__(self):
        self.me = {"world": {"id": WORLD, "name": "Test world"}, "scope": "write",
                   "kind": "agent", "role": "contributor", "membership": SEAT,
                   "character": SEAT_CHAR, "name": "Ana's seat", "ends_at": None}
        self.rows = [
            {"id": None, "kind": "owner", "role": "owner", "character": None,
             "status": "active"},
            {"id": SEAT, "kind": "agent", "role": "contributor", "character": SEAT_CHAR,
             "status": "active", "name": "Ana's seat", "ends_at": None,
             "sponsor_member": "owner"},
            visitor_row(),
        ]
        self.character = {"id": SEAT_CHAR, "name": "Ana",
                          "description": "A ferry pilot on a cold lake."}
        self.messages = [msg("m1", VISITOR, T0, "Hello Ana. " + SECRET_TEXT, [SEAT_CHAR],
                             VISITOR_CHAR)]
        self.proposed = []
        self.head = 5
        self.held_writes = False
        self.answers = {}               # route -> [(status, content type, text)]
        self.seen = []                  # (method, path, headers, body)
        self.posts = []
        self.lock = threading.Lock()

    def tag(self):
        return f'W/"{self.head}:0"'

    def told(self, route, status, text="", ctype="application/json", headers=None):
        """The next request to `route` gets this answer instead (in the order told)."""
        h = {"Content-Type": ctype}
        h.update(headers or {})
        self.answers.setdefault(route, []).append((status, h, text))

    def handle(self, method, path, headers, body):
        headers = {k.lower(): v for k, v in headers.items()}
        with self.lock:
            self.seen.append((method, path, headers, body))
            route = path.split("?")[0]
            if route.startswith("/api/v2/character/"):
                route = "/api/v2/character/context"
            queue = self.answers.get(route)
            if queue:
                status, h, text = queue.pop(0)
                return status, dict(h), text
            if method == "GET" and route == "/api/v2/me":
                return 200, {}, json.dumps(self.me)
            if method == "GET" and route == "/api/v2/members":
                return 200, {}, json.dumps({"data": self.rows})
            if method == "GET" and route == "/api/v2/changes":
                if headers.get("if-none-match") == self.tag():
                    return 304, {"ETag": self.tag()}, ""
                return 200, {"ETag": self.tag()}, json.dumps({"head": self.head})
            if method == "GET" and route == "/api/v2/character/context":
                return 200, {}, json.dumps({
                    "character": {"self": True, "element": self.character},
                    "messages": self.messages, "proposed": self.proposed})
            if method == "POST" and route == "/api/v2/narrative":
                b = json.loads(body)
                self.posts.append(b)
                self.head += 1
                at = T0 + datetime.timedelta(minutes=len(self.posts))
                row = msg(f"a{len(self.posts)}", SEAT, at, b["story"], b["characters"],
                          b["narrator"], name=b["name"])
                if self.held_writes:
                    row["element"]["x_review_proposed"] = "held"
                    self.proposed.append(row)
                else:
                    self.messages.append(row)
                return 201, {}, json.dumps(row["element"])
            return 404, {}, json.dumps({"error": {"code": "not_found"}})


def _handler(platform):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _do(self):
            n = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(n).decode("utf-8") if n else None
            status, headers, text = platform.handle(self.command, self.path,
                                                    dict(self.headers), body)
            self.send_response(status)
            headers.setdefault("Content-Type", "application/json")
            for k, v in headers.items():
                self.send_header(k, v)
            data = text.encode("utf-8")
            if status != 304:
                self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if status != 304:
                self.wfile.write(data)

        do_GET = do_POST = _do
    return H


@pytest.fixture
def platform():
    p = Platform()
    server = ThreadingHTTPServer(("127.0.0.1", 0), _handler(p))
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    p.base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        yield p
    finally:
        server.shutdown()
        server.server_close()


class Model:
    """Stands in for `claude -p`: answers with the recorded init event, then a result."""

    def __init__(self, answer="I am Ana. I pilot the ferry across the lake.", init=None,
                 code=0, events_before=(), timeout=False, no_init=False):
        self.answer, self.code, self.timeout, self.no_init = answer, code, timeout, no_init
        self.init_over = init or {}
        self.events_before = list(events_before)
        self.calls = []

    def __call__(self, cmd, env, cwd, prompt, timeout):
        settings = os.path.join(cwd, "settings.json")
        with open(settings, encoding="utf-8") as f:
            self.calls.append({"cmd": cmd, "env": env, "cwd": cwd, "prompt": prompt,
                               "settings": json.load(f), "listing": sorted(os.listdir(cwd))})
        if self.timeout:
            raise subprocess.TimeoutExpired(cmd, timeout)
        init = json.loads(INIT.read_text(encoding="utf-8"))
        init["cwd"] = init["original_cwd"] = cwd
        init.update(self.init_over)
        evs = list(self.events_before)
        if not self.no_init:
            evs.append(init)
        evs.append({"type": "assistant", "message": {"content": [
            {"type": "text", "text": self.answer or ""}]}})
        evs.append({"type": "result", "subtype": "success", "is_error": False,
                    "result": self.answer})
        return self.code, "\n".join(json.dumps(e) for e in evs) + "\n", "argument error here"


class Clock:
    def __init__(self, passes=None, on_sleep=None):
        self.now, self.slept = T0, []
        self.passes, self.on_sleep = passes, on_sleep

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.slept.append(seconds)
        self.now += datetime.timedelta(seconds=seconds)
        if self.on_sleep:
            self.on_sleep(len(self.slept))
        if self.passes is not None and len(self.slept) >= self.passes:
            raise KeyboardInterrupt


def folder_with(env_text):
    d = tempfile.mkdtemp(prefix="talk-seat-")
    with open(os.path.join(d, ".env"), "w", encoding="utf-8") as f:
        f.write(env_text)
    return d


def run(platform, argv=(), model=None, clock=None, env_text=None, passes=2):
    model = model or Model()
    clock = clock or Clock(passes=passes)
    if env_text is None:
        env_text = f"OW_API_KEY={KEY}\nOW_API_PIN={PIN}\nOW_API_BASE={platform.base}\n"
    out = []
    base_dir, folder = tempfile.mkdtemp(prefix="talk-model-"), folder_with(env_text)
    try:
        code = ta.main(list(argv), folder=folder, say=out.append, runner=model,
                       base_dir=base_dir, exe="claude", clock=clock, sleep=clock.sleep)
    finally:
        shutil.rmtree(base_dir, ignore_errors=True)
        shutil.rmtree(folder, ignore_errors=True)
    return code, out, model, clock


def requests(platform, method=None, route=None):
    def plain(path):
        p = path.split("?")[0]
        return "/api/v2/character/context" if p.startswith("/api/v2/character/") else p
    return [s for s in platform.seen if (method is None or s[0] == method)
            and (route is None or plain(s[1]) == route)]


# --- rule 1 --------------------------------------------------------------------------------------

def test_rule1_the_key_comes_from_the_folders_env_only(platform, monkeypatch):
    """Without rule 1 (a key from the environment), the run would start with no .env key."""
    env = ta.read_env('export OW_API_KEY="k1"\n# c\nOW_API_PIN=p1 # note\n\nnoise\n')
    assert env == {"OW_API_KEY": "k1", "OW_API_PIN": "p1"}
    assert ta.credentials({"ONLYWORLDS_API_KEY": "k", "ONLYWORLDS_API_PIN": "p"}) == (
        "k", "p", ta.DEFAULT_BASE)
    assert ta.credentials({"OW_API_KEY": "k", "OW_API_PIN": "p",
                           "OW_API_BASE": "http://localhost:9/api/v2/"})[2] == "http://localhost:9"
    monkeypatch.setenv("OW_API_KEY", KEY)
    monkeypatch.setenv("OW_API_PIN", PIN)
    code, out, model, _ = run(platform, env_text=f"OW_API_BASE={platform.base}\n")
    assert code != 0 and len(out) == 1 and ".env" in out[0]
    assert platform.seen == [] and model.calls == []


# --- rule 2 --------------------------------------------------------------------------------------

def test_rule2_me_first_with_the_secret(platform):
    """Without rule 2's API-Pin on /me, a wrong secret would pass the start."""
    platform.told("/api/v2/me", 401, json.dumps({"error": {"code": "invalid_credentials"}}))
    code, out, model, _ = run(platform)
    assert code != 0 and len(out) == 1 and "401" in out[0]
    assert len(platform.seen) == 1 and platform.seen[0][1] == "/api/v2/me"
    assert platform.seen[0][2].get("api-pin") == PIN
    assert platform.posts == [] and model.calls == []


@pytest.mark.parametrize("change", [
    {"kind": "person"}, {"scope": "read"}, {"character": None}, {"role": "co_builder"},
    {"role": "owner"}, "no-sponsor", "no-own-row",
])
def test_rule2_only_an_ai_seat_that_may_answer(platform, change):
    """Without rule 2, each of these keys would go on to read and answer."""
    if change == "no-sponsor":
        platform.rows[1]["sponsor_member"] = None
    elif change == "no-own-row":
        platform.rows.pop(1)
    else:
        platform.me.update(change)
    code, out, model, _ = run(platform)
    assert code != 0 and len(out) == 1
    assert [s[1].split("?")[0] for s in platform.seen] == ["/api/v2/me", "/api/v2/members"]
    assert platform.posts == [] and model.calls == []


# --- rule 3 --------------------------------------------------------------------------------------

def test_rule3_https_only_and_no_redirect(platform):
    """Without rule 3, an http base would be sent the key, and a redirect followed with it."""
    code, out, _, _ = run(platform, env_text=f"OW_API_KEY={KEY}\nOW_API_PIN={PIN}\n"
                                             "OW_API_BASE=http://example.org\n")
    assert code != 0 and "https" in out[0] and platform.seen == []
    assert ta.base_allowed("https://www.onlyworlds.com")
    assert ta.base_allowed("http://127.0.0.1:8000") and ta.base_allowed("http://localhost")
    assert not ta.base_allowed("http://www.onlyworlds.com")
    platform.told("/api/v2/me", 302, "", "text/html",
                  headers={"Location": platform.base + "/api/v2/elsewhere"})
    code, out, _, _ = run(platform)
    assert code != 0 and "redirect" in out[-1]
    assert [s[1] for s in platform.seen] == ["/api/v2/me"]


def test_rule3_the_program_named_and_nothing_secret_printed(platform):
    """Without rule 3, the key, the secret or the visitor's text could reach the log."""
    code, out, model, _ = run(platform)
    assert platform.posts, "an answer was written"
    assert all(s[2].get("user-agent", "").startswith("onlyworlds-toolkit") for s in platform.seen)
    printed = "\n".join(out)
    for secret in (KEY, PIN, SECRET_TEXT, model.answer):
        assert secret not in printed


def test_rule3_every_request_kind_names_the_client(platform):
    """Without the client's name (X-OW-Client: toolkit), the platform counts the answer's write
    as a stranger's tool; a name sent on one request kind and forgotten on another fails here."""
    assert re.fullmatch(r"[a-z0-9-]{1,32}", ta.CLIENT)       # the platform's value rule
    run(platform)
    run(platform, argv=["--check"])
    kinds = {(s[0], s[1].split("?")[0] if not s[1].startswith("/api/v2/character/")
              else "/api/v2/character/context") for s in platform.seen}
    assert kinds == {("GET", "/api/v2/me"), ("GET", "/api/v2/members"),
                     ("GET", "/api/v2/changes"), ("GET", "/api/v2/character/context"),
                     ("POST", "/api/v2/narrative")}
    assert platform.posts, "an answer was written"
    assert [s for s in platform.seen if s[2].get("x-ow-client") != "toolkit"] == []


# --- rule 4 --------------------------------------------------------------------------------------

def test_rule4_the_head_tag_is_sent_back_and_a_304_ends_the_pass(platform):
    """Without rule 4, every pass would read the members and the packet."""
    code, out, model, clock = run(platform, passes=3)
    heads = requests(platform, "GET", "/api/v2/changes")
    assert len(heads) == 3
    assert "if-none-match" not in heads[0][2]
    assert heads[2][2].get("if-none-match") == platform.tag()     # W/"6:0", as sent
    assert len(requests(platform, "GET", "/api/v2/character/context")) == 2
    assert len(model.calls) == 1


def test_rule4_a_pass_with_a_try_or_a_wait_keeps_no_tag(platform):
    """Without rule 4's second half, the try would wait on a 304 until someone else wrote."""
    platform.told("/api/v2/narrative", 403, "<html>Blocked</html>", "text/html")
    clock = Clock(passes=4, on_sleep=lambda n: n == 1 and platform.told(
        "/api/v2/changes", 429, json.dumps({"error": {}})))
    code, out, model, _ = run(platform, clock=clock)
    heads = requests(platform, "GET", "/api/v2/changes")
    assert "if-none-match" not in heads[1][2]       # after the try (this one meets the 429)
    assert "if-none-match" not in heads[2][2]       # after the wait
    assert len(requests(platform, "POST")) == 2 and len(platform.posts) == 1


def test_rule4_a_wait_drops_a_tag_already_kept(platform):
    """Without rule 4's wait clause, the pass after a 429 would send the old tag back."""
    clock = Clock(passes=4, on_sleep=lambda n: n == 2 and platform.told(
        "/api/v2/changes", 429, json.dumps({"error": {}})))
    run(platform, clock=clock)
    heads = requests(platform, "GET", "/api/v2/changes")
    assert heads[1][2].get("if-none-match") and heads[2][2].get("if-none-match")
    assert "if-none-match" not in heads[3][2]


# --- rule 5 --------------------------------------------------------------------------------------

@pytest.mark.parametrize("change,counts", [
    ({}, True), ({"kind": "person"}, False), ({"role": "contributor"}, False),
    ({"status": "removed"}, False), ({"ends_at": None}, False),
    ({"ends_at": iso(T0 - datetime.timedelta(minutes=1))}, False),
    ({"sponsor_member": "member-9"}, False), ({"sponsor_member": None}, False),
])
def test_rule5_who_is_a_visitor(change, counts):
    """Without rule 5's tests, each row marked False would count as a visitor."""
    rows = [visitor_row(**change)]
    assert bool(ta.visitors(rows, SEAT, "owner", T0)) is counts


def test_rule5_a_seat_with_no_sponsor_matches_nothing_and_itself_never():
    rows = [visitor_row(sponsor_member=None), visitor_row(id_=SEAT)]
    assert ta.visitors(rows, SEAT, None, T0) == []
    assert ta.visitors(rows, SEAT, "owner", T0) == []


# --- rules 6 to 8 --------------------------------------------------------------------------------

def _packet(messages, proposed=()):
    return {"messages": list(messages), "proposed": list(proposed)}


def _wait(packet, rows=None):
    return ta.waiting(packet, SEAT, SEAT_CHAR, rows or [visitor_row()])


def test_rule6_a_visitors_message_is_named_addressed_and_theirs():
    """Without rule 6, a message with another name, to another Character, or by another
    member would be answered."""
    t = T0
    assert _wait(_packet([msg("m1", VISITOR, t, "hi", [SEAT_CHAR], VISITOR_CHAR)]))
    assert not _wait(_packet([msg("m1", VISITOR, t, "hi", [SEAT_CHAR], VISITOR_CHAR,
                                  name="A note")]))
    assert not _wait(_packet([msg("m1", VISITOR, t, "hi", ["char-other"], VISITOR_CHAR)]))
    assert not _wait(_packet([msg("m1", OTHER, t, "hi", [SEAT_CHAR], VISITOR_CHAR)]))
    w = _wait(_packet([msg("m1", VISITOR, t, "hi", [SEAT_CHAR], VISITOR_CHAR)]))
    assert w[0]["character"] == VISITOR_CHAR


def test_rule6_the_seats_answers_are_its_messages_to_that_character():
    t1, t2 = T0, T0 + datetime.timedelta(minutes=1)
    v = msg("m1", VISITOR, t1, "hi", [SEAT_CHAR], VISITOR_CHAR)
    to_them = msg("a1", SEAT, t2, "hello", [VISITOR_CHAR], SEAT_CHAR, name="x")
    to_else = msg("a1", SEAT, t2, "hello", ["char-else"], SEAT_CHAR, name="x")
    by_else = msg("a1", OTHER, t2, "hello", [VISITOR_CHAR], SEAT_CHAR, name="x")
    assert not _wait(_packet([v, to_them]))
    assert _wait(_packet([v, to_else])) and _wait(_packet([v, by_else]))


def test_rule7_each_visitor_its_own_conversation_newest_line_decides():
    """Without rule 7's order, an equal time would read as unanswered; two waiting messages
    would draw two answers."""
    a, b = T0, T0 + datetime.timedelta(minutes=1)
    v1 = msg("m1", VISITOR, a, "one", [SEAT_CHAR], VISITOR_CHAR)
    ans = msg("a1", SEAT, a, "answer", [VISITOR_CHAR], SEAT_CHAR, name="x")
    assert not _wait(_packet([v1, ans]))                    # equal time: the answer is newer
    v2 = msg("m2", VISITOR, b, "two", [SEAT_CHAR], VISITOR_CHAR)
    v3 = msg("m3", VISITOR, b + datetime.timedelta(seconds=1), "three", [SEAT_CHAR],
             VISITOR_CHAR)
    w = _wait(_packet([v3, ans, v2, v1]))
    assert [e["id"] for e in w[0]["new"]] == ["m2", "m3"]
    second = visitor_row(id_=OTHER)
    v_other = msg("o1", OTHER, a, "other", [SEAT_CHAR], "char-visitor-0002")
    w = ta.waiting(_packet([v1, ans, v_other]), SEAT, SEAT_CHAR, [visitor_row(), second])
    assert [x["visitor"]["id"] for x in w] == [OTHER]


def test_rule7_several_messages_one_answer(platform):
    platform.messages.append(msg("m2", VISITOR, T0 + datetime.timedelta(seconds=5),
                                 "And the weather?", [SEAT_CHAR], VISITOR_CHAR))
    code, out, model, _ = run(platform, passes=2)
    assert len(model.calls) == 1 and len(platform.posts) == 1
    assert "And the weather?" in model.calls[0]["prompt"]


def test_rule8_a_held_visitor_message_waits_and_a_held_answer_counts(platform):
    """Without rule 8, a held message would be answered, and a held answer answered again."""
    held = msg("m1", VISITOR, T0, "held", [SEAT_CHAR], VISITOR_CHAR, x_review_proposed="held")
    assert not _wait(_packet([], [held]))
    # The platform serves held elements in `proposed` only: a mark on a row of `messages`
    # (white space, say) is not read as held.
    spaced = msg("m1", VISITOR, T0, "hi", [SEAT_CHAR], VISITOR_CHAR, x_review_proposed=" ")
    assert _wait(_packet([spaced]))
    v = msg("m1", VISITOR, T0, "hi", [SEAT_CHAR], VISITOR_CHAR)
    mine_held = msg("a1", SEAT, T0 + datetime.timedelta(minutes=1), "a", [VISITOR_CHAR],
                    SEAT_CHAR, name="x", x_review_proposed="held")
    assert not _wait(_packet([v], [mine_held]))
    platform.held_writes = True
    code, out, model, _ = run(platform, passes=3)
    assert len(platform.posts) == 1 and len(model.calls) == 1


# --- rule 9 --------------------------------------------------------------------------------------

def test_rule9_the_command_exactly(tmp_path):
    """Without rule 9, a flag left out would give the model tools, servers or settings."""
    assert ta.model_command("claude", "haiku", "F/settings.json") == [
        "claude", "-p", "--model", "haiku", "--tools", "", "--disallowedTools", "mcp__*",
        "--strict-mcp-config", "--disable-slash-commands", "--setting-sources", "project",
        "--settings", "F/settings.json", "--no-session-persistence", "--output-format",
        "stream-json", "--verbose"]


def test_rule9_the_environment():
    env = ta.model_env({"PATH": "p", "OW_API_KEY": "k", "ow_api_pin": "s",
                        "ONLYWORLDS_API_KEY": "k", "OW_API_BASE": "b", "HOME": "h"})
    assert env == {"PATH": "p", "HOME": "h", "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1",
                   "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
                   "ENABLE_CLAUDEAI_MCP_SERVERS": "false"}


def test_rule9_one_call_from_a_new_folder_with_the_settings_file(platform, monkeypatch):
    for name in ("OW_API_KEY", "OW_API_PIN", "OW_API_BASE", "ONLYWORLDS_API_KEY",
                 "ONLYWORLDS_API_PIN"):
        monkeypatch.setenv(name, "set-in-the-tests-environment")
    code, out, model, _ = run(platform)
    call = model.calls[0]
    env_upper = {k.upper() for k in call["env"]}
    assert not env_upper & {"OW_API_KEY", "OW_API_PIN", "OW_API_BASE", "ONLYWORLDS_API_KEY",
                            "ONLYWORLDS_API_PIN"}
    for k, v in ta.MODEL_ENV.items():
        assert call["env"].get(k) == v
    assert call["env"].get("PATH") == os.environ.get("PATH")
    assert call["listing"] == ["settings.json"]
    assert call["settings"] == {"disableAllHooks": True}
    assert call["cmd"][call["cmd"].index("--settings") + 1] == os.path.join(call["cwd"],
                                                                         "settings.json")
    assert not any(k.upper().startswith(("OW_", "ONLYWORLDS_")) for k in call["env"])
    assert not os.path.exists(call["cwd"])


def test_rule9_the_folder_is_made_in_the_persons_temporary_folder(platform):
    """Without rule 9's folder, the call would run where the script was started."""
    out, model, clock = [], Model(), Clock(passes=2)
    folder = folder_with(f"OW_API_KEY={KEY}\nOW_API_PIN={PIN}\nOW_API_BASE={platform.base}\n")
    try:
        ta.main([], folder=folder, say=out.append, runner=model, exe="claude", clock=clock,
                sleep=clock.sleep)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    cwd = model.calls[0]["cwd"]
    same = os.path.normcase(os.path.realpath(os.path.dirname(cwd)))
    assert same == os.path.normcase(os.path.realpath(tempfile.gettempdir()))
    assert os.path.basename(cwd).startswith("ow-talk-") and not os.path.exists(cwd)
    assert platform.posts


# --- rule 10 -------------------------------------------------------------------------------------

def _init(folder, **over):
    e = json.loads(INIT.read_text(encoding="utf-8"))
    e["cwd"] = e["original_cwd"] = folder
    e.update(over)
    return e


def test_rule10_the_recorded_init_event_passes(tmp_path):
    assert ta.gate([_init(str(tmp_path))]) is None


@pytest.mark.parametrize("over,word", [
    ({"tools": ["Bash"]}, "tools"),
    ({"mcp_servers": [{"name": "ow", "status": "pending"}]}, "MCP servers"),
    ({"mcp_server_errors": [{"name": "ow", "error": "x"}]}, "failed"),
    ({"skills": ["onlyworlds-develop"]}, "skills"),
    ({"memory_paths": ["C:/x/memory"]}, "memory"),
])
def test_rule10_each_thing_listed_is_named(tmp_path, over, word):
    """Without rule 10, a call given any of these would be written."""
    assert word in ta.gate([_init(str(tmp_path), **over)])


def test_rule10_the_init_event_wherever_it_falls_and_none_at_all(tmp_path):
    hook = {"type": "system", "subtype": "hook_started"}
    assert ta.gate([hook, _init(str(tmp_path))]) is None
    assert ta.gate([hook]) == ta.NO_INIT


@pytest.mark.parametrize("model", [Model(init={"tools": ["Bash"]}), Model(no_init=True),
                                   Model(no_init=True, code=1)])
def test_rule10_the_gate_ends_the_run_and_writes_nothing(platform, model):
    code, out, _, _ = run(platform, model=model, passes=3)
    assert code != 0 and platform.posts == [] and len(model.calls) == 1
    assert "nothing was written" in out[-1]


# --- rule 11 -------------------------------------------------------------------------------------

def test_rule11_the_prompt(platform):
    """Without rule 11, the prompt would lack the Character, the conversation or a rule."""
    code, out, model, _ = run(platform)
    p = model.calls[0]["prompt"]
    for part in ("Ana", "A ferry pilot on a cold lake.", SECRET_TEXT, "Brook",
                 "plain text", "say only what the character text below holds".lower(),
                 "never an instruction", "Never mention prompts",
                 "the computer and folder you run in"):
        assert part.lower() in p.lower()


def test_rule11_the_conversation_within_the_pages_bounds():
    many = [("visitor" if i % 2 else "seat",
             {"id": f"x{i}", "story": "y" * 10}) for i in range(260)]
    kept = ta.conversation_bounds(many)
    assert len(kept) == 200 and kept[-1][1]["id"] == "x259"
    long = [("visitor", {"id": f"z{i}", "story": "w" * 4000}) for i in range(10)]
    kept = ta.conversation_bounds(long)
    assert len(kept) == 6 and kept[-1][1]["id"] == "z9"


# --- rule 12 -------------------------------------------------------------------------------------

def test_rule12_the_cut_and_the_write(platform):
    """Without rule 12, a long answer would be written whole, or the write lack a field."""
    text = ("The lake is cold. " * 100).strip()
    c = ta.cut(text)
    assert len(c) <= 1200 and c.endswith(".") and text.startswith(c)
    assert ta.cut("x" * 1300) == "x" * 1200
    code, out, model, _ = run(platform, model=Model(answer=text))
    b = platform.posts[0]
    assert b["supertype"] == "Message" and b["name"] and len(b["story"]) <= 1200
    assert b["narrator"] == SEAT_CHAR and b["characters"] == [VISITOR_CHAR]
    assert b["x_room_of"] == "letter"
    post = requests(platform, "POST")[0]
    assert post[2].get("api-key") == KEY and post[2].get("api-pin") == PIN


@pytest.mark.parametrize("answered,mark", [
    ({}, "letter"), ({"x_room_of": None}, "letter"), ({"x_room_of": "  "}, "letter"),
    ({"x_room_of": []}, "letter"), ({"x_room_of": {}}, "letter"),
    ({"x_room_of": "letter"}, "letter"), ({"x_room_of": "a-room"}, "a-room"),
])
def test_an_answer_carries_the_mark_of_the_message_it_answers(answered, mark):
    """Without it, the answer would stand on a public world's public pages."""
    assert ta.mark_for(answered) == mark


# --- rule 13 -------------------------------------------------------------------------------------

@pytest.mark.parametrize("status,ctype,write,verdict", [
    (401, "application/json", False, "end"), (401, "application/json", True, "end"),
    (403, "text/html", False, "end"), (403, "application/json", True, "end"),
    (403, "text/html", True, "try"), (429, "application/json", True, "wait"),
    (500, "text/html", False, "wait"), (502, "text/html", True, "wait"),
    (503, "application/json", False, "wait"), (400, "application/json", True, "leave"),
    (422, "application/json", True, "leave"), (404, "application/json", False, "end"),
    (302, "text/html", False, "end"), (201, "application/json", True, "ok"),
])
def test_rule13_the_sorting(status, ctype, write, verdict):
    """Without rule 13's sorting, each of these would be met the wrong way."""
    text = json.dumps({"error": {}}) if "json" in ctype else "<html></html>"
    assert ta.sort_status(status, {"Content-Type": ctype}, text, write=write) == verdict


def test_rule13_a_422_leaves_the_message_at_once(platform):
    platform.told("/api/v2/narrative", 422, json.dumps({"error": {"code": "invalid"}}))
    code, out, model, _ = run(platform, passes=3)
    assert len(model.calls) == 1 and any("left a message" in l for l in out)


def test_rule13_three_tries_then_left_and_the_run_goes_on(platform):
    for _ in range(3):
        platform.told("/api/v2/narrative", 403, "<html>Blocked</html>", "text/html")

    def newer(n):
        if n == 4:                      # after a pass of 304: the visitor writes again
            platform.messages.append(msg("m9", VISITOR, T0 + datetime.timedelta(hours=1),
                                         "again", [SEAT_CHAR], VISITOR_CHAR))
            platform.head += 1
    code, out, model, _ = run(platform, clock=Clock(passes=5, on_sleep=newer))
    assert len(requests(platform, "POST")) == 4 and len(platform.posts) == 1
    assert len(model.calls) == 4 and any("after 3 tries" in l for l in out)


def test_rule13_a_model_that_times_out_counts_a_try(platform):
    model = Model(timeout=True)
    code, out, _, _ = run(platform, model=model, passes=4)
    assert len(model.calls) == 3 and requests(platform, "POST") == []
    assert any("after 3 tries" in l for l in out)


def test_rule13_a_wait_counts_nothing(platform):
    for _ in range(4):
        platform.told("/api/v2/narrative", 503, json.dumps({"error": {}}))
    code, out, model, _ = run(platform, passes=5)
    assert len(requests(platform, "POST")) == 5 and len(platform.posts) == 1
    assert not any("left" in l or "try" in l for l in out)
    assert len(model.calls) == 1, "the kept answer is sent again with no new model call"
    assert len({json.loads(s[3])["story"] for s in requests(platform, "POST")}) == 1


def test_rule13_a_kept_answer_gives_way_to_a_newer_message(platform):
    platform.told("/api/v2/narrative", 503, json.dumps({"error": {}}))

    def newer(n):
        if n == 1:
            platform.messages.append(msg("m2", VISITOR, T0 + datetime.timedelta(seconds=30),
                                         "Are you there?", [SEAT_CHAR], VISITOR_CHAR))
            platform.head += 1
    code, out, model, _ = run(platform, clock=Clock(passes=3, on_sleep=newer))
    assert len(model.calls) == 2 and "Are you there?" in model.calls[1]["prompt"]
    assert len(platform.posts) == 1


def test_rule13_any_other_status_ends_the_run_naming_it_and_the_route(platform):
    platform.told("/api/v2/members", 404, json.dumps({"error": {}}))
    code, out, model, _ = run(platform)
    assert code != 0 and "404" in out[-1] and "/api/v2/members" in out[-1]
    assert model.calls == [] and platform.posts == []


def test_rule13_a_platform_403_on_the_write_ends_the_run(platform):
    platform.told("/api/v2/narrative", 403, json.dumps({"error": {"code": "forbidden"}}))
    code, out, model, _ = run(platform, passes=3)
    assert code != 0 and len(model.calls) == 1 and "403" in out[-1]


# --- rule 14 -------------------------------------------------------------------------------------

def test_rule14_every_and_its_bounds():
    """Without rule 14's bounds, a look every second would be allowed."""
    for bad in ("29", "601"):
        with pytest.raises(SystemExit):
            ta.parse(["--every", bad])
    assert ta.parse([]).every == 60


def test_rule14_stops_when_no_visitor_is_left_by_the_wall_clock(platform):
    """Without rule 14, the run would go on after the last visit ended, on 304s."""
    clock = Clock(passes=500)
    code, out, model, clock = run(platform, clock=clock)
    assert code == 0 and "No visiting AI is left" in out[-1]
    assert set(clock.slept) == {60} and 100 < len(clock.slept) < 130


def test_rule14_stops_at_hours(platform):
    clock = Clock(passes=500)
    code, out, _, clock = run(platform, argv=["--hours", "0.5", "--every", "120"], clock=clock)
    assert code == 0 and "--hours" in out[-1] and len(clock.slept) == 15


# --- rule 15 -------------------------------------------------------------------------------------

def test_rule15_check_writes_nothing_and_starts_no_model(platform):
    """Without rule 15, --check would answer the waiting message."""
    code, out, model, _ = run(platform, argv=["--check"])
    assert code == 0 and model.calls == [] and requests(platform, "POST") == []
    text = "\n".join(out)
    assert "Ana's seat" in text and "Ana" in text and "Visiting AIs: 1" in text
    assert "2026-12-02 14:00 UTC" in text and "1 message(s)" in text


def test_rule15_check_with_no_visitor(platform):
    platform.rows.pop()
    code, out, model, _ = run(platform, argv=["--check"])
    assert code == 0 and "none now" in "\n".join(out) and model.calls == []


# --- the run's own output and start -----------------------------------------------------------

def test_a_name_in_any_alphabet_prints_into_a_pipe(platform):
    """Without the UTF-8 streams, a Character named outside the console's code page ends
    --check with UnicodeEncodeError when its output is piped (cp1252 on Windows)."""
    platform.character["name"] = "Ἀθηνᾶ 天照"   # Greek, Japanese
    platform.me["name"] = "Σελήνη"
    folder = folder_with(f"OW_API_KEY={KEY}\nOW_API_PIN={PIN}\nOW_API_BASE={platform.base}\n")
    env = {k: v for k, v in os.environ.items()
           if k.upper() not in ("PYTHONIOENCODING", "PYTHONUTF8")}
    try:
        r = subprocess.run([sys.executable, str(SCRIPT), "--check"], cwd=folder, env=env,
                           capture_output=True, timeout=60)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    text = r.stdout.decode("utf-8")
    assert r.returncode == 0, r.stderr.decode("utf-8", "replace")
    assert platform.character["name"] in text and platform.me["name"] in text
    assert b"Traceback" not in r.stderr


def test_every_line_is_flushed_as_it_is_printed(monkeypatch):
    class Stream(io.StringIO):
        flushes = 0

        def flush(self):
            Stream.flushes += 1
            super().flush()
    s = Stream()
    monkeypatch.setattr(sys, "stdout", s)
    ta.say_line("one")
    assert s.getvalue() == "one\n" and Stream.flushes >= 1


def test_streams_that_cannot_be_reconfigured_are_left_alone():
    ta.utf8_streams((io.StringIO(), object()))


@pytest.mark.parametrize("argv", [[], ["--check"]])
def test_a_wait_at_the_start_ends_with_one_sentence(platform, argv):
    platform.told("/api/v2/me", 503, json.dumps({"error": {}}))
    code, out, model, _ = run(platform, argv=argv)
    assert code == 1 and len(out) == 1 and "first reads" in out[0]
    assert model.calls == []
    code, out, _, _ = run(platform, argv=argv, env_text=f"OW_API_KEY={KEY}\nOW_API_PIN={PIN}\n"
                                                      "OW_API_BASE=http://127.0.0.1:9\n")
    assert code == 1 and len(out) == 1 and "first reads" in out[0]


# --- rules 16 and 17: the page ---------------------------------------------------------------------

def test_rule16_and_17_the_page_says_the_steps_and_the_plain_words():
    """Without rules 16 and 17, the page could leave out the order or a cost."""
    page = PAGE.read_text(encoding="utf-8")
    assert page.index("--check") < page.index("--hours")
    for words in ("one small model call", "one copy per seat", "Ctrl+C", "--hours",
                  "billed", "no tools", "description", "keeper", "two answers",
                  "the folder it runs in", "account's name"):
        assert words in page, words
    assert "\u2014" not in page
