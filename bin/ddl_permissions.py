"""The user-level sandbox settings that versions 13 to 15 put in, taken out again. Keep the person's choices, including changes made
after that install. `plan` still tells what was put in (`install`): the tests make that state with it."""

import fnmatch
import functools
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

try:
    import tomllib
except ImportError:  # an older Python can still take the rest of DDL out
    tomllib = None


NPM_CONFIG = "npm_config_globalconfig"
NPM_HEADER = b"# DDL npm defaults for this host, "
# What reaches a company's packages. No key, token, password or certificate's private half is among them.
NPM_KEEPS = re.compile(rb"\s*(registry|@[^\s:/=]+:registry|proxy|https-proxy|noproxy|cafile|ca(?:\[\])?)\s*=\s*([^\s;#][^;#]*)")
SHELL = "shell_environment_policy"
LEGACY = ("sandbox_mode", "sandbox_workspace_write")
WINDOWS = os.name == "nt"  # Claude Code has no sandbox on Windows itself, and with these settings would not start there
MARK = "# DDL sandbox"
PROFILE_RECEIPT = b'{"installed":"ddl sandbox"}\n'
# The switch that makes Codex keep to the listed names, at the top of the file or in the person's own [features].
SWITCH = re.compile(r"(?m)^(?:features\.)?network_proxy = true  # DDL: .*\n")
ENV_NAMES = (".env", ".env.local")
CA_HEADER = b"# DDL certificate list for this host, "
CA_ENV = ("SSL_CERT_FILE", "PIP_CERT", "PIP_USE_DEPRECATED")


def npm_file(user):
    """DDL's npm file and the kinds of lines in it that come from the person's own, which the sandbox hides."""
    lines, kinds = [b"min-release-age=3"], []
    try:
        own = user.read_bytes()
    except FileNotFoundError:
        own = b""
    for line in own.splitlines():
        found = NPM_KEEPS.match(line)
        # `user:password@` in an address, or a variable that may hold a token.
        if found and b"@" not in found[2] and b"${" not in found[2]:
            lines.append(found[1] + b"=" + found[2].strip())
            kind = "@<scope>:registry" if found[1].startswith(b"@") else found[1].decode()
            kinds += [kind] if kind not in kinds else []
    return b"\n".join(lines) + b"\n", kinds


@functools.lru_cache(maxsize=None)
def certificates():
    """The certificates macOS comes with and the roots of its System keychain that it trusts. None when it cannot say."""
    def ask(*command, **more):
        return subprocess.run(command, capture_output=True, timeout=60, **more)

    def listed(text):
        return re.findall(rb"-----BEGIN CERTIFICATE-----.+?-----END CERTIFICATE-----\n", text, re.S)

    try:
        with open("/etc/ssl/cert.pem", "rb") as file:
            system = file.read()
        with tempfile.TemporaryDirectory(prefix="ddl-ca-") as folder:
            path = os.path.join(folder, "one.pem")

            def trusted(certificate):
                with open(path, "wb") as file:
                    file.write(certificate)
                return ask("/usr/bin/security", "verify-cert", "-c", path, "-l", "-L", "-q").returncode == 0

            # Where the trust service cannot be reached, as in the sandbox, every answer is the one for "not trusted".
            if not any(map(trusted, listed(system)[:5])):
                return None
            found = ask("/usr/bin/security", "find-certificate", "-a", "-p", "/Library/Keychains/System.keychain").stdout
            for certificate in listed(found):
                names = ask("/usr/bin/openssl", "x509", "-noout", "-subject_hash", "-issuer_hash", input=certificate).stdout
                if len(set(names.split())) == 1 and trusted(certificate):
                    system += b"\n" + certificate
        return system
    except (OSError, subprocess.SubprocessError):
        return None


