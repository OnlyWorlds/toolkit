"""The set-up skill's read-back, run as a session runs it, against a server on this machine.

    python -m pytest testing/test_read_back.py -q

`skills/onlyworlds-setup/scripts/read_back.py` is started as its own program on a new folder, with
an .env that names the stand-in server. That server answers GET /me and pages of GET /changes as
the platform does, and refuses every other request. What is held:

1. The case it was made for: two worlds whose lists of links stand in another order, one of them
   with a link that is an object or null, are compared and never crash it.
2. The right world first: the key's world is the folder's, or nothing is read further.
3. What the server is known to do with a value is no difference (Same); everything else is one, a
   cut fraction and a turned-round list of the world's own among them (Differs).
4. The first line, the lists after it and the exit code: 0 only when every file was read and every
   element stands as written; an empty folder or an empty account is never that.
5. What only the account holds is counted and named, and is no fault.
6. Every way it cannot look is exit 2 and says that nothing was compared. The key is in no line,
   goes to no other host, and OW_API_PIN is never sent. Every request is a GET.
Python 3.9 or newer, stdlib only. Nothing here reaches the live site.
"""
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "onlyworlds-setup" / "scripts" / "read_back.py"
KEY, PIN = "ow_w_stub_key_0123456789", "4711"
WORLD, OTHER_WORLD = "0695db83-0000-7000-8000-0000000000aa", "0695db83-0000-7000-8000-0000000000bb"
ALL = "All {} arrived, as they were written."


def uid(n):
    return f"0695db83-0000-7000-8000-{n:012x}"


ADA, BEN, CAT, HALL, LAW = (uid(0xAB00 + n) for n in range(5))


def element(type_, id_, name, **more):
    return {"type": type_, "id": id_, "name": name, **more}


def served(e, **more):
    """An element as the platform serves it: with what it adds itself."""
    return {"description": "", "image_url": "", "supertype": "", "subtype": "",
            "created_at": "2026-01-01T00:00:00+00:00", "updated_at": "2026-01-01T00:00:00+00:00",
            "change_seq": 7, "created_by": None, "changed_by": None, "changed_via": "api",
            "changed_client": "toolkit", "left_out_seal": "s1.abc", **e, **more}


class Account:
    """The stand-in platform: what the key opens, and what it was asked."""

    def __init__(self, elements=(), role="owner", world=WORLD, page=500, gone=(), how=None):
        self.changes = [{"op": "upsert", "type": e["type"], "id": e["id"], "change_seq": 1,
                         "updated_at": None, "element": e} for e in elements]
        self.changes += [{"op": "delete", "type": "character", "id": i, "change_seq": 9,
                          "deleted_at": None} for i in gone]
        self.me = {"world": {"id": world, "name": "Fern"}, "role": role, "kind": "owner"}
        self.page, self.how, self.asked = page, how, []

    def answer(self, method, path, query):
        if method != "GET":
            return 405, {"error": "this script only reads"}
        if path == "/api/v2/me" and not query:
            return 200, self.me
        if path != "/api/v2/changes" or set(query) - {"since", "limit"}:
            return 422, {"error": "unknown"}
        at = int(query.get("since", 0))
        end = at + min(self.page, int(query["limit"]))
        return 200, {"changes": self.changes[at:end], "cursor": str(end), "head": 9, "epoch": None,
                     "has_more": end < len(self.changes)}


def serve(account):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            parts = urlsplit(self.path)
            query = {k: v[0] for k, v in parse_qs(parts.query).items()}
            account.asked.append((self.command, parts.path, dict(self.headers)))
            status, body, *more = (account.how or account.answer)(self.command, parts.path, query)
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(status)
            for name, value in more:
                self.send_header(name, value)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        do_POST = do_PATCH = do_PUT = do_DELETE = do_GET

        def log_message(self, *a):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


