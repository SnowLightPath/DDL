"""OpenCode's part of the user install: links to the plugin, which makes the commands, their pages and the gate of dist/.

OpenCode has no hooks of its own. The plugin stands before each tool call there and asks the gate, the same built files
Claude Code runs, so the gate is linked beside it also on a machine without Claude Code. No setting of the person's is
changed; doctor reads them, since one entry there switches plugins off, and nothing is refused then. The place is OpenCode's
own configuration folder, `opencode` under XDG_CONFIG_HOME or ~/.config, or the one OPENCODE_CONFIG_DIR names, as the plugin
looks for it: a project that starts OpenCode with a configuration folder of its own is installed into by setting the same
variable. There the links lead into the checkout that installs and stay on it (`apart`), whatever the machine's own DDL runs.
bin/ddl_setup.py runs this file and hands it `helpers`: its own functions on links and paths, `gate`, the links it gives
Claude Code's gate, and `optional`, the names among them a build may lack."""
import json
import os
import pathlib
import re

LABEL = "OpenCode"
COMMANDS = ("ddl", "draft", "realize")
PLUGIN = "plugins/ddl.js"
PLUGIN_ID = "ddl"  # what the plugin calls itself, and what a setting names to switch it off
# Where a build before the plugin made the commands has their files. OpenCode would run what looks like a command in words
# typed after one, and a file there goes before the plugin's.
OWN = {f"commands/{name}.md": f"dist/opencode/commands/{name}.md" for name in COMMANDS}
PAGES = {**OWN,
         "ddl/guidance.md": "dist/opencode/ddl/guidance.md",  # what /ddl writes into a project's AGENTS.md
         "ddl/start.sh": "dist/opencode/ddl/start.sh",
         "ddl/page.sh": "dist/opencode/ddl/page.sh",
         "ddl/pages": "dist/opencode/ddl/pages"}  # the folder: a command prints the page of it that fits
SETTINGS = ("opencode.json", "opencode.jsonc")
STRING = r'"(?:[^"\\]|\\.)*"'
COMMENT = re.compile(STRING + r"|//[^\n]*|/\*.*?\*/", re.S)
LAST_COMMA = re.compile(STRING + r"|,(?=\s*[}\]])", re.S)


def general():
    """OpenCode's configuration folder for every project; a relative XDG_CONFIG_HOME counts as none, as the XDG rule says."""
    named = os.environ.get("XDG_CONFIG_HOME", "")
    return (pathlib.Path(named) if os.path.isabs(named) else pathlib.Path(os.path.expanduser("~")) / ".config") / "opencode"


def folder():
    """Where DDL is installed for OpenCode: the folder OPENCODE_CONFIG_DIR names, else the general one."""
    named = os.environ.get("OPENCODE_CONFIG_DIR")
    return pathlib.Path(os.path.abspath(named)) if named else general()


def apart():
    """Whether that is another folder than the one in the person's home, which every project there uses."""
    return os.path.realpath(folder()) != os.path.realpath(os.path.expanduser("~/.config/opencode"))


def links(helpers):
    """{place under folder(): source under the checkout}. The plugin is the last, and the first an uninstall takes out: an
    OpenCode that is open takes it up at once, and refuses what writes when it finds no gate."""
    return {**PAGES, **{f"ddl/{rel}": src for rel, src in helpers.gate.items()}, PLUGIN: "dist/opencode/" + PLUGIN}


def not_built(rel, target, helpers):
    """Whether this build rightly has no such file: one without a release tag writes no RELEASE, and one whose plugin makes
    the commands has no file of them."""
    return (rel in OWN or pathlib.PurePosixPath(rel).name in helpers.optional) and not target.exists()


def instead(rel):
    """What a file of the person's own in the place of DDL's `rel` means."""
    return (f": without DDL's nothing is refused in {LABEL}" if rel == PLUGIN
            else f": it runs in place of DDL's /{pathlib.PurePosixPath(rel).stem}" if rel in OWN else "")


def install(source, report, helpers):
    """Every link, each to its file under `source`; a file of the person's own in the place of one stays. Whether the build
    held every file: without one the install did not come to its end."""
    base, whole = folder(), True
    print(f"== {LABEL} ({helpers.pretty(base)})")
    for rel, src in links(helpers).items():
        link, target = base / rel, source / src
        gone = not_built(rel, target, helpers)
        if gone and rel not in OWN and helpers.points_at_ddl(link, src):  # an earlier install's, which would name the old release
            old = os.readlink(link)
            if not report.dry_run:
                link.unlink()
            report.good(f"remove {helpers.pretty(link)} (was {old}; this build has no release tag)")
        elif gone and (rel not in OWN or not os.path.lexists(link) or helpers.points_at_ddl(link, src)):
            continue  # an earlier install's link to a command leads nowhere, which OpenCode passes over, until that build is back
        elif not gone and not target.exists():
            report.fail(f"{src} missing in {source} (run python3 tools/build.py?)")
            whole = False
        elif helpers.leads_to(link, target):
            report.good(f"link {helpers.pretty(link)} (unchanged)")
        elif os.path.lexists(link) and not helpers.points_at_ddl(link, src):
            report.fail(f"{helpers.pretty(link)} exists and is not DDL's{instead(rel)}; once you say so, an agent moves it away and installs again")
        else:
            was = f" (was {os.readlink(link)})" if os.path.islink(link) else ""
            if not report.dry_run:
                link.parent.mkdir(parents=True, exist_ok=True)
                if was:
                    link.unlink()
                link.symlink_to(target)
            report.good(f"link {helpers.pretty(link)} -> {target}{was}")
    return whole