class SideFile:
    """A file of DDL's beside the settings that name it. The checksum in its first line tells it from one the person
    edited, and someone else's file in its place is never replaced, followed or deleted."""

    def __init__(self, path, header):
        self.path = path
        self.header = header
        self.data = None  # what install would write, None to leave what is there
        self.action = None
        self.free = True
        self.about = ""

    def look(self, body, action, check):
        """`body` is None when what belongs in the file cannot be told now."""
        def text(body):
            return self.header + hashlib.sha256(body).hexdigest().encode() + b"\n" + body

        name = self.path.name
        self.data = None if body is None else text(body)
        if not os.path.lexists(self.path):
            return
        if not self.path.is_symlink() and self.path.is_file():
            with self.path.open("rb") as current:
                found = current.read(len(self.header))
                found += current.read() if found == self.header else b""
            if found == text(found.partition(b"\n")[2]):
                if action == "uninstall":
                    self.action = "remove"
                if self.data == found:
                    self.data = None
                return
            self.data = None
            if found.startswith(self.header):
                check.append(name + " (edited file kept)")
                return
        self.data = None
        self.free = False
        check.append(name + " (existing file kept)")

    def settle(self, env, action, check, written=None):
        """Once the settings are decided: a file they do not name is not made, and one they still name is not removed."""
        named = isinstance(env, dict) and any(value in (written, str(self.path)) for value in env.values())
        if action == "uninstall" and self.action and named:
            self.action = None
            check.append(self.path.name + " (still in use)")
        elif action == "install" and self.data and named:
            self.action = "update" if os.path.lexists(self.path) else "create"
        elif action == "doctor" and named and (self.data or not os.path.lexists(self.path)):
            check.append(self.path.name + (" (out of date" if os.path.lexists(self.path) else " (missing") + ", run install)")


class Change:
    """The side file to write after the hook settings. No user's values enter the report."""

    def __init__(self, path):
        self.path = path
        self.changed = False
        self.data = None
        self.check = []
        self.off = False  # whether this system takes none of these settings
        self.hides = False  # whether the settings, as they will stand, keep the keys from what an agent runs
        self.problem = None
        self.notes = []
        self.npm = SideFile(path.with_name("ddl-npmrc"), NPM_HEADER)
        self.ca = SideFile(path.with_name("ddl-ca.pem"), CA_HEADER)
        self.receipt = path.with_name("ddl-ice.json")
        self.receipt_action = None
        self.env = path.with_name("ddl-env.json")
        self.opened = []

    def read(self):
        if not os.path.lexists(self.path):
            return None
        if self.path.is_symlink() or not self.path.is_file():
            raise ValueError("not a plain file")
        return self.path.read_bytes().decode("utf-8")

    def update(self, before, after):
        self.changed = before != after
        self.data = after

    def npm_defaults(self, action):
        kinds = []
        try:
            body, kinds = npm_file(self.path.parent.parent / ".npmrc")
        except OSError:  # hidden or unreadable: the lines taken before stay
            body = None if os.path.lexists(self.npm.path) else b"min-release-age=3\n"
        self.npm.about = "npm takes a release once it is 3 days old" + (
            f", and from ~/.npmrc: {', '.join(kinds)}" if kinds else "")
        self.npm.look(body, action, self.check)


def opened(base):
    """The files `env open` made readable. The record keeps them apart from what the person listed."""
    path = base / "ddl-env.json"
    if not os.path.lexists(path):
        return []
    names = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(names, list) or not all(isinstance(name, str) and os.path.isabs(name) for name in names):
        raise ValueError("unrecognized record")
    return names


def allow_env(settings, before, after):
    """Give Claude the paths in `after` in place of those in `before`. Return the ones the person had not listed."""
    box = settings.get("sandbox", {})
    files = box.get("filesystem", {}) if isinstance(box, dict) else None
    listed = files.get("allowRead", []) if isinstance(files, dict) else None
    if not isinstance(listed, list):
        raise ValueError("unexpected sandbox settings")
    theirs = [path for path in listed if path not in before]
    ours = [path for path in after if path not in theirs]
    for owner, key, value in ((files, "allowRead", theirs + ours), (box, "filesystem", files), (settings, "sandbox", box)):
        if value:
            owner[key] = value
        else:
            owner.pop(key, None)
    return ours