class Case(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "a world \u6587 with spaces"
        self.folder.mkdir()
        self.world_json(api={"world_id": WORLD})

    def world_json(self, **more):
        (self.folder / "world.json").write_text(json.dumps({"id": uid(1), "name": "Fern", **more}),
                                                encoding="utf-8")

    def write(self, *elements):
        for n, e in enumerate(elements):
            path = self.folder / "elements" / e["type"] / f"e{n}--{e['id'][-8:].lower()}.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({k: v for k, v in e.items() if k != "type"},
                                       ensure_ascii=False), encoding="utf-8")

    def start(self, account):
        server = serve(account)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_port}"

    def env(self, base, key=KEY):
        path = self.root / "owner.env"
        path.write_text(f"OW_API_KEY={key}\nOW_API_PIN={PIN}\nOW_API_BASE={base}\n", encoding="utf-8")
        return path

    def program(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("OW_")}
        env["OW_API_KEY"] = "ow_w_the_environments_own"
        r = subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)], cwd=self.root, env=env,
                           capture_output=True, timeout=60, stdin=subprocess.DEVNULL)
        out = r.stdout.decode("utf-8")
        self.assertNotIn(KEY, out)
        self.assertNotIn("\r", out)
        return r.returncode, out, r.stderr.decode("utf-8")

    def look(self, account, *args):
        """-> (exit code, the lines)."""
        code, out, err = self.program(self.folder, "--env", self.env(self.start(account)), *args)
        self.assertEqual(err, "")
        return code, out.splitlines()

    def refused(self, account, *args):
        code, lines = self.look(account, *args)
        self.assertEqual((code, len(lines)), (2, 1), lines)
        self.assertTrue(lines[0].startswith("Could not look: "), lines)
        self.assertTrue(lines[0].endswith("Nothing was compared."), lines)
        return lines[0]


class TheCrash(Case):
    def test_links_in_another_order_and_one_that_is_an_object_or_null(self):
        people = [element("character", ADA, "Ada"), element("character", BEN, "Ben"),
                  element("character", CAT, "Cat")]
        self.write(*people, element("location", HALL, "Hall", populations=[CAT, None, ADA, CAT]),
                   element("law", LAW, "Rule", adjudicators=[BEN, {"id": ADA}]))
        code, lines = self.look(Account([
            *map(served, people), served(element("location", HALL, "Hall", populations=[ADA, CAT])),
            served(element("law", LAW, "Rule", adjudicators=[ADA, BEN]))]))
        self.assertEqual((code, lines[0]), (1, "5 of 5 arrived; 1 differs."))
        self.assertEqual(lines[2:], ['differs: Law "Rule"', '  adjudicators: only in the folder: '
                                     f'"{{\\"id\\": \\"{ADA}\\"}}"; only in the account: "Ada"'])


class Same(Case):
    def alike(self, type_, ours, theirs):
        with self.subTest(ours=ours, theirs=theirs):
            self.write(element(type_, ADA, "Ada", **ours), element("character", BEN, "Ben"))
            code, lines = self.look(Account([served(element(type_, ADA, "Ada", **theirs)),
                                             served(element("character", BEN, "Ben"))]))
            self.assertEqual((code, lines[0]), (0, ALL.format(2)), lines)
            return lines

    def test_an_empty_field_and_one_left_out(self):
        for ours, theirs in (({"background": "", "friends": [], "height": None, "species": None}, {}),
                             ({}, {"background": "", "friends": [], "height": None, "x_note": None})):
            self.alike("character", ours, theirs)

    def test_what_the_server_does_to_a_value(self):
        self.alike("character", {"height": "180"}, {"height": 180})
        self.alike("character", {"height": 180.0}, {"height": 180})
        self.alike("character", {"background": 7}, {"background": "7"})
        self.alike("character", {"friends": [BEN.upper(), BEN]}, {"friends": [BEN]})
        self.alike("character", {"birthplace": HALL.upper()}, {"birthplace": HALL})

    def test_an_id_in_upper_case(self):
        self.write(element("character", ADA.upper(), "Ada"), element("character", BEN, "Ben"))
        self.assertEqual(self.look(Account([served(element("character", ADA, "Ada")),
                                            served(element("character", BEN, "Ben"))]))[0], 0)

    def test_an_older_pins_spelling(self):
        self.alike("pin", {"map_id": HALL}, {"map": HALL})

    def test_the_servers_keys_and_a_folder_tools(self):
        self.alike("character", {"local_updated_at": "x", "atlas_page_pub": 1, "updated_at": "y"},
                   {"doors": {"api": "z"}, "x_served_trimmed": ["friends"], "a_key_to_come": 1})

    def test_one_the_platform_marked_proposed(self):
        lines = self.alike("character", {}, {"x_review_proposed": {"by": "m"}})
        self.assertIn("1 of those that arrived is marked proposed", lines[-1])


