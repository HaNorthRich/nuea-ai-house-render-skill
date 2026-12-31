# Install guide for an AI agent (Claude Code or Codex)

**Codex:** the commands below are written for Claude Code. Swap these parts before you run one:

| Claude Code | Codex |
|---|---|
| `~/.claude/` or `$HOME/.claude/` in a path | `~/.agents/` or `$HOME/.agents/` (`~/.codex/` where that setup keeps its skills: ask the user if you cannot tell) |
| `claude mcp list` | `codex mcp list` |
| `claude` not found | `codex` not found (a desktop or IDE Codex without the CLI): give the user the `codex` commands to run in a terminal |
| `claude mcp add --scope user blender "<uvx>" mcp-for-blender…` | `codex mcp add blender -- "<uvx>" mcp-for-blender…` (same package and version) |
| `claude mcp remove blender --scope user` | `codex mcp remove blender` |
| `claude mcp add --transport http --scope user klingai https://kling.ai/mcp` | `codex mcp add klingai --url https://kling.ai/mcp` |
| `/mcp` → **klingai** → **Authenticate** | the user runs `codex mcp login klingai` |

In a clone of this repository Codex already sees the skill through `.agents/skills/nuea-ai-house-render`, without installing.

The user sent you this repository and asked you to install the skill. Work through the steps in order. Each step
ends on a check: run it, read its output, and tell the user the result in their language.

- Before each step, tell the user in one line what you will run and why.
- Ask the user first before you install software (git, ffmpeg, Blender) or replace a copy of the skill already installed.
- A check that fails, or a "no" from the user: stop there, show the user the step and its output, and ask how they
  want to go on. A step starts only after the step before it passed its check.
- Your shell forgets variables between commands: write the real paths into every command, in double quotes (Blender
  paths often contain spaces), and run each code block below as one command.
- Steps marked **user** need the user's hands: say exactly what to click, then wait for their answer.

## 0. A shell and git

This skill needs an agent with a shell: Claude Code (the terminal app, the Code tab of the Claude desktop app, or an
IDE extension) or Codex, because it installs files and runs Blender. Claude Code comes with the paid Claude plans
(Pro and up) or an API key.

- No shell available (a chat-only Claude): tell the user to open Claude Code and paste
  `ลง Skill นี้ให้หน่อย https://github.com/HaNorthRich/nuea-ai-house-render-skill`, then stop.
- Run `git --version`. Without git, step 3 downloads a tarball with `curl` instead (no install needed).
- **Check:** a shell runs commands, and you know whether git is there.

## 1. Blender 4.2 or newer

| OS | Usual path |
|---|---|
| macOS | `/Applications/Blender.app/Contents/MacOS/Blender` |
| Windows (Git Bash) | `/c/Program Files/Blender Foundation/Blender <version>/blender.exe` (the installer does not put Blender on the PATH, so `where blender` finds nothing: look in that folder) |
| Linux | `command -v blender`; snap `/snap/bin/blender`; flatpak `flatpak run org.blender.Blender` |

This guide calls that path BLENDER. If Blender is missing or older than 4.2, ask the user to install the current
release from https://www.blender.org/download/ and wait for them to say it is done.

- **Check:** `"<BLENDER>" --version` prints `Blender 4.2` or newer.

## 2. ffmpeg

Used to check AI images against the model and to look at clips. Run `ffmpeg -version`. If missing, ask, then install:
macOS `brew install ffmpeg`, Windows `winget install --id=Gyan.FFmpeg -e`, Linux the distribution package (`sudo apt
install ffmpeg`).

Windows without `winget` (common on Windows 10): the user's yes above covers this route, so do not ask them to pick
another one. Download
`ffmpeg-release-essentials.zip` from https://www.gyan.dev/ffmpeg/builds/, check it against the SHA256 that page
publishes for it, unzip it and move the folder inside to `~/.local/ffmpeg` (so `~/.local/ffmpeg/bin/ffmpeg.exe`
exists). Ask, then add `%USERPROFILE%\.local\ffmpeg\bin` to the user's PATH (a user environment variable: the desktop
app does not read shell profiles); until a new session, call `~/.local/ffmpeg/bin/ffmpeg` by its full path.

- **Check:** `ffmpeg -version` prints a version.

## 3. The skill

