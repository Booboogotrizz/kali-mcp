# Kali Linux MCP Server

Gives Claude Desktop (or any MCP client) a live Kali Linux terminal via the
[Model Context Protocol](https://modelcontextprotocol.io/). Originally inspired by
NetworkChuck's "I accidentally turned Claude into a hacker" demo, this is a fully
packaged, Dockerized, automated version.

> ⚠️ **For authorized security testing only.** Use against systems you own or have
> written permission to test. The author accepts no responsibility for misuse.

---

## What you get

Four tools the model can call from any chat:

| Tool | Description |
|------|-------------|
| `run_command` | Execute any shell command inside the Kali container |
| `nmap_scan` | Convenience wrapper for `nmap -sV` against a target |
| `read_file` | Read a file from the container's filesystem |
| `write_file` | Write a file to the container's filesystem |

All standard Kali penetration-testing tooling is on `PATH`: `nmap`, `nikto`, `gobuster`, `sqlmap`, `hydra`, `metasploit-framework`, etc.

---

## Project structure

```
kali-mcp/
├── README.md            ← this file
├── CLAUDE.md            ← (optional) kickoff prompt for Claude Code to build automatically
├── agent_prompt.txt     ← short version of the same kickoff prompt
├── setup.ps1            ← Windows automated installer
├── research.md          ← component-by-component design doc
└── kali-mcp/            ← Docker build context
    ├── Dockerfile
    ├── requirements.txt
    └── server.py        ← the MCP server itself
```

---

## Quick Start (Windows, automated)

```powershell
git clone https://github.com/Booboogotrizz/kali-mcp
cd kali-mcp
powershell -ExecutionPolicy Bypass -File setup.ps1
```

Then quit and relaunch Claude Desktop.

---

## Manual setup (Linux / macOS / Windows)

### 1. Build the image

```bash
cd kali-mcp/kali-mcp
docker build -t kali-mcp .
```

First build pulls the Kali base image (~500 MB) and apt-installs the tool list — expect 5–10 min.

### 2. Wire into Claude Desktop

Edit `claude_desktop_config.json`:
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
- **Linux:** `~/.config/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "kali": {
      "command": "docker",
      "args": ["run", "--rm", "-i", "kali-mcp"]
    }
  }
}
```

### 3. Restart Claude Desktop

Right-click the system tray icon (Windows) or menu bar icon (macOS) → **Quit**, then relaunch. The four Kali tools will appear in the tool list.

---

## Test commands

In a fresh Claude Desktop chat:

```
Use run_command to run: uname -a
Use run_command to run: whoami
Use nmap_scan to scan: scanme.nmap.org
```

`scanme.nmap.org` is the Nmap project's official legal scan target.

---

## Build it with Claude Code instead

If you'd rather have Claude Code build and install everything for you autonomously,
clone the repo, open it in VS Code with the Claude Code extension, and feed it
`CLAUDE.md` (or paste `agent_prompt.txt`). The agent will execute every phase,
verify each step, and report back when done.

---

## Persistence

Container filesystem is wiped on each invocation (`--rm`). To persist data, add a
volume mount to the Claude Desktop config:

```json
"args": ["run", "--rm", "-i", "-v", "C:\\kali-data:/data", "kali-mcp"]
```

Then have the model write to `/data/` instead of the container root.

---

## Files

- `kali-mcp/server.py` — MCP server, exposes the four tools above
- `kali-mcp/Dockerfile` — Kali base + apt tooling + Python MCP SDK
- `setup.ps1` — Windows automated installer (Docker check → build → smoke test → config injection)
- `research.md` — design doc covering each component (Dockerfile, MCP server, Claude Desktop integration)
- `CLAUDE.md` / `agent_prompt.txt` — autonomous-build kickoff prompts

---

## License

MIT