def holds(have, wanted):
    """Whether `have` holds all of `wanted`, beside what the person added."""
    if isinstance(wanted, dict):
        return isinstance(have, dict) and all(holds(have.get(key), value) for key, value in wanted.items())
    if isinstance(wanted, list):
        return isinstance(have, list) and all(one in have for one in wanted)
    return have == wanted


def lacking(shell, wanted):
    """The names DDL keeps out of Codex's shell that no pattern of the `exclude` in `shell` covers, read as Codex reads it."""
    own = shell.get("exclude") if isinstance(shell, dict) else None
    own = [one.lower() for one in own if isinstance(one, str)] if isinstance(own, list) else []
    return [one for one in wanted.get("exclude", ()) if not any(fnmatch.fnmatchcase(one.lower(), pattern) for pattern in own)]


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def certificate_env(change, env, wanted, owned, action):
    """pip and uv ask macOS whom to trust, and the sandbox closes that service: it can be made to fetch any address.
    They get a list instead. What the person's shell sets stays, since these settings would override it."""
    ca, mac = change.ca, sys.platform == "darwin"
    if mac:
        body = None if action == "uninstall" else certificates()
        ca.about = "what pip and uv check addresses against: the certificates macOS comes with, and those your Mac trusts"
        ca.look(body, action, change.check)
        if body is None and action == "install":
            change.notes.append("macOS did not say which certificates it trusts: " + (
                f"{ca.path.name} is not renewed" if os.path.lexists(ca.path) else
                "pip and uv may refuse addresses in Claude Code until `ddl_gate.py setup install`, which an agent types and "
                "you click on, makes the list"))
    path = str(ca.path)
    theirs = {name for name in ("SSL_CERT_FILE", "PIP_CERT") if os.environ.get(name, path) != path}
    if "REQUESTS_CA_BUNDLE" in os.environ:  # pip reads it only without PIP_CERT
        theirs.add("PIP_CERT")
    for name in CA_ENV:
        if wanted[name].endswith("/" + ca.path.name):
            wanted[name] = path  # nothing expands ~ here
        if action != "uninstall" and (name in theirs or not (ca.data or mac and os.path.lexists(ca.path))):
            del wanted[name]
            if action == "install" and isinstance(env, dict) and owned.get("env." + name) == digest(env.get(name)):
                del env[name], owned["env." + name]