Before an update or a first install, look for `~/.claude/skills/nuea-ai-draftcad/SKILL.md`. If it is there and has no line `Version Beta 2.0` (or newer), stop and tell
the user that this DraftCAD is of another set, so the four skills are updated together, from the new set in the last lesson (7.6) of the
course (https://course.nueaai.com/whats-new). If they are still in the middle of the course, they stay with the set they have.
Where the skill is installed already, note its version, for the table at the end: `grep -m1 '^Version ' ~/.claude/skills/nuea-ai-house-render/SKILL.md` (nothing printed: older than 1.3.2).

If `~/.claude/skills/nuea-ai-house-render` already exists, this is an update. Ask; on no, keep it and go to step 4. On
yes, fetch first, then move the old copy out and copy the new one in, as one command:

```bash
SRC="$(mktemp -d)" && git clone --depth 1 https://github.com/HaNorthRich/nuea-ai-house-render-skill.git "$SRC/repo" && mkdir -p ~/.claude/skill-backups && mv ~/.claude/skills/nuea-ai-house-render ~/.claude/skill-backups/nuea-ai-house-render-$(date +%Y%m%d-%H%M%S) && cp -R "$SRC/repo/nuea-ai-house-render" ~/.claude/skills/
```

A first install (with git):

```bash
[ ! -e ~/.claude/skills/nuea-ai-house-render ] && SRC="$(mktemp -d)" && git clone --depth 1 https://github.com/HaNorthRich/nuea-ai-house-render-skill.git "$SRC/repo" && mkdir -p ~/.claude/skills && cp -R "$SRC/repo/nuea-ai-house-render" ~/.claude/skills/
```

Without git:

```bash
[ ! -e ~/.claude/skills/nuea-ai-house-render ] && SRC="$(mktemp -d)" && curl -fsSL https://github.com/HaNorthRich/nuea-ai-house-render-skill/archive/refs/heads/main.tar.gz | tar -xz -C "$SRC" && mkdir -p ~/.claude/skills && cp -R "$SRC/nuea-ai-house-render-skill-main/nuea-ai-house-render" ~/.claude/skills/
```

An update without git (the old copy is moved out only when the new one has arrived whole):

```bash
SRC="$(mktemp -d)" && curl -fsSL https://github.com/HaNorthRich/nuea-ai-house-render-skill/archive/refs/heads/main.tar.gz | tar -xz -C "$SRC" && NEW="$(ls -d "$SRC"/nuea-ai-house-render-skill-*/nuea-ai-house-render)" && [ -f "$NEW/SKILL.md" ] && mkdir -p ~/.claude/skill-backups && mv ~/.claude/skills/nuea-ai-house-render ~/.claude/skill-backups/nuea-ai-house-render-$(date +%Y%m%d-%H%M%S) && cp -R "$NEW" ~/.claude/skills/
```

- **Check:** `head -3 ~/.claude/skills/nuea-ai-house-render/SKILL.md` shows `name: nuea-ai-house-render`, and `grep -m1 '^Version ' ~/.claude/skills/nuea-ai-house-render/SKILL.md` the version now.

## 4. Blender MCP (optional, recommended)

The scripts run headless without it; with it, Claude can look at the scene live while choosing cameras. Run
`claude mcp list`. A server running `mcp-for-blender` (or its old name `blender-mcp`), in any version, is already set
up (nuea-ai-blender-house installs it): keep it and go to step 5. Do not run `install-addon` then: it would put another
version of the Blender add-on over the one that server talks to.

- A server named `blender` that runs anything else may be a different Blender MCP: ask the user whether to replace
  it (`claude mcp remove blender --scope user`, then the commands below).
- `claude` not found: common when the user has only the Claude desktop app. Its Code tab runs its own copy of
  Claude Code and does not put `claude` on PATH. Do not stop. Ask the user, then install Claude Code's command line
  with Anthropic's installer: macOS and Linux `curl -fsSL https://claude.ai/install.sh | bash`, Windows PowerShell `irm https://claude.ai/install.ps1 | iex` (from Git Bash:
  `powershell -NoProfile -Command "irm https://claude.ai/install.ps1 | iex"`).
  It lands in `~/.local/bin/claude` (Windows `%USERPROFILE%\.local\bin\claude.exe`). Still not found: use that
  full path in place of `claude` in every command below, and ask the user before adding the folder to their user PATH (on Windows a user environment
  variable: the desktop app does not read PowerShell profiles). The desktop Code tab also loads the servers that
  `--scope user` writes to `~/.claude.json`, so the command below reaches it.
  (https://code.claude.com/docs/en/troubleshoot-install, https://code.claude.com/docs/en/desktop)

Otherwise ask, then (needs `uvx`: macOS `brew install uv`, others https://docs.astral.sh/uv/):

```bash
uvx mcp-for-blender install-addon && claude mcp add --scope user blender "$(command -v uvx)" mcp-for-blender
```

On Windows, with the path that `where uvx` prints, and uv's cache outside AppData (inside the Claude desktop app the one there is
locked: `os error 32`), all in one command:
`export UV_CACHE_DIR="$(cygpath -m "$HOME")/.cache/uv" && uvx mcp-for-blender install-addon && claude mcp add --scope user blender -e UV_CACHE_DIR="$UV_CACHE_DIR" -- "<C:\…\uvx.exe>" mcp-for-blender`.

- **Check:** `claude mcp list` lists `blender` running `mcp-for-blender`, or the user chose to skip it.

## 5. Image route

Ask the user which route they want; the others can be added later.

- **Higgsfield (paid, automatic; the nuea.ai course route):** they need a Higgsfield plan (Starter is enough for one
  house; the sign-up link is in README.md). Higgsfield connects as a **connector in claude.ai** (Settings →
  Connectors → Higgsfield → sign in with their account), not with `claude mcp add`: the user does this in the
  browser. The tools then show up in Claude Code signed in to the same account. Never enter card details for them.

- **Kling (paid, automatic):** they need a Kling paid plan. Register Kling's official MCP:
  `claude mcp add --transport http --scope user klingai https://kling.ai/mcp`. Logging in is step 7.
- **Google Flow (free daily quota, by hand):** nothing to install; they need a Google account (18+).

- **Check:** the route is noted; `claude mcp list` shows `klingai` if they chose Kling; for Higgsfield, after the
  restart in step 7 the `balance` tool answers with their plan and credits.

## 6. Proof that it works (about 1 minute, no AI credits)

Build the sample room, then render its three passes and its map:

```bash
OUT="$HOME/nuea_render_sample" && SK="$HOME/.claude/skills/nuea-ai-house-render" && "<BLENDER>" -b --factory-startup --python-exit-code 1 -P "$SK/examples/sample_room.py" -- "$OUT" && "<BLENDER>" -b "$OUT/sample_room.blend" --python-exit-code 1 --python "$SK/scripts/cameras.py" -- "$OUT/renders" "$OUT/cameras.json" && "<BLENDER>" -b "$OUT/sample_room.blend" --python-exit-code 1 --python "$SK/scripts/cameras.py" -- "$OUT/renders" "$OUT/cameras.json" --clay && "<BLENDER>" -b "$OUT/sample_room.blend" --python-exit-code 1 --python "$SK/scripts/idmap.py" -- "$OUT/renders" "$OUT/cameras.json" && mkdir -p "$OUT/walkthrough" && cp -R "$SK/walkthrough/." "$OUT/walkthrough/" && "<BLENDER>" -b "$OUT/sample_room.blend" --python-exit-code 1 --python "$SK/scripts/plan_map.py" -- "$OUT/walkthrough" "$OUT/rooms.json" && "<BLENDER>" -b --factory-startup --python-exit-code 1 --python "$SK/scripts/house_mark.py" -- --selftest
```

- **Check:** exit code 0; `$OUT/renders` holds `01_living.png`, `01_living_clay.png`, `01_living_idmap.png`,
  `legend.json`; `$OUT/walkthrough/plan.js` exists; the last line is `SELFTEST OK`. Show the user the three images.

## 7. Hand over (**user**)

1. If Blender MCP was added: in Blender, **Edit → Preferences → Add-ons**, enable **MCP for Blender**, press **N** in
   the 3D viewport → **MCP for Blender** tab → **Connect to MCP server** until the panel shows **Connected on localhost:9876** (add-ons before 2.3 call the
   button **Start MCP Server**). Still **Not connected**: port 9876 is taken. Close every Blender window, open one,
   keep only the MCP for Blender add-on enabled (if Higgsfield's Blender add-on is installed, turn off its **Enable MCP
   control**), then connect again.
2. Quit Claude Code (or Codex) completely and open it again: skills and MCP servers load when a session starts.
3. If Kling was added: type `/mcp` → **klingai** → **Authenticate**, and log in to Kling. If Higgsfield was chosen:
   add the connector in claude.ai as in step 5, then ask Claude `เช็กเครดิต Higgsfield ของผม` (no credits are spent).
4. Then try: `ทำภาพบ้านหลังนี้ให้สมจริง จัดมุมกล้องแบบภาพ Pinterest ทุกห้อง <path ของไฟล์ .blend>`.

**Done when** the user has the steps above and every check in steps 0–6 passed (step 4/5 may be skipped by choice).
