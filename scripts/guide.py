"""Write the command guide's content, guide/app/src/data.json, from the guide sources.

Usage: python3 scripts/guide.py (the guide app's build, `pnpm --dir guide/app build`, runs it first)

The router's Commands table (plugin/skills/design/SKILL.md) is the list of commands. guide/<skill>.md holds the
hand-written part: the skill's intro, then one `## <command>` section per routed command with a one-line purpose,
a ```prompt fence of example prompts, an optional `Related:` line, prose under ### headings, and an optional
```before / ```after pair of self-contained HTML that the page renders side by side. guide/start.md is the home
page text: an intro, then `## ` sections the page sets apart from it. guide/menus.md holds the workflows: one `## <title>` section per menu with a situation paragraph, an
optional ```prompt fence, and a numbered list whose items start with the `command` they run.

The app in guide/app builds data.json into one self-contained page, plugin/guide/index.html, that `uie guide`
opens; the page carries data.json's fingerprint in <meta name="guide-data">. `check.py guide` fails when a routed
command has no section, data.json is stale, or the page was built from other content.
"""
import hashlib
import html
import json
import pathlib
import re
import sys

import check

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = "plugin/guide/index.html"
DATA = "guide/app/src/data.json"
ROUTER = "plugin/skills/design/SKILL.md"
STEP = re.compile(r"^\d+\.\s+`([\w:-]+)`\s*(.*)$")
EXAMPLE_FENCES = {"prompt", "before", "after"}
DEFAULT_HEIGHT = 220  # px, the before/after frame height when the fence names none
FENCE = re.compile(r"^```(\w+)([^\n]*)\n(.*?)^```[ \t]*$\n?", re.M | re.S)
RELATED = re.compile(r"^Related:[ \t]*(.+)$\n?", re.M)


def routes(root):
    """[(skill, [command, ...])] in the router table's order."""
    text = (root / ROUTER).read_text()
    return [(m.group(1), re.findall(r"`([\w-]+)`", m.group(2))) for m in check.ROUTE_ROW.finditer(text)]


def inline(text):
    out = html.escape(text, quote=False)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)


def render(md):
    """The markdown subset the guide uses: # to ### headings, paragraphs, `- ` lists, fenced code, `code`, **bold**."""
    out, para, items = [], [], []

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()

    lines = md.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            flush()
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append(f"<pre><code>{html.escape(chr(10).join(lines[i + 1:j]), quote=False)}</code></pre>")
            i = j + 1
            continue
        heading = re.match(r"^(#{1,3})\s+(.*)$", line)
        if heading:
            flush()
            n = len(heading.group(1))
            out.append(f"<h{n}>{inline(heading.group(2))}</h{n}>")
        elif line.startswith("- "):
            if para:
                flush()
            items.append(line[2:].strip())
        elif line.startswith("  ") and items and line.strip():
            items[-1] += " " + line.strip()
        elif not line.strip():
            flush()
        else:
            if items:
                flush()
            para.append(line.strip())
        i += 1
    flush()
    return "\n".join(out)


def sections(text, heading=r"[\w-]+"):
    """(intro, {heading: body}) split on `## ` headings matching `heading`, in file order."""
    parts = re.split(rf"^## +({heading})[ \t]*$", text, flags=re.M)
    return parts[0].strip(), {parts[k]: parts[k + 1] for k in range(1, len(parts), 2)}


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def menus(root, table):
    """(intro html, [menu], problems) from guide/menus.md."""
    path = root / "guide/menus.md"
    if not path.is_file():
        return "", [], ["guide/menus.md is missing; the guide's workflows live there"]
    intro, found = sections(path.read_text(), heading=r"[^\n]+?")
    intro = re.sub(r"^# .*\n?", "", intro).strip()
    out, problems = [], []
    for title, body in found.items():
        prompt = next((m.group(3) for m in FENCE.finditer(body) if m.group(1) == "prompt"), "")
        prose = FENCE.sub("", body)
        steps, situation = [], []
        for line in prose.strip().split("\n"):
            step = STEP.match(line.strip())
            if not step:
                situation.append(line)
                continue
            target = resolve(step.group(1), None, table)
            if target is None:
                problems.append(f"guide: menu {title} names {step.group(1)}, which isn't one routed command; "
                                "write skill:command when two skills share the name")
                continue
            steps.append({"skill": target[0], "command": target[1], "note": inline(step.group(2).strip())})
        if not steps:
            problems.append(f"guide: menu {title} has no steps; list them as `1. `command` what it does`")
        out.append({"id": slug(title), "title": title, "situation": render("\n".join(situation).strip()),
                    "prompts": [p for p in prompt.split("\n") if p.strip()], "steps": steps})
    return render(intro), out, problems


