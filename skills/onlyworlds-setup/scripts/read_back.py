"""Did everything arrive? A world folder against the same world on onlyworlds.com.

    python read_back.py FOLDER --env PATH [--world ID]

Every element file in FOLDER is compared with the element of the same id in the account world. The
first line answers; the lines after it name each element that is missing, each that differs with
its fields, and what the account world holds beside them (no fault: an AI's seat makes its own
Character there). --world names the world where FOLDER's world.json has no api.world_id.

Exit 0: all arrived as written. 1: something is missing, differs, or is a file that could not be
read. 2: it could not look, and nothing was compared.

It only reads: every request is a GET. The key is OW_API_KEY in the file --env names, never the
environment's; it goes to https://www.onlyworlds.com, or to OW_API_BASE where that file names one.
No redirect is followed, and nothing printed holds the key. OW_API_PIN is never sent: a key made on
the world's page reads without it.

What counts as the same is what the server is known to do with a value it stores, and no more: see
same(). The keys it sets itself are not compared (SERVER_SET, SERVED_ONLY in write_world.py).
Python 3.9 or newer, standard library only.
"""
import argparse
import http.client
import json
import re
import shlex
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from type_fields import BASE, FIELDS  # noqa: E402
from write_world import EXTENSION_PREFIXES, SERVED_ONLY, SERVER_SET  # noqa: E402

SECONDS, PAGE = 60, 500          # one request; changes in one page
NAMED, SHORT = 10, 60            # names of what only the account holds; characters of a value
DEEPEST = 200                    # levels a file may nest (knowledge/world-folder.md)
MARK = "x_review_proposed"
# Keys of a file that are no part of the element: the item's own, the read's seal, a folder tool's
# stamps, and what Atlas writes with nobody editing (knowledge/world-folder.md, Writer rules).
NOT_COMPARED = {*SERVER_SET, *SERVED_ONLY, "id", "type", "left_out_seal", "local_updated_at",
                "server_updated_at", "image_media_id", "atlas_hidden_shown_online",
                "atlas_page_pub", "atlas_page_refs"}


class Stop(Exception):
    """It could not look; the text is this file's own words."""


# ------------------------------------------------------------------ the account world

def credentials(path):
    """-> (key, base), from this one file, read as a shell reads it."""
    try:
        data = path.read_bytes()
    except OSError:
        raise Stop(f"there is no file to read at {path}") from None
    env, wide = {}, data[:2] in (b"\xff\xfe", b"\xfe\xff")   # what an older PowerShell's > writes
    for line in data.decode("utf-16" if wide else "utf-8-sig", "replace").splitlines():
        try:
            pairs = [word.partition("=") for word in shlex.split(line, comments=True)]
        except ValueError:       # a quote that never closes
            continue
        env.update({name: value for name, equals, value in pairs if equals})
    key = env.get("OW_API_KEY") or ""
    if not key:
        raise Stop(f"there is no OW_API_KEY in {path}")
    if re.fullmatch(r"[0-9]{10}", key):
        raise Stop(f"the key in {path} is a 10-digit one; a key made on the world's page "
                   "(Members and keys, Keys) is needed")
    if not re.fullmatch(r"[!-~]+", key):
        raise Stop(f"the key in {path} is not whole; its full text is shown once, when it is made")
    base = re.sub(r"(/api/v2)?/*$", "", env.get("OW_API_BASE") or "https://www.onlyworlds.com")
    if not re.match(r"https://[^/]|http://(localhost|127\.0\.0\.1)(:\d+)?(/|$)", base):
        raise Stop(f"OW_API_BASE in {path} is not an https address")
    return key, base


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None              # a 3xx comes back as itself; the key is never sent on