def installed(helpers):
    """Whether a link of DDL's is left in OpenCode's folder."""
    return any(helpers.points_at_ddl(folder() / rel, src) for rel, src in links(helpers).items())


def doctor(source, report, helpers, asked=True):
    base = folder()
    print(f"== {LABEL} ({helpers.pretty(base)})")
    if not asked and not installed(helpers):
        return report.info(f"DDL is not installed for {LABEL}; the next install adds it")  # nobody asked for it here
    for rel, src in links(helpers).items():
        link, target = base / rel, source / src
        so = f": without it nothing is refused in {LABEL}" if rel == PLUGIN else ""
        gone = not_built(rel, target, helpers)
        if gone and (rel in OWN or not os.path.lexists(link)):
            continue  # doctor_commands names a command of the person's own
        if helpers.leads_to(link, target) and target.exists():
            report.good(f"{helpers.pretty(link)} -> {src}")
        elif os.path.islink(link):
            report.fail(f"{helpers.pretty(link)} -> {os.readlink(link)} (expected {target}){so}")
        elif os.path.exists(link):
            report.fail(f"{helpers.pretty(link)} is not a symlink: another file is there{so}")
        else:
            report.fail(f"{helpers.pretty(link)} missing (run install){so}")
    doctor_settings(base, report, helpers)
    if not (source / next(iter(OWN.values()))).exists():
        doctor_commands(base, report, helpers)


def settings_places(base):
    """The folders whose settings hold for the current directory, in the order OpenCode applies them: the person's, those from
    the project's top down to here, the `.opencode` folders on the same way, then the folder of OPENCODE_CONFIG_DIR."""
    here = pathlib.Path.cwd()
    way = [here, *here.parents]
    top = next((number for number, path in enumerate(way) if (path / ".git").exists()), 0)
    way = [path for path in reversed(way[:top + 1]) if path not in (base, general())]
    return list(dict.fromkeys((general(), *way, *(path / ".opencode" for path in way), base)))


def settings_files(base):
    return [place / name for place in settings_places(base) for name in SETTINGS]


def doctor_commands(base, report, helpers):
    """Name each command the person or the project has under the name of one of DDL's: OpenCode takes it in the place of the
    plugin's, and runs what looks like a command in the words typed after it."""
    for place in settings_places(base):
        held = place in (base, general()) or place.name == ".opencode"  # a project's own top holds settings alone
        for path in (place / kind / f"{name}.md" for kind in ("command", "commands") for name in COMMANDS if held):
            if path.exists():
                report.fail(f"{helpers.pretty(path)} runs in place of DDL's /{path.stem}")
        for path in (place / name for name in SETTINGS):
            try:
                own = settings_in(path).get("commands")
            except (OSError, ValueError, RecursionError):
                continue  # doctor_settings has named it
            for name in COMMANDS if isinstance(own, dict) else ():
                if name in own:
                    report.fail(f"{helpers.pretty(path)}: its `commands` has a {name} that runs in place of DDL's /{name}")


def settings_in(path):
    """The settings a file holds, none where there is no such file; ValueError when it is no JSON, comments and a comma after
    the last entry apart."""
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (FileNotFoundError, NotADirectoryError):
        return {}
    for pattern in (COMMENT, LAST_COMMA):
        text = pattern.sub(lambda found: found[0] if found[0].startswith('"') else " ", text)
    settings = json.loads(text) if text.strip() else {}
    return settings if isinstance(settings, dict) else {}


def plugin_entries(path):
    """The words of the `plugins` list in a settings file (settings_in)."""
    entries = settings_in(path).get("plugins")
    return [entry for entry in entries if isinstance(entry, str)] if isinstance(entries, list) else []


def doctor_settings(base, report, helpers):
    """Say when the settings switch DDL's plugin off. OpenCode takes the entries of all files in order, so a later one
    switches it on again; a file that cannot be read leaves the answer open, and is named."""
    off = None
    for path in settings_files(base):
        try:
            entries = plugin_entries(path)
        except (OSError, ValueError, RecursionError) as error:
            why = getattr(error, "strerror", None) or type(error).__name__
            report.fail(f"{helpers.pretty(path)} cannot be read ({why}): whether it switches DDL's plugin off is not known")
            continue
        for entry in entries:
            if entry.removeprefix("-") in ("*", PLUGIN_ID):
                off = (path, entry) if entry.startswith("-") else None
    if off:
        report.fail(f"{helpers.pretty(off[0])} switches DDL's plugin off (\"{off[1]}\" in `plugins`): nothing is refused in "
                    f"{LABEL} until that entry is gone")


def uninstall(report, helpers):
    """DDL's links go, and a folder they leave empty; a file of the person's own stays and is named."""
    base, ours = folder(), links(helpers)
    print(f"== {LABEL} ({helpers.pretty(base)})")
    if not any(os.path.lexists(base / rel) for rel in ours):
        report.info("nothing of DDL's here")
    for rel, src in reversed(ours.items()):
        link = base / rel
        if os.path.islink(link) and helpers.points_at_ddl(link, src):
            if not report.dry_run:
                link.unlink()
            report.good(f"unlink {helpers.pretty(link)}")
        elif os.path.lexists(link):
            report.info(f"{helpers.pretty(link)} is not DDL's; left in place")
    for parent in sorted({(base / rel).parent for rel in ours}, key=lambda path: -len(path.parts)):  # the inner one first
        if helpers.is_empty_directory(parent) and not report.dry_run:
            parent.rmdir()
