// DDL in OpenCode. OpenCode runs no command of ours before a tool, so this plugin does: in a folder that runs as Sonata
// or Symphony it gives every tool call to DDL's gate, in the words Claude Code uses, and refuses what the gate refuses.
// It also keeps the record the gate reads a person's answers from, and wherever DDL runs, Aria included, it shows the person
// which sentences of the design a correction changed. In every other folder it does nothing.
import { execFile, execFileSync, spawn } from "node:child_process"
import { appendFileSync, existsSync, mkdirSync, readFileSync } from "node:fs"
import { homedir } from "node:os"
import { basename, dirname, isAbsolute, join, resolve, sep } from "node:path"
import { randomUUID } from "node:crypto"

const home = homedir()
const config = process.env.OPENCODE_CONFIG_DIR || join(process.env.XDG_CONFIG_HOME || join(home, ".config"), "opencode")
const gate = join(config, "ddl", "hooks", "ddl_gate.py")
const python = process.platform === "win32" ? "python" : "python3"
const store = process.env.DDL_GATE_GRANT_DIR || join(process.env.XDG_STATE_HOME || join(home, ".local", "state"), "ddl-gate")
const records = join(resolve(store), "opencode")

const SECONDS = 30 // the longest a call waits for the gate, as in Claude Code
// What only reads: all that runs while a question waits, or while the gate gives no answer.
const READS = new Set(["read", "grep", "glob", "list", "skill", "webfetch", "websearch", "question", "todowrite", "todoread"])
const OWN = /^\s*ddl\s+(show|record|take|words|new)\b/
// One of them beside another command or inside one (`time ddl …`, `(ddl …)`), once what stands in quotes is left out.
const QUOTED = /"(?:\\[\s\S]|[^"\\])*"|'[^']*'/g
const beside = (command) => {
  const bare = command.trim().replace(QUOTED, "q")
  return OWN.test(bare) ? /[;&|\n]/.test(bare) : /(^|[;&|({\n]|\btime|\b\w+=\S*)\s*ddl\s+(show|record|take|words|new)\b/.test(bare)
}
// A model that looks for `ddl` finds none, since only this plugin reads it, and stopped there. A search for a file of the
// project's own (`ddl.sql`) and a text that names it in quotes are none of that.
const FINDS = /(^|[;&|(\n])\s*find\s[^;&|\n]*-i?name\s+["']?\*?ddl(_gate[\w.]*)?\*?(["'\s]|$)/
const ASKS = /(^|[;&|(\n])\s*((which|whereis|where|type|command\s+-[vV])\s+(-\w+\s+)*ddl(?![\w.-])|ddl(\s+(-\S+|help))?\s*($|[;&|)\n]))/
const looks = (command) => FINDS.test(command) || ASKS.test(command.replace(QUOTED, "q"))
const HERE = "DDL: `ddl` is here, though no search finds it. Type the call itself, alone: `ddl show -m \"…\" --try \"…\"`, or the one your page names. Leave the search out of your command."
const ALONE = "DDL: type `ddl …` as a command of its own, with nothing before or after it. To run it in another folder, give that folder as `workdir`."
const QUOTES = "DDL: put each text of `ddl …` in quotes, closed again, with nothing outside them: `ddl show -m \"…\" --try \"…\"`."
const WAITS = "DDL: a question waits for the person's answer. Write nothing and run nothing until they choose."
const FORGOTTEN = "DDL: this question is not at hand any more. Type `ddl show -m \"…\" --try \"…\"` again, and ask with the ID it prints."
// A Card's comments hold such numbers too, of other conversations: a question that quotes them asks something of its own.
// One as short as this is the number of a prepared question with a few words around it.
const NUMBER = /\b[RG]-[0-9a-f]{16}\b/g
const names = (question) => typeof question === "string" && question.length <= 80 && question.search(NUMBER) >= 0
const LEFT = "OpenCode was closed while a question of yours was open, and the person did not answer it. It is gone from their screen: ask it again before anything else, one with an ID through `ddl show` anew."
// What OpenCode writes after an answer that reached the model's limit, mostly one that was thoughts alone.
const CUT = "Your last response hit the output token limit"
const CUT_ASK = "Next: think no further. Ask now with the `question` tool, with the sentences you have, in the person's language: they correct them there."
const CUT_WRITE = "Next: think no further. Make the next call now: write one file, or one part of it, or type the `ddl` call your page names."
const ELSEWHERE = "DDL: this conversation builds its Card in another folder. Write there, or give a relative path, which goes there: "
const SILENT = "DDL: the gate gave no answer, so nothing is written. Say so to the person, with this reason: "

// What stands behind `ddl <word>`, as the shell gets it: every word as it was typed. Between double quotes a shell runs what
// stands in backquotes or `$(…)`, and a model writes "Open it with `node server.mjs`" meaning the words. Null where no words
// can be read: a quote left open, or a sign of the shell's outside quotes.
function literal(rest) {
  const words = []
  let word = null
  for (let at = 0; at < rest.length; at++) {
    const sign = rest[at]
    if (/\s/.test(sign)) {
      if (word !== null) words.push(word)
      word = null
    } else if (sign === "'" || sign === '"') {
      word ??= ""
      for (at++; at < rest.length && rest[at] !== sign; at++) {
        if (sign === '"' && rest[at] === "\\" && /["\\$`]/.test(rest[at + 1] ?? "")) at++
        word += rest[at]
      }
      if (at >= rest.length) return null
    } else if (/[;&|<>()$`\\]/.test(sign)) return null
    else word = (word ?? "") + sign
  }
  if (word !== null) words.push(word)
  return words.map((one) => (/^[\w./:=@,+-]+$/.test(one) ? one : `'${one.replaceAll("'", `'\\''`)}'`)).join(" ")
}

// OpenCode may be opened with a configuration folder of its own, where `gh` finds no sign-in: the gate's own calls then use
// the person's usual one.
function signedIn(env) {
  const usual = join(home, ".config", "gh"), here = env.XDG_CONFIG_HOME && join(env.XDG_CONFIG_HOME, "gh")
  if (here && !env.GH_CONFIG_DIR && !existsSync(join(here, "hosts.yml")) && existsSync(join(usual, "hosts.yml"))) env.GH_CONFIG_DIR = usual
}

// What `start` runs as, as the gate decides it: by the nearest folder whose instruction files name DDL, up to its
// repository or the home folder. An Aria folder has no gate, whatever a folder above it says.
function runs(start) {
  for (let at = start; at && at !== home; at = dirname(at)) {
    let words = ""
    for (const name of ["AGENTS.md", "CLAUDE.md", join(".claude", "CLAUDE.md")]) {
      try {
        words += readFileSync(join(at, name), "utf8") + "\n"
      } catch {}
    }
    if (/^\s*(→|->) DDL-PROTOCOL\s*$/m.test(words)) return "gated"
    if (/^\s*(→|->) DDL-ARIA\s*$/m.test(words)) return "aria"
    if (existsSync(join(at, ".git")) || dirname(at) === at) return null
  }
  return null
}
const guarded = (start) => runs(start) === "gated"

// The numbered sentences under `## Experience` of a design, by their place, each with the indented lines that go on with it.
function sentences(path) {
  const held = new Map()
  let words = "", inside = false, part = "", at = null
  try {
    words = readFileSync(path, "utf8")
  } catch {}
  for (const line of words.split("\n")) {
    const plain = line.trim().replaceAll("**", "")
    if (/^## /.test(line)) inside = /^## Experience\s*$/.test(line)
    else if (/^### /.test(line)) part = line
    const found = inside && /^(\d+)\.\s+\S/.exec(line)
    if (found) held.set(at = `${part}\n${found[1]}`, plain)
    else if (inside && at && plain && /^\s/.test(line)) held.set(at, `${held.get(at)} ${plain}`)
    else if (plain) at = null
  }
  return held
}

// What an edit did to them, a line each: `1. before → after`, `− dropped`, `+ added`. A design that held none is a first
// draft, whose sentences were agreed on the screen just before.
function changed(before, after) {
  const old = new Set(before.values()), now = new Set(after.values()), bare = (line) => line.replace(/^\d+\. /, "")
  const lines = [], stays = (all, line) => [...all].some((one) => bare(one) === bare(line))
  for (const [at, line] of before) if (!stays(now, line)) lines.push(after.has(at) && !stays(old, after.get(at)) ? `${line} → ${bare(after.get(at))}` : `− ${line}`)
  for (const [at, line] of after) if (before.size && !stays(old, line) && !(before.has(at) && !stays(now, before.get(at)))) lines.push(`+ ${line}`)
  return lines
}

// One call of the gate: what it printed, or {silent: why} when it did not answer.
function ask(event, payload, cwd) {
  return new Promise((done) => {
    const env = { ...process.env, CLAUDE_PROJECT_DIR: cwd, CLAUDE_CODE_SESSION_ID: payload.session_id }
    delete env.CODEX_THREAD_ID
    signedIn(env)
    const words = [gate, event, "--runtime", "claude", ...(event === "pre-tool-use" ? ["--within", String(SECONDS)] : [])]
    let child, out = "", err = ""
    const late = setTimeout(() => { child?.kill("SIGKILL"); done({ silent: `it took over ${SECONDS} seconds` }) }, SECONDS * 1000)
    const end = (value) => { clearTimeout(late); done(value) }
    try {
      child = spawn(python, words, { cwd: existsSync(cwd) ? cwd : home, env, windowsHide: true })
    } catch (why) {
      return end({ silent: String(why) })
    }
    child.stdout.on("data", (part) => { out += part })
    child.stderr.on("data", (part) => { err += part })
    child.stdin.on("error", () => {})
    child.on("error", (why) => end({ silent: String(why) }))
    child.on("close", (code) => {
      if (code !== 0) return end({ silent: err.trim().split("\n").pop() || `it ended with ${code}` })
      try {
        const answer = out.trim() ? JSON.parse(out) : {}
        // A gate that could not load lets a call through and says so; without its judgment nothing is written here.
        end(/\(fail-open\)/.test(answer.systemMessage ?? "") ? { silent: answer.systemMessage.replace("; the call was allowed (fail-open)", "") } : answer)
      } catch {
        end({ silent: "what it printed cannot be read" })
      }
    })
    child.stdin.end(JSON.stringify(payload))
  })
}

// A tool call in Claude Code's names and fields, a patch in Codex's, so that the gate reads the files it writes; a tool
// with no counterpart there keeps its own.
function asClaude(tool, input, cwd) {
  const at = (path) => (typeof path === "string" ? (isAbsolute(path) ? path : resolve(cwd, path)) : path)
  if (tool === "shell") return ["Bash", { command: input.command }]
  if (tool === "write") return ["Write", { file_path: at(input.path), content: input.content }]
  if (tool === "edit") {
    return ["Edit", { file_path: at(input.path), old_string: input.oldString, new_string: input.newString, replace_all: input.replaceAll === true }]
  }
  if (tool === "patch") return ["apply_patch", { patch: String(input.patchText ?? "") }]
  if (tool === "read") return ["Read", { file_path: at(input.path) }]
  if (tool === "grep") return ["Grep", { pattern: input.pattern, path: at(input.path) }]
  if (tool === "glob") return ["Glob", { pattern: input.pattern, path: at(input.path) }]
  if (tool === "subagent") return ["Agent", { description: input.description, prompt: input.prompt, subagent_type: input.agent }]
  if (tool === "question") {
    return ["AskUserQuestion", { questions: (input.questions ?? []).map((one) => ({
      question: one.question, header: one.header, multiSelect: one.multiple === true,
      options: (one.options ?? []).map(({ label, description }) => ({ label, description })) })) }]
  }
  return [tool, input]
}

// A typed command arrives as its whole page (command.md); what the person typed is the command and what follows its last
// line.
const PAGE = /\nThey typed `\/(\w+)`: do what stands under \1\. What they typed after it, if anything:\s*([\s\S]*)$/
function asTyped(words) {
  const page = PAGE.exec(words)
  return page ? `/${page[1]} ${page[2]}`.trim() : words
}

// DDL's commands are made here and stand in no command file of OpenCode's: there, words typed or pasted after `/draft` that
// have the shape of a line it runs (an exclamation mark before a command in backquotes) would run, and nobody is asked.
const COMMANDS = ["ddl", "draft", "realize"]
const TYPED = /^---\r?\ndescription: (.*?)\r?\n---\s*([\s\S]*)$/ // what the person's list shows, and what stands below the page
const typedFile = (name) => TYPED.exec(readFileSync(join(config, "ddl", "pages", `typed-${name}.md`), "utf8"))
// Git brings a shell to Windows, which need not stand where programs are looked for.
function shell() {
  if (process.platform !== "win32") return "sh"
  try {
    const own = resolve(execFileSync("git", ["--exec-path"], { encoding: "utf8", windowsHide: true }).trim(), "..", "..", "..", "bin", "sh.exe")
    return existsSync(own) ? own : "sh"
  } catch { return "sh" }
}
// A page that broke off half-way is none: a model would go on without the rules below the break.
const pageOf = (name, cwd) => new Promise((done, failed) => execFile(shell(), [`${config}/ddl/page.sh`, name], { cwd, timeout: SECONDS * 1000, maxBuffer: 1 << 24, windowsHide: true },
  (error, out, why) => (error || !out.trim() ? failed(new Error(why.trim() || error?.message || "it is empty")) : done(out.trim()))))
function command(ctx, name) {
  let description = "DDL's page for it cannot be read; install DDL again"
  try { description = typedFile(name)[1] } catch {} // OpenCode puts out a plugin whose change of the commands fails, the guard below too
  return { name, description, execute: async ({ sessionID, prompt, delivery }) => {
    let page
    try {
      page = `${await pageOf(name, ctx.location?.directory)}\n\n${typedFile(name)[2].replace("$ARGUMENTS", () => prompt.text)}`
    } catch (error) {
      throw new Error(`/${name} did not begin, and nothing was sent: DDL's page cannot be read (${error.message}). Install DDL again.`)
    }
    await ctx.session.prompt({ ...prompt, sessionID, delivery, text: page.trim() })
  } }
}

// The names of the paths in a patch.
const PATCHED = /^(\*\*\* (?:Add File|Update File|Delete File|Move to): )(.+)$/gm
// Where a Card's work goes, in what `ddl take` prints.
const FOLDER = /^(?:Folder|フォルダ): (.+)$/m
const GATED = /ddl_gate\.py"? (?:take|show|record)\b|^gh issue view /
const TAKES = /ddl_gate\.py"? take\b/

// OpenCode sums a long conversation up and drops the rest, the page of the typed command too: how its summary begins.
const SUMMED = "<conversation-checkpoint>"
// The line from which on DDL's own call says what to do next; the last one, since `take` prints the Card's words before it.
const NEXT = /^(?:The commit is made; .*)?Next:(?: |$)|^(?:コミットは作成済みで、.*)?次にすること:/
const CALLED = /ddl_gate\.py"? (?:take|show|record)\b/

const CHANGES = "edit the sentences that change in `design.md` first, then change what was built, run it, and show it again."
const ASKED = " Next: ask them in plain words, with no tool, what to change, and end there."
const SINCE = "They answered no, and have said since what to change. Next: " + CHANGES
const OURS = "<ddl>" // how a message begins that this plugin put into the conversation: nobody typed it

const text = (result) => (typeof result?.content === "string" ? [{ type: "text", text: result.content }] : result?.content ?? []).filter((one) => one.type === "text").map((one) => one.text).join("\n")
const also = (message, more) => ({ ...message, content: [...(typeof message.content === "string" ? [{ type: "text", text: message.content }] : message.content), { type: "text", text: more }] })

export default {
  id: "ddl",
  async setup(ctx) {
    const leads = new Map() // a conversation → the one that started it, or itself
    const talks = new Map() // a lead → what is known of it here
    const calls = new Map() // a shell command → the calls of it that are about to run, each with its lead
    const places = new Map() // a tool call → the folder it runs in, for what is told once it ran
    const designs = new Map() // an edit of a design → its sentences before it
    const prepared = new Map() // the ID of a prepared question → the question as the gate prepared it
    // The first number in it that the gate gave this very conversation (`id`).
    const atHand = (input, id) => (JSON.stringify(input ?? {}).match(NUMBER) ?? []).find((ident) => prepared.get(ident)?.id === id)

    async function lead(id) {
      if (leads.has(id)) return leads.get(id)
      let at = id, place = ctx.location?.directory
      for (let depth = 0; depth < 8; depth++) {
        const found = await ctx.session.get({ sessionID: at })
        if (depth === 0) place = found?.location?.directory ?? place
        if (!found?.parentID) break
        at = found.parentID
      }
      const known = { id: at, child: at !== id, place }
      leads.set(id, known)
      return known
    }
    function talk(id) {
      if (!talks.has(id)) {
        talks.set(id, { started: false, typed: [], notes: [], told: [], asking: 0, before: existsSync(file(id)), folder: null, page: null, next: null, summed: null, still: null })
        if (talks.get(id).before) recall(id)
      }
      return talks.get(id)
    }
    const file = (id) => join(records, id + ".jsonl")
    // What a shell call printed that this plugin goes by: the question the gate prepared, and the folder of a Card.
    function heed(id, command, out) {
      for (const line of out.split("\n")) {
        if (!line.includes('"nativeRequest"')) continue
        try {
          const made = JSON.parse(line)
          const ident = made.reviewId ?? made.reportId
          if (ident && made.nativeRequest?.questions) prepared.set(ident, { ...made.nativeRequest, id })
        } catch {}
      }
      learned(id, command, out)
    }
    // OpenCode was closed and opened again: the Card's folder is read back from the conversation's record. A question that
    // was prepared before is not: the gate prepares it anew, and the model is told that the person did not answer it.
    function recall(id) {
      const ran = new Map(), open = new Set()
      for (const line of readFileSync(file(id), "utf8").split("\n")) {
        if (!line.includes("ddl_gate.py") && !line.includes('"AskUserQuestion"') && !line.includes('"isCompactSummary"') && ![...ran.keys(), ...open].some((call) => line.includes(call))) continue
        try {
          const entry = JSON.parse(line)
          for (const part of Array.isArray(entry.message?.content) ? entry.message.content : []) {
            if (part.name === "AskUserQuestion") open.add(part.id)
            if (part.type === "tool_result") open.delete(part.tool_use_id)
            if (part.type === "tool_use" && CALLED.test(part.input?.command ?? "")) ran.set(part.id, part.input.command)
            if (part.type === "tool_result" && ran.has(part.tool_use_id)) learned(id, ran.get(part.tool_use_id), entry.toolUseResult?.stdout ?? "")
          }
          if (entry.next) talks.get(id).next = entry.next
          if (entry.isCompactSummary && entry.kept) Object.assign(talks.get(id), entry.kept)
        } catch {}
      }
      if (open.size) talks.get(id).notes.push(LEFT)
    }
    // What a call of DDL's own tells about the work: the folder of a Card, and the next step.
    function learned(id, command, out) {
      const one = talks.get(id), at = TAKES.test(command) && FOLDER.exec(out)
      if (at) one.folder = at[1].trim()
      const lines = out.split("\n").filter((line) => !line.includes('"nativeRequest"')), from = lines.findLastIndex((line) => NEXT.test(line))
      if (CALLED.test(command) && from >= 0) one.next = lines.slice(from).join("\n").trim()
      // A record that was refused names no next step under that heading: its last words say what to do.
      else if (/\srecord\s/.test(command) && CALLED.test(command)) one.next = lines.findLast((line) => line.trim())?.trim() ?? one.next
    }
    // A Card is built in its own folder: a command without a folder and a relative path go there.
    function within(folder, tool, input) {
      // A model that writes the folder itself before the name means the same file.
      const at = (path) => {
        if (typeof path !== "string" || isAbsolute(path)) return path
        const whole = resolve(folder, path), twice = folder.slice(folder.lastIndexOf(`${sep}.ddl${sep}`))
        return whole === folder + twice || whole.startsWith(folder + twice + sep) ? folder + whole.slice((folder + twice).length) : whole
      }
      if (tool === "shell") return input.workdir || TAKES.test(input.command ?? "") ? input : { ...input, workdir: folder }
      if (tool === "patch") return { ...input, patchText: String(input.patchText ?? "").replace(PATCHED, (_, head, path) => head + at(path.trim())) }
      if (tool === "grep" || tool === "glob") return { ...input, path: at(input.path ?? ".") }
      return typeof input.path === "string" ? { ...input, path: at(input.path) } : input
    }
    const aims = (tool, input) => (tool === "patch" ? [...String(input.patchText ?? "").matchAll(PATCHED)].map((one) => one[2].trim()) : ["write", "edit"].includes(tool) ? [input.path] : [])
    // The design an edit is about to change, in a folder that runs DDL.
    const design = (who, one, tool, input) => {
      const path = aims(tool, input).find((path) => typeof path === "string" && basename(path) === "design.md")
      const at = path && resolve(one.folder ?? who.place, path)
      return at && runs(dirname(at)) ? at : null
    }
    // OpenCode folds a tool call away, its diff too, and a small model keeps to its thoughts what it was asked to say: so
    // what changed goes on the person's screen from here, and the model reads that it stands there.
    async function tell(who, kept) {
      const lines = changed(kept.held, sentences(kept.path))
      if (lines.length === 0) return
      try {
        await ctx.session.synthetic({ sessionID: who.id, delivery: "steer", resume: false, description: lines.join("\n"),
          text: `${OURS}\nThe person's screen shows what changed in design.md:\n${lines.join("\n")}\nGo on without waiting for an answer.\n</ddl>` })
      } catch {}
    }
    // What a summary loses: the page the conversation goes by, what stands in the folder, and the step DDL named last.
    function carried(who) {
      const one = talk(who.id), at = one.folder ?? who.place
      if (!one.page && !one.next) return null
      let files = []
      // Aria uses no Git: what a repository around its folder holds is not this conversation's work.
      if (guarded(who.place)) try {
        files = execFileSync("git", ["-C", at, ...["core.quotepath=off", "color.status=never", "status.branch=false", "status.relativePaths=true"].flatMap((one) => ["-c", one]), "status", "--short", "--untracked-files=all", "--", "."], { encoding: "utf8", timeout: 5000, stdio: ["ignore", "pipe", "ignore"] }).split("\n").filter(Boolean).map((line) => line.slice(3))
      } catch {}
      const card = one.folder && /^card-(\d+)$/.exec(basename(one.folder))?.[1]
      const stands = [`Folder: ${at}`, card ? `\`ddl take ${card}\` prints the Card's words again.` : "", files.length ? `Changed there and in no commit: ${files.slice(0, 8).join(", ")}${files.length > 8 ? ", …" : ""} (${files.length}). They are this work's: read them before you build anything again.` : "",
        one.next ? `What DDL said last:\n${one.next}` : ""].filter(Boolean).join("\n")
      return `${OURS}\nFrom DDL, not typed by the person. This conversation was summed up. What follows still holds; where the summary says otherwise, the summary is wrong.\n\n${one.page ? one.page + "\n\n" : ""}## Where the work stands\n\n${stands}\n</ddl>`
    }
    const below = (path, folder) => path === folder || path.startsWith(folder + sep)
    function write(id, cwd, entry) {
      mkdirSync(records, { recursive: true, mode: 0o700 })
      const line = { ...entry, uuid: randomUUID(), sessionId: id, cwd, timestamp: new Date().toISOString() }
      appendFileSync(file(id), JSON.stringify(line) + "\n", { mode: 0o600 })
    }
    const typed = (id, cwd, words, at) => write(id, cwd, { type: "user", origin: { kind: "human" }, message: { role: "user", content: words }, ...(at ? { typedAt: at } : {}) })
    const payload = (who, cwd, event, more) => ({
      session_id: who.id, transcript_path: file(who.id), cwd, hook_event_name: event, permission_mode: "default", ...more })
    const said = (answer) => answer?.hookSpecificOutput?.additionalContext

    // The conversation becomes known to the gate the first time the folder runs as Sonata or Symphony, which can be in
    // the middle of it; what was typed before then is written first.
    async function start(who, cwd) {
      const one = talk(who.id)
      if (one.started) return
      one.started = true
      if (one.typed.length === 0 && !one.before) write(who.id, cwd, { type: "system", subtype: "start" })
      for (const words of one.typed.splice(0)) typed(who.id, cwd, words)
      const answer = await ask("session-start", payload(who, cwd, "SessionStart", { source: one.before ? "resume" : "startup" }), cwd)
      if (said(answer)) one.notes.push(said(answer))
    }

    await ctx.session.hook("prompt", async (event) => {
      const who = await lead(event.sessionID)
      if (who.child) return
      const one = talk(who.id), words = asTyped(event.prompt.text)
      one.still = null
      if (!guarded(who.place)) {
        one.typed = [...one.typed, words].slice(-500)
        return
      }
      await start(who, who.place)
      // Asked what to change, they have said it now: a summary after this must not ask for it again.
      const since = one.next?.endsWith(ASKED) ? { next: (one.next = SINCE) } : {}
      write(who.id, who.place, { type: "user", origin: { kind: "human" }, message: { role: "user", content: words }, ...since })
      const answer = await ask("user-prompt-submit", payload(who, who.place, "UserPromptSubmit", { prompt: words }), who.place)
      if (said(answer)) one.notes.push(said(answer))
      if (one.notes.length) one.told.push({ words: event.prompt.text, note: one.notes.splice(0).join("\n\n") })
    })

    // What the gate tells the model goes with the message it was told at, in every later request in the same words, so
    // that a model on this machine reads it once; the person's screen shows only what they typed.
    await ctx.session.hook("context", (event) => {
      const one = talks.get(event.sessionID)
      for (const [at, message] of one ? event.messages.entries() : []) {
        if (message.role !== "user") continue
        const words = text(message)
        // The page alone: what stands in the folder is told anew.
        if (PAGE.test(words) && !words.startsWith(SUMMED)) one.page = words.split(/\n## (?:This folder|Now)\n/)[0].trim()
        if (words.startsWith(SUMMED) && one.summed) event.messages[at] = also(message, one.summed)
        if (words.startsWith(SUMMED) && one.still) event.messages[at] = also(event.messages[at], `<ddl>\nBefore anything else: ${one.still}\n</ddl>`)
      }
      if (one && !one.started && !one.before) {
        // Closed and opened again before the folder ran as Sonata: what was typed earlier stands in the request alone.
        const earlier = event.messages.filter((message) => message.role === "user").map((message) => asTyped(text(message))).filter((words) => words && !words.startsWith(OURS))
        if (earlier.length > one.typed.length) one.typed = earlier.slice(-500)
      }
      // Cut off in its thoughts, a small model thinks the same again: it reads the next step, in the same words at every request.
      for (const [at, message] of one?.page ? event.messages.entries() : []) {
        if (message.role === "user" && text(message).startsWith(CUT)) event.messages[at] = also(message, `<ddl>\n${/^# A Card's sentences/.test(one.page) ? CUT_ASK : CUT_WRITE}\n</ddl>`)
      }
      if (!one?.told.length) return
      let at = event.messages.length
      for (const { words, note } of [...one.told].reverse()) {
        while (--at >= 0) {
          const message = event.messages[at]
          if (message.role !== "user" || text(message).startsWith(OURS) || !text(message).includes(words)) continue
          event.messages[at] = also(message, `<ddl>\nFrom DDL's gate, not typed by the person:\n${note}\n</ddl>`)
          break
        }
      }
    })

    await ctx.tool.hook("execute.before", async (event) => {
      const who = await lead(event.sessionID), one = talk(who.id)
      // Nothing changed over several summaries: the gate said to ask the person, and a model that only reads it goes on looking.
      if (one.still && !who.child && one.asking === 0 && event.tool !== "question") throw new Error(one.still)
      // `ddl show …` is the gate's own call, short enough for a small model to type.
      if (event.tool === "shell" && beside(event.input?.command ?? "")) throw new Error(ALONE)
      if (event.tool === "shell" && OWN.test(event.input?.command ?? "")) {
        // `ddl new`, as a model typed it for a new Card, is `ddl take new`.
        const typed = event.input.command.trim().replace(/^ddl\s+new\b/, "ddl take new"), [head, word] = OWN.exec(typed), rest = literal(typed.slice(head.length))
        if (rest === null) throw new Error(QUOTES)
        // Its checks may take minutes: a call that moved to the background would lose the question it prepares.
        event.input = { ...event.input, command: `${python} "${gate}" ${word} ${rest}`.trim(), timeout: 600000, background: false }
      }
      if (one.folder && existsSync(one.folder)) {
        event.input = within(one.folder, event.tool, event.input ?? {})
        const astray = aims(event.tool, event.input).some((path) => typeof path === "string" && below(path, who.place) && !below(path, one.folder))
        if (astray) throw new Error(ELSEWHERE + one.folder)
      }
      const input = event.input ?? {}, path = design(who, one, event.tool, input)
      if (path) designs.set(event.id, { path, held: sentences(path) })
      const cwd = event.tool === "shell" && input.workdir ? resolve(who.place, input.workdir) : who.place
      places.set(event.id, cwd)
      // Whose shell it is, said only once nothing refuses the call: a refused one opens no shell.
      const opens = (command) => { if (event.tool === "shell") calls.set(command, [...(calls.get(command) ?? []), { call: event.id, id: who.id }]) }
      const targets = event.tool === "patch" ? aims("patch", input) : typeof input.path === "string" ? [input.path] : []
      if (![who.place, cwd, ...targets.map((path) => dirname(resolve(cwd, path)))].some(guarded)) return opens(input.command)
      await start(who, who.place)
      if (event.tool === "shell" && looks(input.command ?? "")) throw new Error(HERE)
      if (event.tool === "question") {
        // A question the gate prepared is asked as it was prepared, whatever the model made of it.
        const exact = prepared.get(atHand(input, who.id))
        if (!exact && (input.questions ?? []).some((one) => names(one?.question))) throw new Error(FORGOTTEN)
        if (exact) {
          event.input = { questions: exact.questions.map(({ question, header, options, multiSelect }) => ({ question, header, options, ...(multiSelect ? { multiple: true } : {}) })) }
        }
      } else if (one.asking > 0 && !READS.has(event.tool)) {
        throw new Error(WAITS)
      }
      const [name, fields] = asClaude(event.tool, event.input ?? {}, cwd)
      const child = who.child ? { agent_id: event.sessionID, agent_type: event.agent ?? "general" } : {}
      write(who.id, cwd, { type: "assistant", ...(who.child ? { isSidechain: true } : {}),
        message: { role: "assistant", content: [{ type: "tool_use", id: event.id, name, input: fields }] } })
      if (event.tool === "question") one.asking += 1
      const answer = await ask("pre-tool-use", payload(who, cwd, "PreToolUse", { tool_name: name, tool_input: fields, tool_use_id: event.id, ...child }), cwd)
      const decided = answer.hookSpecificOutput ?? {}
      const refusal = answer.silent && !READS.has(event.tool) ? SILENT + answer.silent
        : decided.permissionDecision === "deny" ? decided.permissionDecisionReason ?? "DDL: refused." : null
      if (refusal) {
        if (event.tool === "question") one.asking -= 1
        write(who.id, cwd, { type: "user", ...(who.child ? { isSidechain: true } : {}), toolUseResult: "Error: " + refusal,
          message: { role: "user", content: [{ type: "tool_result", tool_use_id: event.id, is_error: true, content: refusal }] } })
        throw new Error(refusal)
      }
      if (said(answer)) one.notes.push(said(answer))
      if (event.tool === "shell" && typeof decided.updatedInput?.command === "string") event.input = { ...event.input, command: decided.updatedInput.command }
      opens(event.input?.command)
    })

    await ctx.tool.hook("execute.after", async (event) => {
      const who = await lead(event.sessionID), one = talk(who.id), kept = designs.get(event.id)
      designs.delete(event.id)
      // OpenCode itself may have refused the call after the gate let it through.
      for (const [command, waiting] of calls) {
        const left = waiting.filter(({ call }) => call !== event.id)
        if (left.length) calls.set(command, left)
        else calls.delete(command)
      }
      if (kept && event.status === "completed") await tell(who, kept)
      if (!one.started) {
        // The command that set the folder up ran just now: what was typed before it is kept from here on.
        if (event.tool === "shell" && guarded(who.place)) await start(who, who.place)
        return
      }
      const failed = event.status !== "completed", exit = event.result?.metadata?.exit
      const cwd = places.get(event.id) ?? who.place
      places.delete(event.id)
      const out = failed ? event.error?.message ?? "" : event.tool === "shell" ? event.result?.output?.output ?? text(event.result) : text(event.result)
      const [name, fields] = asClaude(event.tool, event.input ?? {}, cwd)
      const entry = { type: "user", ...(who.child ? { isSidechain: true } : {}),
        toolUseResult: event.tool === "shell" ? { stdout: out, stderr: "", interrupted: false } : failed ? "Error: " + out : { output: out },
        message: { role: "user", content: [{ type: "tool_result", tool_use_id: event.id, content: out, ...(failed || exit ? { is_error: true } : {}) }] } }
      if (event.tool === "question") {
        one.asking = Math.max(0, one.asking - 1)
        const chosen = event.result?.output?.answers ?? event.result?.metadata?.answers
        if (!failed && Array.isArray(chosen)) {
          entry.toolUseResult = { questions: fields.questions, answers: Object.fromEntries(fields.questions.map((q, i) => [q.question, (chosen[i] ?? []).join(", ")])) }
          entry.permissionDecision = { source: "user" }
          one.still = null
          // The model named the question by its ID: it reads the choice, not the whole question again.
          const ident = atHand(event.input, who.id)
          if (prepared.has(ident)) {
            const choice = (chosen[0] ?? []).join(", "), labels = prepared.get(ident).questions[0].options.map((option) => option.label)
            const next = choice === labels[0] ? (ident.startsWith("G-") ? ` Next: \`ddl record ${ident}\`.` : "")
              : labels.includes(choice) ? ASKED
                : " These are their own words and no yes. Next: when they ask for a change, " + CHANGES
            // A summary, or OpenCode opened again, goes on from the answer, not from the question.
            entry.next = one.next = `They answered: ${choice}.${next}`
            event.result = { ...event.result, content: [{ type: "text", text: one.next }] }
          }
        }
      }
      write(who.id, cwd, entry)
      if (event.tool === "question" && entry.permissionDecision && !who.child) {
        // The gate may know the step that follows the answer: the model reads it with the answer.
        const then = said(await ask("post-tool-use", payload(who, cwd, "PostToolUse",
          { tool_name: name, tool_input: fields, tool_use_id: event.id, tool_response: entry.toolUseResult }), cwd))
        if (then) event.result = { ...event.result, content: [...(event.result.content ?? []), { type: "text", text: `<ddl>\n${then}\n</ddl>` }] }
        if (/^(?:Next: |次にすること: )/.test(then ?? "")) one.next = then
      }
      if (event.tool !== "shell") return
      heed(who.id, fields.command ?? "", out)
      if (!failed && out.includes('"nativeRequest"')) {
        // The gate's own line for this plugin is long, and the model needs none of it.
        const plain = (words) => words.split("\n").filter((line) => !line.includes('"nativeRequest"')).join("\n")
        event.result = { ...event.result, content: (typeof event.result.content === "string" ? [{ type: "text", text: event.result.content }] : event.result.content ?? []).map((part) => (part.type === "text" ? { ...part, text: plain(part.text) } : part)) }
      }
      const good = !failed && !exit
      const more = good ? { tool_response: entry.toolUseResult } : { error: out }
      const child = who.child ? { agent_id: event.sessionID, agent_type: event.agent ?? "general" } : {}
      const answer = await ask(good ? "post-tool-use" : "post-tool-use-failure",
        payload(who, cwd, good ? "PostToolUse" : "PostToolUseFailure", { tool_name: name, tool_input: fields, tool_use_id: event.id, ...more, ...child }), cwd)
      if (said(answer)) one.notes.push(said(answer))
      if (!failed && one.notes.length) {
        event.result = { ...event.result, content: [...(event.result.content ?? []), { type: "text", text: `<ddl>\n${one.notes.splice(0).join("\n\n")}\n</ddl>` }] }
      }
    })

    // The gate knows whose call a shell is by the environment, as it does in Claude Code.
    await ctx.shell.hook("create.before", (event) => {
      const waiting = calls.get(event.command) ?? []
      const id = waiting.shift()?.id
      if (waiting.length === 0) calls.delete(event.command)
      event.env.CLAUDE_CODE_SESSION_ID = id
      event.env.CODEX_THREAD_ID = undefined
      if (GATED.test(event.command)) {
        const at = { XDG_CONFIG_HOME: process.env.XDG_CONFIG_HOME, GH_CONFIG_DIR: process.env.GH_CONFIG_DIR }
        signedIn(at)
        if (at.GH_CONFIG_DIR) event.env.GH_CONFIG_DIR = at.GH_CONFIG_DIR
      }
    })

    await ctx.session.hook("compaction", async (event) => {
      const who = await lead(event.sessionID)
      if (who.child || !runs(who.place)) return
      const one = talk(who.id)
      one.summed = carried(who) ?? one.summed
      const { page, next, summed } = one
      if (!one.started) return
      // Whether the work goes on is the gate's to tell: it sees whether anything changed since the summaries before.
      const at = one.folder && existsSync(one.folder) ? one.folder : who.place
      const found = await ask("pre-compact", payload(who, at, "PreCompact", { trigger: "auto" }), at)
      one.still = said(found) ?? null
      write(who.id, who.place, { type: "user", isCompactSummary: true, kept: { page, next, summed, mark: found.mark }, message: { role: "user", content: "" } })
    })

    const made = COMMANDS.map((name) => command(ctx, name))
    await ctx.command?.transform((editor) => made.forEach((one) => editor.add(one)))

    // A question closed without an answer ends the reply and reaches no hook above.
    const stop = new AbortController()
    ;(async () => {
      try {
        for await (const event of ctx.event.subscribe({ signal: stop.signal, types: ["form.cancelled"] })) {
          const id = event.data?.sessionID
          if (id) talk((await lead(id)).id).asking = 0
        }
      } catch {}
    })()
    return () => stop.abort()
  },
}
