"""OpenCode's part of the user install: links to the three commands and the instruction-file template of dist/opencode.

OpenCode has only Aria so far, so nothing else is installed for it: no hook, no agent, no setting of the person's is read
or changed. The place is OpenCode's own configuration folder, `opencode` under XDG_CONFIG_HOME or ~/.config: a project that
starts OpenCode with a configuration folder of its own is installed into by setting XDG_CONFIG_HOME to the same folder.
bin/ddl_setup.py runs this file and hands it `helpers`, its own functions on links and paths."""
import os
import pathlib

LABEL = "OpenCode"
COMMANDS = ("ddl", "draft", "realize")
LINKS = {**{f"commands/{name}.md": f"dist/opencode/commands/{name}.md" for name in COMMANDS},
         "ddl/guidance.md": "dist/opencode/ddl/guidance.md"}  # what /ddl writes into a project's AGENTS.md


def folder():
    """Where OpenCode reads its configuration; a relative XDG_CONFIG_HOME counts as none, as the XDG rule says."""
    named = os.environ.get("XDG_CONFIG_HOME", "")
    return (pathlib.Path(named) if os.path.isabs(named) else pathlib.Path(os.path.expanduser("~")) / ".config") / "opencode"


def install(source, report, helpers):
    """Every link, each to its file under `source`; a file of the person's own in the place of one stays. Whether the build
    held every file: without one the install did not come to its end."""
    base, whole = folder(), True
    print(f"== {LABEL} ({helpers.pretty(base)})")
    for rel, src in LINKS.items():
        link, target = base / rel, source / src
        if not target.exists():
            report.fail(f"{src} missing in {source} (run python3 tools/build.py?)")
            whole = False
        elif helpers.leads_to(link, target):
            report.good(f"link {helpers.pretty(link)} (unchanged)")
        elif os.path.lexists(link) and not helpers.points_at_ddl(link, src):
            report.fail(f"{helpers.pretty(link)} exists and is not DDL's; once you say so, an agent moves it away and installs again")
        else:
            was = f" (was {os.readlink(link)})" if os.path.islink(link) else ""
            if not report.dry_run:
                link.parent.mkdir(parents=True, exist_ok=True)
                if was:
                    link.unlink()
                link.symlink_to(target)
            report.good(f"link {helpers.pretty(link)} -> {target}{was}")
    report.info(f"{LABEL} has only Aria so far: a folder and its design, with no Git and no gate")
    return whole


def installed(helpers):
    """Whether a link of DDL's is left in OpenCode's folder."""
    return any(helpers.points_at_ddl(folder() / rel, src) for rel, src in LINKS.items())


def doctor(source, report, helpers, asked=True):
    base = folder()
    print(f"== {LABEL} ({helpers.pretty(base)})")
    if not asked and not installed(helpers):
        return report.info(f"DDL is not installed for {LABEL}; the next install adds it")  # nobody asked for it here
    for rel, src in LINKS.items():
        link = base / rel
        if helpers.leads_to(link, source / src) and (source / src).exists():
            report.good(f"{helpers.pretty(link)} -> {src}")
        elif os.path.islink(link):
            report.fail(f"{helpers.pretty(link)} -> {os.readlink(link)} (expected {source / src})")
        else:
            report.fail(f"{helpers.pretty(link)} " + ("is not a symlink" if os.path.exists(link) else "missing (run install)"))


def uninstall(report, helpers):
    """DDL's links go, and a folder they leave empty; a file of the person's own stays and is named."""
    base = folder()
    print(f"== {LABEL} ({helpers.pretty(base)})")
    if not any(os.path.lexists(base / rel) for rel in LINKS):
        report.info("nothing of DDL's here")
    for rel, src in LINKS.items():
        link = base / rel
        if os.path.islink(link) and helpers.points_at_ddl(link, src):
            if not report.dry_run:
                link.unlink()
            report.good(f"unlink {helpers.pretty(link)}")
        elif os.path.lexists(link):
            report.info(f"{helpers.pretty(link)} is not DDL's; left in place")
    for parent in dict.fromkeys((base / rel).parent for rel in LINKS):
        if helpers.is_empty_directory(parent) and not report.dry_run:
            parent.rmdir()