class Site:
    def __init__(self, key, base):
        self._base, self._headers = base + "/api/v2", {
            "API-Key": key, "User-Agent": "onlyworlds-toolkit read_back.py",
            "X-OW-Client": "toolkit", "Accept": "application/json"}
        self._open = urllib.request.build_opener(_NoRedirect()).open

    def get(self, path, **query):
        url = self._base + path + ("?" + urllib.parse.urlencode(query) if query else "")
        try:
            with self._open(urllib.request.Request(url, headers=self._headers),
                            timeout=SECONDS) as answer:
                return json.loads(answer.read())
        except urllib.error.HTTPError as e:
            raise Stop(self._refused(e)) from None
        except (OSError, http.client.HTTPException):
            raise Stop("the platform could not be reached from here, or its answer broke off") from None
        except (ValueError, RecursionError):   # its text would quote the answer
            raise Stop("the platform's answer could not be read") from None

    @staticmethod
    def _refused(e):
        try:
            page = e.read(4000).lower()
        except (OSError, http.client.HTTPException):
            page = b""
        if e.code == 403 and b"<" in page[:20] and b"blocked" in page:
            return ("the host in front of the platform answered with its Blocked page, so the "
                    "platform never saw the request (403)")
        return {401: "the key is mistyped, or was taken back",
                429: "too many requests in a minute; wait one and run it again"}.get(
                    e.code, "the platform did not serve the read") + f" ({e.code})"

    def elements(self):
        """{id: element}: the change feed from its start, which serves every element whole."""
        held, since = {}, {}
        while True:
            page = self.get("/changes", limit=PAGE, **since)
            for change in page["changes"]:
                if change["op"] == "upsert":
                    held[canon(change["id"])] = change["element"]
                else:
                    held.pop(canon(change["id"]), None)
            if not page["has_more"]:
                return held
            if since == {"since": page["cursor"]}:
                raise Stop("the platform served one page of its answer twice")
            since = {"since": page["cursor"]}


# ------------------------------------------------------------------ the folder

def too_deep(text):
    level = 0
    for c in re.sub(r'"(?:[^"\\]|\\.)*"', "", text, flags=re.S):
        level += (c in "[{") - (c in "]}")
        if level > DEEPEST:
            return True
    return False


def load(path):
    """-> what a JSON file holds; ValueError, in words, where it cannot be read."""
    try:
        text = path.read_text(encoding="utf-8-sig")
        if too_deep(text):
            raise ValueError(f"too_deep: it nests more than {DEEPEST} levels")
        return json.loads(text)
    except OSError as e:
        raise ValueError(e.strerror or type(e).__name__) from None


def read_folder(folder):
    """-> ({id: (type, element)}, the files not read, each with why), by the rules of
    knowledge/world-folder.md, Reading a folder: what a file is, is told by its folder and its id."""
    held, unread, seen = {}, [], {}
    for path in sorted(folder.glob("*/*/*"), key=lambda p: p.relative_to(folder).as_posix()):
        rel = path.relative_to(folder).as_posix()
        top, kind, name = rel.split("/")
        spatial = top.lower() == "spatial" and kind.lower() in ("map", "pin", "zone", "marker")
        if (kind.startswith(".") or name.startswith(".") or not name.lower().endswith(".json")
                or not (spatial or top.lower() == "elements") or not path.is_file()):
            continue
        try:
            if (top, kind, name[-5:]) != (top.lower(), kind.lower(), ".json"):
                raise ValueError("elements/, the type folder and .json are read in lower case only")
            body = load(path)
            if not isinstance(body, dict) or not isinstance(body.get("id"), str) or not body["id"]:
                raise ValueError("it holds no id")
            type_, id_ = str(body.get("type") or kind).lower(), canon(body["id"])
            if type_ not in FIELDS:
                raise ValueError(f"{type_} is none of the 22 types")
            if id_ in held:
                raise ValueError(f"its id is also in {seen[id_]}")
            if body.get("known_of"):
                raise ValueError("it is a known-of stub, which is never uploaded")
        except ValueError as e:
            unread.append(f"{rel}: {e}")
            continue
        for old, new in (("map_id", "map"), ("zone_id", "zone")):   # older pin and marker spellings
            if old in body and new not in body and new in FIELDS[type_]:
                body[new] = body.pop(old)
        held[id_], seen[id_] = (type_, body), rel
    return held, unread


# ------------------------------------------------------------------ the comparison

def canon(value):
    """An id as the server spells it; any other value as it is."""
    try:
        return str(uuid.UUID(value)) if isinstance(value, str) else value
    except ValueError:
        return value


def links(value):
    """A list of links as a set. A null names no element. Anything else that is no text (an object)
    stands as its JSON, so it can be compared and never equals the element it may have meant."""
    return {canon(v) if isinstance(v, str) else json.dumps(v, sort_keys=True, ensure_ascii=False)
            for v in value or () if v is not None}