def json_settings(change, settings, wanted, action):
    """Track individual settings, never the contents of the user's sandbox. A changed or
    deleted value is no longer ours, even across reinstalls."""
    raw = change.read()
    owned = {} if raw is None else json.loads(raw)
    if raw is not None and (not isinstance(owned, dict) or not owned or
                            any(not (k.startswith("sandbox.") or k in ["env." + name for name in (NPM_CONFIG, *CA_ENV)])
                                or not isinstance(v, str) or not re.fullmatch("(?:prefix:)?[a-f0-9]{64}|kept|removed", v)
                                for k, v in owned.items())):
        raise ValueError("unrecognized receipt")
    # A partially retained sandbox is different from a pre-existing one. Only put back
    # settings we took out ourselves, and only if the user has not since supplied them.
    removed = {k: v for k, v in owned.items() if v == "removed" or v.startswith("prefix:")}
    owned = {k: v for k, v in owned.items() if k not in removed}
    new_sandbox = "sandbox" not in settings and not any(k.startswith("sandbox.") for k in owned)

    def visit(target, defaults, prefix):
        for key, value in defaults.items():
            name = prefix + key
            if isinstance(value, dict):
                child = target.get(key, {})
                if not isinstance(child, dict):
                    change.check.append(name)
                    continue
                previous = bool(child)
                visit(child, value, name + ".")
                if action == "install" and child:
                    target[key] = child
                if action == "uninstall" and previous and not child:
                    del target[key]
                continue
            # A person can append a domain without taking ownership of the original list.
            current = target.get(key)
            if (action == "install" and isinstance(value, list) and isinstance(current, list)
                    and removed.get(name) == "prefix:" + digest(current)):
                # Restore the defaults only if the retained list is still the one we left.
                target[key] = value + current
                owned[name] = digest(value)
                change.check.append(name)
                continue
            if (isinstance(value, list) and isinstance(current, list) and len(current) > len(value)
                    and digest(current[:len(value)]) == owned.get(name)):
                if action == "uninstall":
                    del current[:len(value)]
                    removed[name] = "prefix:" + digest(current)
                change.check.append(name)
                continue
            if name in owned and (key not in target or digest(current) != owned[name]):
                owned[name] = "kept"
            if action == "uninstall":
                if name in owned and owned[name] != "kept":
                    del target[key]
                    if name.startswith("sandbox."):
                        removed[name] = "removed"
                elif name in owned:
                    change.check.append(name)
                continue
            missing = new_sandbox or (removed.get(name) == "removed" and key not in target)
            if key == NPM_CONFIG:
                missing = change.npm.free and not any(k.lower() == NPM_CONFIG for k in target)
                if any(k.lower() == "npm_config_min_release_age" for k in target):
                    change.check.append("env.npm_config_min_release_age (existing value kept)")
            elif key in CA_ENV:
                missing = change.ca.free and key not in target
            if action == "install" and owned.get(name) != "kept" and (name in owned or missing):
                target[key] = value
                owned[name] = digest(value)
            if digest(target.get(key)) != digest(value):
                change.check.append(name)

    if action == "uninstall" and change.opened:
        allow_env(settings, change.opened, [])
    certificate_env(change, settings.get("env"), wanted["env"], owned, action)
    visit(settings, wanted, "")
    change.npm.settle(settings.get("env"), action, change.check, wanted["env"][NPM_CONFIG])
    change.ca.settle(settings.get("env"), action, change.check)
    box = wanted["sandbox"]
    change.hides = holds(settings.get("sandbox"), {"enabled": True, "credentials": box["credentials"],
                                                   "filesystem": {"denyRead": box["filesystem"]["denyRead"]}})
    if action == "uninstall":  # no install puts them back
        owned = {}
    if action != "doctor":
        change.update(raw, json.dumps(owned, sort_keys=True) + "\n" if owned else None)


def block(name, body):
    """The checksum identifies an unchanged older fragment even after the template changes."""
    body = body.strip() + "\n"
    leading = "" if name == "default" else "\n"
    return f"{leading}{MARK}: {name} {digest(body)}\n{body}{MARK}: end {name}\n"


def installed_block(text, name):
    start = ("" if name == "default" else "\n") + f"{MARK}: {name} "
    if text.count(start) != 1:
        return ""
    _, _, tail = text.partition(start)
    _, _, body = tail.partition("\n")
    body, end, _ = body.partition(f"{MARK}: end {name}\n")
    if not end:
        return ""
    found = block(name, body)
    return found if found in text else ""


def separate_additions(text, name, original, wanted=None):
    """A TOML writer may append keys or a new table just inside the end comment, also of an older fragment: its checksum
    says where it ended. Move only that comment, and not when that fragment is the `wanted` one. remove_block still
    checks that all added settings survive."""
    start, end = ("" if name == "default" else "\n") + f"{MARK}: {name} ", f"{MARK}: end {name}\n"
    if text.count(start) != 1 or text.count(end) != 1:
        return text
    before, _, tail = text.partition(start)
    checksum, _, tail = tail.partition("\n")
    inside, found, after = tail.partition(end)
    lines = inside.splitlines(keepends=True)
    kept = next((n for n in range(1, len(lines)) if digest("".join(lines[:n])) == checksum), None) if found else None
    fragment = block(name, "".join(lines[:kept])) if kept else wanted
    if fragment == wanted:
        return text
    candidate = before + fragment + "".join(lines[kept:]) + after
    return candidate if tomllib.loads(candidate) == original else text