class Differs(Case):
    def differs(self, ours, theirs, said, type_="character"):
        with self.subTest(ours=ours, theirs=theirs):
            self.write(element(type_, ADA, "Ada", **ours), element("character", BEN, "Ben"))
            code, lines = self.look(Account([served(element(type_, ADA, "Ada", **theirs)),
                                             served(element("character", BEN, "Ben"))]))
            self.assertEqual((code, lines[0]), (1, "2 of 2 arrived; 1 differs."), lines)
            self.assertEqual(lines[2:], [f'differs: {type_.capitalize()} "Ada"', "  " + said])

    def test_a_value_lost_or_changed(self):
        self.differs({"height": 3.7}, {"height": 3}, "height: 3.7 in the folder, 3 in the account")
        self.differs({"height": 0}, {}, "height: 0 in the folder, nothing in the account")
        self.differs({"background": True}, {"background": "True"},
                     'background: true in the folder, "True" in the account')
        self.differs({"height": True}, {"height": 1}, "height: true in the folder, 1 in the account")
        self.differs({"background": "a "}, {"background": "a"},
                     'background: "a " in the folder, "a" in the account')
        self.differs({}, {"background": "a"}, 'background: nothing in the folder, "a" in the account')
        self.differs({"friends": [BEN]}, {"friends": [HALL]},
                     f'friends: only in the folder: "Ben"; only in the account: "{HALL}"')
        self.differs({"birthplace": HALL}, {"birthplace": None},
                     f'birthplace: "{HALL}" in the folder, nothing in the account')

    def test_a_list_of_the_worlds_own_keeps_its_order(self):
        self.differs({"x_steps": [1, 2]}, {"x_steps": [2, 1]},
                     "x_steps: [1, 2] in the folder, [2, 1] in the account")

    def test_a_key_that_is_no_field(self):
        self.differs({"friends_ids": [BEN]}, {}, 'friends_ids: only in the folder: "Ben"')

    def test_hidden_in_the_folder_and_shown_in_the_account(self):
        self.differs({"hidden": True}, {}, "hidden: true in the folder, nothing in the account")

    def test_a_proposal_that_stands_as_settled(self):
        self.differs({"x_review_proposed": {"by": "m"}}, {},
                     'x_review_proposed: {"by": "m"} in the folder, nothing in the account')

    def test_a_long_text_is_shown_where_it_parts(self):
        self.differs({"background": "a" * 500 + "NEW" + "b" * 500}, {"background": "a" * 500 + "b" * 503},
                     f'background: "\u2026{"a" * 15}NEW{"b" * 42}\u2026" in the folder, '
                     f'"\u2026{"a" * 15}{"b" * 45}\u2026" in the account')

    def test_an_id_the_account_holds_under_another_type(self):
        self.write(element("character", ADA, "Ada"))
        code, lines = self.look(Account([served(element("creature", ADA, "Ada"))]))
        self.assertEqual((code, lines[2:]), (1, ['differs: Character "Ada"',
                                                 "  it is Creature in the account"]))

    def test_an_outline_is_not_the_element(self):
        self.write(element("character", ADA, "Ada"))
        code, lines = self.look(Account([element("character", ADA, "Ada", known_of=True)], role="guest"))
        self.assertEqual((code, lines[3]), (1, "  this key is shown only an outline of it"))
        self.assertIn("This is a guest's key", lines[4])