def empty(value):
    return value is None or value == "" or value == []


def same(key, ours, theirs):
    """Whether `theirs` is what the server makes of `ours`. Each line is one thing it is known to
    do; whatever else differs, differs."""
    if key == "hidden":                                   # a mark: false is no mark
        return (ours is True) == (theirs is True)
    if key == MARK and not empty(theirs):                 # it sets this one on an AI seat's writes
        return True
    if empty(ours) and empty(theirs):                     # no value: null, "", [] or no key
        return True
    if key.startswith(EXTENSION_PREFIXES):                # stored as sent
        return ours == theirs
    if isinstance(ours, bool) or isinstance(theirs, bool):
        return ours is theirs
    if isinstance(ours, list) and isinstance(theirs, list):
        return links(ours) == links(theirs)               # an id once, in any order
    if isinstance(theirs, str):                           # a number in a text field; an id's spelling
        return (str(ours) if isinstance(ours, (int, float)) else canon(ours)) in (theirs, canon(theirs))
    if isinstance(theirs, int) and isinstance(ours, str):  # a whole number written as text
        try:
            return int(ours) == theirs
        except ValueError:
            return False
    return ours == theirs                                 # 3.0 is 3; 3.7, which it cuts to 3, is not


def differing(type_, ours, theirs):
    """The names of the fields that differ. A key of the file that is no field at all is among them;
    a key only the server has counts where it is a field of the world."""
    fields = {*BASE, *FIELDS[type_], "hidden"}
    keys = [k for k in ours if k not in NOT_COMPARED]
    keys += [k for k in theirs if k not in ours and k not in NOT_COMPARED
             and (k in fields or k.startswith(EXTENSION_PREFIXES))]
    return [k for k in keys if not same(k, ours.get(k), theirs.get(k))]


# ------------------------------------------------------------------ the words

def plain(text):
    """Text on one line: what no screen shows as a character is spelled out."""
    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode() for c in str(text))


def quoted(value):
    return plain(json.dumps(value, ensure_ascii=False))


def short(value, start=0):
    """A value cut to SHORT characters from `start`, where a long one begins to differ."""
    if value is None:
        return "nothing"
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    cut = text[start:start + SHORT]
    cut = ("\u2026" if start else "") + cut + ("\u2026" if start + SHORT < len(text) else "")
    return quoted(cut) if isinstance(value, str) else plain(cut)


def field_line(key, ours, theirs, names):
    if not key.startswith(EXTENSION_PREFIXES) and all(
            v is None or isinstance(v, list) for v in (ours, theirs)):
        a, b = links(ours), links(theirs)
        said = [f"only in {where}: " + ", ".join(
                    quoted(names[i]) if i in names else short(i) for i in sorted(ids))
                for ids, where in ((a - b, "the folder"), (b - a, "the account")) if ids]
        return f"  {plain(key)}: {'; '.join(said)}"
    texts = [v if isinstance(v, str) else json.dumps(v, ensure_ascii=False) for v in (ours, theirs)]
    at = next((i for i, (a, b) in enumerate(zip(*texts)) if a != b), min(map(len, texts)))
    start = at - 15 if at > SHORT // 2 and max(map(len, texts)) > SHORT else 0
    return f"  {plain(key)}: {short(ours, start)} in the folder, {short(theirs, start)} in the account"


