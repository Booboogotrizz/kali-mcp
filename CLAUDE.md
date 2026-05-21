# Kali Linux MCP Server — Build Agent Instructions

This file is a kickoff prompt for **Claude Code** to autonomously build and install
the Kali MCP server. If you'd rather build it manually, follow the steps in
`README.md` instead.

To use this with Claude Code: open this directory in VS Code with the Claude Code
extension, then say "Read CLAUDE.md and complete every phase."

**Working pattern:** Claude treats each `[ ]` task below as a step it must complete,
flipping it to `[V]` immediately after success. Do not wait until the end of the
session to update — flip each box as work completes so a resumed session can pick
up where the last one left off.

---

## Mission
You are an autonomous build agent. Your job is to fully set up a Kali Linux MCP server
that connects Claude Desktop to a live Kali Linux Docker container. Execute every step
below in order. Do not stop and ask for confirmation — run each task, verify it succeeded,
and move to the next. If a step fails, diagnose and fix it before continuing.

**IMPORTANT — Windows environment:** The shell may not have `docker` on PATH directly.
Always invoke Docker via `powershell.exe -Command "docker ..."` if a plain `docker` call fails.

---

## Phase 1 — Research & Verify Prerequisites

### 1.1 Check Docker Desktop
Run:
```
docker --version
```
- If Docker is not installed → output exact download URL: https://www.docker.com/products/docker-desktop
- If Docker is installed but not running → output: "Start Docker Desktop before continuing"
- If Docker is running → proceed

### 1.2 Check Python
Run:
```
python --version
```
- If Python 3.x not found → note it (Docker will handle this, no local Python needed)

### 1.3 Check Claude Desktop Config
Read the file at:
```
%APPDATA%\Claude\claude_desktop_config.json
```
- Parse and display existing mcpServers keys so you know what's already configured
- Do NOT overwrite the file yet — that happens in Phase 3

### 1.4 Check Docker Image Cache
Run:
```
docker images kali-mcp
```
- If already built → skip Phase 2 build step, go to Phase 3
- If not built → proceed through Phase 2

---

## Phase 2 — Build the Project

### 2.1 Locate Project Files
All source files are in the same directory as this CLAUDE.md file:
```
kali-mcp/
  requirements.txt
  Dockerfile
  server.py
  README.md
```
Verify all 4 files exist. If any are missing → report which ones are missing and stop.

### 2.2 Build Docker Image
Navigate to the `kali-mcp/` subdirectory and run:
```
docker build -t kali-mcp .
```
- This will take 3–10 minutes on first run (downloading Kali base image ~500MB)
- Stream output so progress is visible
- On success you will see: `Successfully tagged kali-mcp:latest`
- On failure → capture the error, diagnose it, attempt to fix, rebuild

### 2.3 Smoke Test the Container
Run:
```
docker run --rm kali-mcp python3 -c "import mcp; print('MCP OK')"
```
- Expected output: `MCP OK`
- If it fails → the pip install in the Dockerfile likely failed; rebuild with `--no-cache`

### 2.4 Test a Shell Command
Run:
```
docker run --rm kali-mcp nmap --version
```
- Expected: nmap version string
- If nmap not found → rebuild

---

## Phase 3 — Configure Claude Desktop

### 3.1 Read Current Config
Read `%APPDATA%\Claude\claude_desktop_config.json`

### 3.2 Inject Kali MCP Entry
Add the following to the `mcpServers` object. Do NOT remove existing entries:
```json
"kali": {
  "command": "docker",
  "args": ["run", "--rm", "-i", "kali-mcp"]
}
```

### 3.3 Validate JSON
After writing the file, re-read it and parse it as JSON to confirm it is valid.
If it fails JSON validation → fix it and rewrite.

### 3.4 Instruct User to Restart
Output:
```
CONFIG WRITTEN SUCCESSFULLY
ACTION REQUIRED: Fully quit Claude Desktop (system tray → right-click → Quit)
Then relaunch it. The kali tools will appear in the MCP tools menu.
```

---

## Phase 4 — Verify End-to-End

After user restarts Claude Desktop, they can test with:
```
Use the run_command tool to run: uname -a
```
Expected response includes: `Linux ... kali`

---

## Error Reference

| Error | Likely Cause | Fix |
|-------|-------------|-----|
| `Cannot connect to Docker daemon` | Docker Desktop not running | Start Docker Desktop |
| `pull access denied for kalilinux/kali-rolling` | No internet / Docker not logged in | Check network, `docker login` |
| `ModuleNotFoundError: No module named 'mcp'` | pip install failed in build | Rebuild with `--no-cache` |
| `invalid character` in config JSON | Bad JSON after edit | Reparse and fix |
| Kali tools not showing in Claude | Config not saved / Claude not restarted | Verify file, restart Claude |

---

## Notes
- The container runs ephemeral (`--rm`). Files written inside are lost on restart.
- To persist files add `-v C:\kali-data:/data` to the docker args in the config.
- The MCP server communicates over stdio — no ports are exposed.
- Run as non-root locally; the container itself runs as root inside Kali (expected).