def profile(text, include_npm, named):
    """The root assignment must precede the user's first table. The two tables go last."""
    switch, first, rest = text.split("\n", 2)
    policy, header, shell = rest.partition("[shell_environment_policy]")
    if not header or set(tomllib.loads(first)) != {"default_permissions"} or not SWITCH.fullmatch(switch + "\n"):
        raise ValueError("unexpected template")
    if not include_npm:
        shell = re.sub(rf"(?m)^{NPM_CONFIG} .*\n", "", shell)
    if not named:  # an enabled network without the switch reaches every address
        policy = policy.replace("enabled = true", "enabled = false")
    return block("default", first), block("permissions", policy), block("environment", header + shell)


def named_only(config):
    """Whether Codex keeps programs to the listed names. The switch may also be a table of its own."""
    features = config.get("features")
    switch = features.get("network_proxy") if isinstance(features, dict) else None
    return switch is True or isinstance(switch, dict) and switch.get("enabled") is True


def switch_on(text, switch):
    """Set the switch unless the person set it either way. A second [features] would make the file unreadable to Codex."""
    config = tomllib.loads(text)
    features = config.setdefault("features", {})
    if isinstance(features, dict) and "network_proxy" not in features:
        features["network_proxy"] = True
        inside = re.sub(r"(?m)^\[features\].*\n", lambda header: header[0] + switch.partition(".")[2], text, count=1)
        for candidate in (switch + text, inside):
            try:
                if tomllib.loads(candidate) == config:
                    return candidate
            except ValueError:
                pass
    return text


def add_block(text, prefix, suffix, values):
    """Only add a complete table. In particular, an inline table cannot be extended."""
    candidate = prefix + text + suffix
    try:
        result = tomllib.loads(candidate)
    except ValueError:
        return text
    original = tomllib.loads(text)
    for key, value in values.items():
        if key == "permissions":
            current = original.setdefault(key, {})
            if not isinstance(current, dict) or "ddl" in current:
                return text
            current.update(value)
        elif key in original:
            return text
        else:
            original[key] = value
    return candidate if result == original else text


def remove_block(text, prefix, suffix, values):
    """A later edit, even one after the closing comment in the same table, must survive.
    Reconstruct the installed document from the proposed remainder before accepting it."""
    if (suffix and text.count(suffix) != 1) or (prefix and text.count(prefix) != 1):
        return text
    candidate = text.replace(prefix, "", 1).replace(suffix, "", 1)
    try:
        restored = add_block(candidate, prefix, suffix, values)
        if restored != candidate and tomllib.loads(restored) == tomllib.loads(text):
            return candidate
    except ValueError:
        pass  # removing the section would leave invalid TOML
    return text


def without_lines(text, ours):
    """The text without DDL's own lines in the marked environment tables a person added to: what they wrote there stays."""
    start, end = f"{MARK}: environment ", f"{MARK}: end environment\n"
    if text.count(start) != 1 or text.count(end) != 1:
        return text
    head, _, tail = text.partition(start)
    inside, _, after = tail.partition(end)
    wanted, kept, table = tomllib.loads(text), [], ()
    for line in inside.splitlines(keepends=True)[1:]:
        opened = re.match(r"\s*\[([^\[\]]+)\]", line)
        if opened:
            table = tuple(tomllib.loads(line))[:1] + (("set",) if opened[1].strip() == f"{SHELL}.set" else ())
        try:
            (name, value), = tomllib.loads(line).items() if not opened else ((None, None),)
        except ValueError:  # an empty line, a comment, or one of a value that goes over several
            name = value = None
        mine = ours[SHELL]["set"] if table == (SHELL, "set") else ours[SHELL] if table == (SHELL,) else {}
        if name is not None and name != "set" and name in mine and mine[name] == value:
            place = wanted[SHELL]["set"] if table == (SHELL, "set") else wanted[SHELL]
            place.pop(name, None)
        elif not re.match(r"# (?:The line above also|their count and no|Caches of the sandbox's own)", line):
            kept.append(line)
    if not wanted[SHELL].get("set", True):
        del wanted[SHELL]["set"]
        kept = [line for line in kept if line.strip() != f"[{SHELL}.set]"]
    if set(wanted[SHELL]) <= {"set"}:
        kept = [line for line in kept if line.strip() != f"[{SHELL}]"]
        if not wanted[SHELL]:
            del wanted[SHELL]
    candidate = head + start + inside.partition("\n")[0] + "\n" + "".join(kept) + end + after
    try:
        return candidate if tomllib.loads(candidate) == wanted else text
    except ValueError:
        return text