def parse_command(body):
    """A section's parts: purpose, prompts, related names, body html, and before/after examples."""
    fences = {}
    for m in FENCE.finditer(body):
        if m.group(1) in EXAMPLE_FENCES:
            height = re.search(r"height=(\d+)", m.group(2))
            fences[m.group(1)] = (m.group(3).rstrip("\n"), int(height.group(1)) if height else DEFAULT_HEIGHT)
    prose = FENCE.sub(lambda m: "" if m.group(1) in EXAMPLE_FENCES else m.group(0), body)
    related = RELATED.search(prose)
    prose = RELATED.sub("", prose).strip()
    chunks = re.split(r"\n\s*\n", prose, maxsplit=1) if prose else [""]
    if chunks[0] and not re.match(r"^(#|- |```)", chunks[0]):
        purpose, rest = " ".join(chunks[0].split()), chunks[1] if len(chunks) > 1 else ""
    else:
        purpose, rest = "", prose
    return {
        "purpose": purpose,
        "prompts": [p for p in fences.get("prompt", ("", 0))[0].split("\n") if p.strip()],
        "related": [r.strip() for r in related.group(1).split(",")] if related else [],
        "body": render(rest),
        "before": fences.get("before"),
        "after": fences.get("after"),
    }


def resolve(name, skill, table):
    """A Related name to (skill, command): `skill:command`, else the same skill, else the one skill that has it."""
    if ":" in name:
        s, c = name.split(":", 1)
        return (s, c) if c in table.get(s, []) else None
    if name in table.get(skill, []):
        return (skill, name)
    owners = [s for s, cmds in table.items() if name in cmds]
    return (owners[0], name) if len(owners) == 1 else None


def build(root):
    """(data, problems). The data is only meaningful when problems is empty."""
    problems, skills = [], []
    routed = routes(root)
    table = dict(routed)
    for skill, commands in routed:
        path = root / "guide" / f"{skill}.md"
        if not path.is_file():
            problems.append(f"guide/{skill}.md is missing; every routed skill needs one")
            continue
        intro, found = sections(path.read_text())
        for extra in [c for c in found if c not in commands]:
            problems.append(f"guide/{skill}.md has a section for {extra}, which the router doesn't route to {skill}")
        entries = []
        for command in commands:
            if command not in found:
                problems.append(f"guide: {skill} {command} has no section in guide/{skill}.md")
                continue
            c = parse_command(found[command])
            where = f"guide: {skill} {command}"
            if not c["purpose"]:
                problems.append(f"{where} needs a one-line purpose as its first paragraph")
            if not c["prompts"]:
                problems.append(f"{where} needs a ```prompt fence with an example prompt")
            if bool(c["before"]) != bool(c["after"]):
                problems.append(f"{where} has {'before' if c['before'] else 'after'} without "
                                f"{'after' if c['before'] else 'before'}; examples come in pairs")
            related = []
            for name in c["related"]:
                target = resolve(name, skill, table)
                if target is None:
                    problems.append(f"{where} relates to {name}, which isn't one routed command")
                else:
                    related.append({"skill": target[0], "command": target[1]})
            example = None
            if c["before"] and c["after"]:
                example = {"before": c["before"][0], "after": c["after"][0],
                           "height": max(c["before"][1], c["after"][1]),
                           "animated": bool(re.search(r"@keyframes|\banimation\s*:", c["before"][0] + c["after"][0]))}
            entries.append({"name": command, "purpose": c["purpose"], "purposeHtml": inline(c["purpose"]),
                            "prompts": c["prompts"],
                            "body": c["body"], "related": related, "example": example})
        skills.append({"name": skill, "intro": render(intro), "commands": entries})
    menus_intro, menu_list, menu_problems = menus(root, table)
    problems += menu_problems
    start = root / "guide/start.md"
    start_intro, start_sections = sections(start.read_text() if start.is_file() else "", r".+?")
    data = {"start": render(start_intro),
            "startSections": [{"title": t, "html": render(body)} for t, body in start_sections.items()],
            "skills": skills, "menusIntro": menus_intro, "menus": menu_list}
    return data, problems


def serialize(data):
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


def fingerprint(text):
    """The id the built page carries for the data.json it was built from."""
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def write(root):
    """Build and write data.json; returns the problems, and writes nothing when there are any."""
    data, problems = build(root)
    if not problems:
        out = root / DATA
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(serialize(data))
    return problems


def main():
    problems = write(ROOT)
    for p in problems:
        print(p)
    if problems:
        print(f"{len(problems)} problem(s); {DATA} was not written.")
        return 1
    print(f"wrote {DATA}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