class Answers(Case):
    def test_missing_and_different_with_the_counts(self):
        self.write(*[element("character", uid(n), f"P{n}") for n in range(18)],
                   element("location", HALL, "Hall", form="old"))
        code, lines = self.look(Account(
            [served(element("character", uid(n), f"P{n}")) for n in range(16)]
            + [served(element("location", HALL, "Hall", form="new"))]))
        self.assertEqual(code, 1)
        self.assertEqual(lines, [
            "17 of 19 arrived; 2 are missing, 1 differs.",
            "In the folder / in the account: character 18/16, location 1/1",
            'missing: Character "P16"', 'missing: Character "P17"', 'differs: Location "Hall"',
            '  form: "old" in the folder, "new" in the account'])

    def test_what_only_the_account_holds_is_no_fault(self):
        self.write(element("character", ADA, "Ada"))
        more = [served(element("character", uid(n), f"AI {n}")) for n in range(12)]
        code, lines = self.look(Account([served(element("character", ADA, "Ada")), *more]))
        self.assertEqual((code, lines[0]), (0, "The 1 element arrived, as it was written."))
        self.assertEqual(lines[2], "Only in the account, and no fault: character 12 ("
                         + ", ".join(f'"AI {n}"' for n in range(10)) + " and 2 more).")
        self.assertEqual(len(lines), 3)

    def test_every_page_is_read_and_a_delete_takes_away(self):
        people = [element("character", uid(n), f"P{n}") for n in range(7)]
        self.write(*people)
        account = Account(map(served, people), page=2)
        self.assertEqual(self.look(account)[1][0], ALL.format(7))
        self.assertEqual(self.look(Account(map(served, people), page=2, gone=[uid(3)]))[1][0],
                         "6 of 7 arrived; 1 is missing.")
        for method, path, headers in account.asked:
            headers = {k.lower(): v for k, v in headers.items()}
            self.assertEqual((method, headers["api-key"]), ("GET", KEY))
            self.assertNotIn("api-pin", headers)
            self.assertNotIn(PIN, json.dumps(headers))

    def test_an_empty_account_holds_nothing_of_it(self):
        self.write(element("character", ADA, "Ada"), element("character", BEN, "Ben"))
        code, lines = self.look(Account())
        self.assertEqual((code, lines[0]), (1, "0 of 2 arrived; 2 are missing."))

    def test_a_file_that_cannot_be_read_is_never_all_arrived(self):
        self.write(element("character", ADA, "Ada"))
        folder = self.folder / "elements" / "character"
        for name, text, why in (("a.json", "{", "Expecting"), ("b.json", "{}", "no id"),
                                ("z.json", json.dumps({"id": ADA}), "also in elements/character/e0--"),
                                ("d.json", json.dumps({"id": BEN, "known_of": True}), "known-of stub"),
                                ("e.json", '{"id": "x", "x_a": ' + "[" * 201 + "]" * 201 + "}", "too_deep"),
                                ("f.JSON", json.dumps({"id": BEN}), "lower case")):
            with self.subTest(name=name):
                (folder / name).write_text(text, encoding="utf-8")
                code, lines = self.look(Account([served(element("character", ADA, "Ada"))]))
                (folder / name).unlink()
                self.assertEqual((code, lines[0]), (1, "1 of 1 arrived; 1 file could not be read."))
                self.assertIn(f"not read: elements/character/{name}: ", lines[2])
                self.assertIn(why, lines[2])

    def test_a_tools_own_files_are_passed_over(self):
        self.write(element("character", ADA, "Ada"))
        for path in ("elements/.trash/x.json", "elements/character/.x.json", "elements/character/x.txt"):
            (self.folder / path).parent.mkdir(exist_ok=True)
            (self.folder / path).write_text("{", encoding="utf-8")
        self.assertEqual(self.look(Account([served(element("character", ADA, "Ada"))]))[0], 0)

    def test_a_key_that_is_not_shown_everything_says_so(self):
        self.write(element("character", ADA, "Ada"), element("character", BEN, "Ben"))
        elements = [served(element("character", ADA, "Ada"))]
        self.assertIn("This is a contributor's key", self.look(Account(elements, "contributor"))[1][-1])
        self.assertNotIn("key", "".join(self.look(Account(elements, "co_builder"))[1]))

    def test_a_name_stays_on_its_line_and_the_key_is_never_shown(self):
        self.write(element("character", ADA, f"A\n\x9b\u202e{KEY}"))
        code, lines = self.look(Account())
        self.assertEqual((code, lines[2:]), (1, ['missing: Character "A\\n\\x9b\\u202e(the key)"']))


class TheWritersOwnUpload(Case):
    """Each pack's world as write_world.py writes it, and its --bulk body as the platform serves it."""

    def test_every_pack_arrives_as_written(self):
        for plan in sorted((ROOT / "testing" / "setup-493" / "plans").glob("*.json")):
            with self.subTest(pack=plan.stem):
                place = self.root / plan.stem
                place.mkdir()
                online = {**json.loads(plan.read_text(encoding="utf-8")), "online": {"world_id": WORLD}}
                ais = {e["key"] for e in online["elements"] if (e.get("seat") or {}).get("ai_of")}
                for e in online["elements"]:   # an AI's Character comes from its seat: nothing links it yet
                    e["links"] = {f: [k for k in t if k not in ais] if isinstance(t, list) else t
                                  for f, t in (e.get("links") or {}).items()
                                  if isinstance(t, list) or t not in ais}
                (place / "plan.json").write_text(json.dumps(online), encoding="utf-8")
                subprocess.run([sys.executable, "-B", str(SCRIPT.with_name("write_world.py")),
                                str(place / "plan.json"), str(place / "world"), "--bulk",
                                str(place / "bulk.json")], check=True, capture_output=True, timeout=60)
                items = json.loads((place / "bulk.json").read_text(encoding="utf-8"))["items"]
                self.folder = place / "world"
                elements = [served({"type": i["type"], **i["element"]}) for i in items]
                seat = served(element("character", uid(5), "The AI's own"))
                code, lines = self.look(Account([*reversed(elements), seat]))
                self.assertEqual((code, lines[0], len(lines)), (0, ALL.format(len(items)), 3), lines)
                self.assertIn('character 1 ("The AI\'s own")', lines[2])
                self.assertEqual(self.look(Account(elements[1:]))[1][0],
                                 f"{len(items) - 1} of {len(items)} arrived; 1 is missing.")