def count(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def by_type(kinds):
    return {t: kinds.count(t) for t in sorted(set(kinds))}


def report(folder, unread, account, role):
    """-> (the lines, whether all arrived as written)."""
    names = {i: e.get("name") for i, e in account.items() if e.get("name")}
    names.update({i: e["name"] for i, (_, e) in folder.items() if e.get("name")})

    def called(i, type_):
        return f"{type_.capitalize()} {quoted(names.get(i) or i)}"

    missing, differs, proposed = [], [], 0
    for i, (type_, ours) in folder.items():
        theirs = account.get(i)
        if theirs is None:
            missing.append(f"missing: {called(i, type_)}")
            continue
        proposed += MARK not in ours and not empty(theirs.get(MARK))
        if theirs["type"] != type_:
            lines = [f"  it is {theirs['type'].capitalize()} in the account"]
        elif theirs.get("known_of"):
            lines = ["  this key is shown only an outline of it"]
        else:
            lines = [field_line(k, ours.get(k), theirs.get(k), names)
                     for k in differing(type_, ours, theirs)]
        if lines:
            differs.append("\n".join([f"differs: {called(i, type_)}", *lines]))

    n, gone, other = len(folder), len(missing), len(differs)
    whole = not (missing or differs or unread)
    if whole:
        first = (f"All {n} arrived, as they were written." if n > 1 else
                 "The 1 element arrived, as it was written.")
    else:
        faults = [f"{gone} {'is' if gone == 1 else 'are'} missing"] if gone else []
        faults += [f"{other} {'differs' if other == 1 else 'differ'}"] if other else []
        faults += [f"{count(len(unread), 'file')} could not be read"] if unread else []
        first = f"{n - gone} of {n} arrived; {', '.join(faults)}."
    ours, theirs = by_type([t for t, _ in folder.values()]), by_type([e["type"] for e in account.values()])
    lines = [first, "In the folder / in the account: " + ", ".join(
        f"{t} {ours.get(t, 0)}/{theirs.get(t, 0)}" for t in sorted({*ours, *theirs}))]
    lines += missing + differs + [f"not read: {plain(line)}" for line in unread]
    extra = [i for i in account if i not in folder]
    if extra:
        kinds = by_type([account[i]["type"] for i in extra])
        more = f" and {len(extra) - NAMED} more" if len(extra) > NAMED else ""
        lines.append("Only in the account, and no fault: " + ", ".join(
            f"{t} {k}" for t, k in kinds.items()) + " (" + ", ".join(
            quoted(names.get(i) or i) for i in extra[:NAMED]) + more + ").")
    if proposed:
        lines.append(f"{proposed} of those that arrived {'is' if proposed == 1 else 'are'} marked "
                     "proposed by the platform: the owner or a co-builder accepts what an AI's seat adds.")
    if (missing or differs) and role not in ("owner", "co_builder"):
        lines.append(f"This is a {plain(role)}'s key: what is hidden from it is missing or differs "
                     "above. The owner's key, or a co-builder's, is shown everything.")
    return lines, whole


def look(folder, env, world):
    """-> what report() says; Stop where it could not look."""
    try:
        about = load(folder / "world.json")
        named = (about.get("api") or {}).get("world_id")
    except (ValueError, AttributeError) as e:
        raise Stop(f"{folder / 'world.json'} could not be read as a world ({plain(e)})") from None
    if world and named and canon(world) != canon(named):
        raise Stop(f"--world says {plain(world)}, and the folder's world.json says {plain(named)}")
    if not (world or named):
        raise Stop("the folder's world.json names no world on onlyworlds.com (api.world_id); "
                   "say which with --world ID")
    ours, unread = read_folder(folder)
    if not ours:
        raise Stop("no element could be read in the folder's elements/"
                   + (f" ({plain('; '.join(unread[:NAMED]))})" if unread else ""))
    site = Site(*credentials(env))
    try:
        me = site.get("/me")
        opened, role = me["world"], me["role"]
        if canon(opened["id"]) != canon(world or named):
            raise Stop(f"the key opens another world, {quoted(opened['name'])} ({plain(opened['id'])}); "
                       f"this folder's is {plain(world or named)}")
        return report(ours, unread, site.elements(), role)
    except (KeyError, TypeError, AttributeError):   # its text could quote the answer
        raise Stop("the platform's answer was not in the shape its API document gives") from None


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")
    ask = argparse.ArgumentParser(
        prog="read_back.py", allow_abbrev=False,
        description="Compare a world folder with the same world on onlyworlds.com. It only reads.")
    ask.add_argument("folder", type=Path, metavar="FOLDER")
    ask.add_argument("--env", type=Path, required=True, metavar="PATH", help="the file that holds OW_API_KEY")
    ask.add_argument("--world", metavar="ID", help="the world, where world.json has no api.world_id")
    given = ask.parse_args(argv)
    try:
        lines, whole = look(given.folder, given.env, given.world)
        code = 0 if whole else 1
    except Stop as e:
        lines = [f"Could not look: {e}. Nothing was compared."]
        code = 2
    text = "\n".join(lines) + "\n"
    try:                         # a text of the world may hold the key
        text = text.replace(credentials(given.env)[0], "(the key)")
    except Stop:
        pass
    sys.stdout.write(text)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