def toml_settings(change, template, action):
    if not tomllib:
        change.npm.action = None
        change.check.append("config.toml (requires Python 3.11, current restrictions may remain)")
        return
    try:
        raw = change.read()
        have = tomllib.loads(raw or "")
    except (ValueError, OSError, RecursionError):
        change.npm.action = None
        change.check.append("config.toml (linked, unreadable or invalid, unchanged, restrictions may remain)")
        return
    text = raw or ""
    # If every fragment disappears between updates, the file itself can no longer
    # distinguish a deliberate opt-out from a first install.
    receipt = change.receipt
    installed = os.path.lexists(receipt)
    if installed:
        if (receipt.is_symlink() or not receipt.is_file() or receipt.stat().st_size != len(PROFILE_RECEIPT)
                or receipt.read_bytes() != PROFILE_RECEIPT):
            change.check.append(receipt.name + " (unrecognized file kept)")
        elif action == "uninstall":
            change.receipt_action = "remove"
        if action == "install" and MARK not in text:
            change.check.append("config.toml (removed settings stay off, uninstall and reinstall to restore them)")
            return
    npm_path = tomllib.loads(template)[SHELL]["set"][NPM_CONFIG]
    switch = template.partition("\n")[0] + "\n"
    named = named_only(tomllib.loads(switch_on(text, switch) if action == "install" else text))
    root, permissions, shell = profile(template, change.npm.free, named)
    policy = tomllib.loads(root + permissions)
    environment = tomllib.loads(shell)
    created = f"{MARK}: new file\n"
    inherited = [name for name in LEGACY if name in have]
    if action != "doctor":
        for name, fragment in (("default", root), ("permissions", permissions), ("environment", shell)):
            text = separate_additions(text, name, have, fragment if action == "install" else None)
        # Remove just the old, unchanged parts. Reuse the same install logic for an upgrade.
        old = installed_block(text, "default")
        table = installed_block(text, "permissions")
        env = installed_block(text, "environment")
        if action == "uninstall":
            # Remove unchanged blocks independently. A profile may contain user edits.
            if old:
                text = remove_block(text, old, "", tomllib.loads(old))
            # Selected by an edited line. Without DDL's mark on the profile, one of that name is the person's own.
            if f"{MARK}: permissions " in text and tomllib.loads(text).get("default_permissions") == "ddl":
                head = re.split(r"(?m)(?=^\s*\[)", text, maxsplit=1)[0]
                text = re.sub(r"""(?m)^(\s*default_permissions\s*=\s*)["']ddl["']""", r'\1":workspace"', head) + text[len(head):]
            if table and tomllib.loads(text).get("default_permissions") != "ddl":
                text = remove_block(text, "", table, tomllib.loads(table))
        elif old and table and not inherited and (old, table) != (root, permissions):
            text = remove_block(text, old, table, tomllib.loads(old + table))
        if env and (action == "uninstall" or env != shell):
            text = remove_block(text, "", env, tomllib.loads(env))
        if action == "uninstall":
            text = without_lines(text, environment)
            text = SWITCH.sub("", text, count=1)
            if text != raw and text.startswith(created):
                text = text[len(created):]
                if not text:
                    change.update(raw, None)
                    return
            if MARK in text:
                change.check.append("config.toml (edited settings kept)")
                # Hand the edited tables back to the user. Stale markers would make a
                # later install treat the removed tables as intentional deletions.
                clean = re.sub(r"(?m)^# DDL sandbox: (?:end (?:default|permissions|environment)|"
                               r"(?:default|permissions|environment) [a-f0-9]{64})\n", "", text)
                if tomllib.loads(clean) == tomllib.loads(text):
                    text = clean
            remaining = tomllib.loads(text)
            # Codex requires a selector when profiles remain. One the person added to stays in the file, out of use: Codex
            # then works by the profile it comes with, which DDL's was made from.
            if remaining.get("permissions") and "default_permissions" not in remaining:
                text = 'default_permissions = ":workspace"\n' + text
                change.check.append("[permissions] of config.toml (no longer selected)")
            if remaining.get("default_permissions") == "ddl" and f"{MARK}: permissions " in (raw or ""):
                change.check.append("config.toml still selects ddl (file or network restrictions may remain)")
            retained = remaining.get(SHELL)
            if isinstance(retained, dict):
                change.npm.settle(retained.get("set"), action, change.check, npm_path)
                if installed and "ignore_default_excludes" in retained:
                    change.check.append("config.toml still sets shell environment filtering")
            change.update(raw, text if raw is not None else None)
            return
    if action == "install":
        # With an installation still marked, a missing section can be a deliberate deletion.
        # Do not recreate it or append a second set of markers around a user's edit.
        if not inherited and (MARK not in (raw or "") or (old and table)):
            text = add_block(text, root, permissions, policy)
        if MARK not in (raw or "") or env:
            text = add_block(text, "", shell, environment)
        config = tomllib.loads(text)
        if named and f"{MARK}: default" in text and "ddl" in config.get("permissions", {}):
            text = switch_on(text, switch)
        if raw is None:
            text = created + text
        if not installed and MARK in text:
            change.receipt_action = "create"
        change.update(raw, text)
        have = tomllib.loads(text)
    change.check.extend(inherited)
    if have.get("default_permissions") != policy["default_permissions"]:
        change.check.append("default_permissions")
    profiles = have.get("permissions")
    if not isinstance(profiles, dict) or profiles.get("ddl") != policy["permissions"]["ddl"]:
        change.check.append("permissions.ddl")
    change.hides = have.get("default_permissions") == "ddl" and isinstance(profiles, dict) \
        and holds(profiles.get("ddl"), {"filesystem": policy["permissions"]["ddl"]["filesystem"]}) \
        and not any(name in have for name in LEGACY) \
        and holds(have.get(SHELL), {"ignore_default_excludes": environment[SHELL]["ignore_default_excludes"]}) \
        and not lacking(have[SHELL], environment[SHELL])
    if have.get("default_permissions") == "ddl" and not named_only(have):
        network = profiles["ddl"].get("network") if isinstance(profiles, dict) and "ddl" in profiles else None
        change.check.append("features.network_proxy (not on: " + (
            "every address can be reached)" if isinstance(network, dict) and network.get("enabled") else "no network)"))
    if have.get(SHELL) != environment[SHELL]:
        missing = lacking(have.get(SHELL), environment[SHELL])
        change.check.append(SHELL + (f" (its exclude lacks {', '.join(missing)})" if missing else ""))
    if isinstance(have.get(SHELL), dict):
        change.npm.settle(have[SHELL].get("set"), action, change.check, npm_path)


def plan(base, source, settings, action):
    """Apply the JSON portion to a proposed merge only. Defer all I/O that changes a file."""
    separate = source.suffix == ".toml"
    change = Change(base / ("config.toml" if separate else "ddl-ice.json"))
    change.off = WINDOWS and action != "uninstall"
    if change.off:
        return change
    try:
        # uv takes the name of its cache as it stands, with no ~ for the home directory.
        template = source.read_text(encoding="utf-8").replace('"~/.cache/ddl/uv"', json.dumps(str(base.parent / ".cache/ddl/uv")))
        change.opened = opened(base)
        change.npm_defaults(action)
        if separate:
            toml_settings(change, template, action)
        else:
            json_settings(change, settings, json.loads(template), action)
    except (ValueError, RecursionError, OSError):
        change.problem = "cannot safely read or merge the sandbox settings"
    return change