class CouldNotLook(Case):
    def setUp(self):
        super().setUp()
        self.write(element("character", ADA, "Ada"))
        self.held = [served(element("character", ADA, "Ada"))]

    def test_another_world(self):
        account = Account(self.held, world=OTHER_WORLD)
        said = self.refused(account)
        self.assertIn(f'the key opens another world, "Fern" ({OTHER_WORLD})', said)
        self.assertIn(WORLD, said)
        self.assertEqual([path for _, path, _ in account.asked], ["/api/v2/me"])

    def test_a_folder_that_names_no_world(self):
        self.world_json()
        self.assertIn("--world ID", self.refused(Account(self.held)))
        self.assertEqual(self.look(Account(self.held), "--world", WORLD.upper())[0], 0)
        self.assertIn("another world", self.refused(Account(self.held), "--world", OTHER_WORLD))

    def test_a_world_given_beside_another_one_named(self):
        self.assertIn("--world says", self.refused(Account(self.held, world=OTHER_WORLD),
                                                   "--world", OTHER_WORLD))

    def test_an_empty_folder(self):
        for path in (self.folder / "elements" / "character").iterdir():
            path.unlink()
        self.assertIn("no element could be read", self.refused(Account(self.held)))

    def test_no_world_json(self):
        (self.folder / "world.json").unlink()
        self.assertIn("world.json could not be read", self.refused(Account(self.held)))

    def test_no_key_and_a_wrong_kind_of_key(self):
        base = self.start(Account(self.held))
        for key, why in (("", "there is no OW_API_KEY"), ("1234567890", "10-digit"),
                         ("ow_w_ab\u2026", "not whole")):
            with self.subTest(key=key):
                code, out, _ = self.program(self.folder, "--env", self.env(base, key))
                self.assertEqual(code, 2)
                self.assertIn(why, out)
                self.assertIn("Nothing was compared.", out)
        code, out, _ = self.program(self.folder, "--env", self.root / "none.env")
        self.assertEqual(code, 2)
        self.assertIn("there is no file to read", out)

    def test_no_env_named(self):
        code, _, err = self.program(self.folder)
        self.assertEqual(code, 2)
        self.assertIn("--env", err)

    def test_a_platform_that_does_not_answer_as_it_should(self):
        page = b"<!DOCTYPE html><html><head><title>Blocked</title></head></html>"
        for status, body, why in ((401, {}, "mistyped, or was taken back (401)"), (403, page, "Blocked page"),
                                  (403, {}, "did not serve the read (403)"), (429, {}, "too many requests"),
                                  (500, {}, "(500)"), (200, page, "could not be read"),
                                  (200, {"world": None}, "not in the shape")):
            with self.subTest(status=status, why=why):
                self.assertIn(why, self.refused(Account(how=lambda *a: (status, body))))

    def test_a_later_page_that_fails_compares_nothing(self):
        account = Account(self.held * 3, page=1)
        account.how = lambda m, p, q: ((500, {}) if q.get("since") == "2" else account.answer(m, p, q))
        self.assertIn("(500)", self.refused(account))

    def test_a_page_served_for_ever(self):
        stuck = Account(self.held)
        stuck.how = lambda m, p, q: ((200, stuck.me) if p.endswith("/me") else
                                     (200, {"changes": [], "cursor": "1", "has_more": True}))
        self.assertIn("twice", self.refused(stuck))

    def test_no_server(self):
        code, out, _ = self.program(self.folder, "--env", self.env("http://127.0.0.1:9"))
        self.assertEqual(code, 2)
        self.assertIn("could not be reached", out)

    def test_the_key_goes_to_no_other_host(self):
        other = Account(self.held)
        to = self.start(other)
        self.assertIn("(302)", self.refused(Account(how=lambda *a: (302, {}, ("Location", to + "/api/v2/me")))))
        self.assertEqual(other.asked, [])


if __name__ == "__main__":
    unittest.main()
