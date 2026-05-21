# Research: Kali Linux MCP Server — Component Breakdown

## What Is This Project?

This project gives Claude Desktop a live Kali Linux shell via MCP (Model Context Protocol).
Claude can run real commands inside a Kali container — nmap scans, file operations,
scripting, enumeration — anything you'd do at a Kali terminal.

---

## Component 1: Docker Desktop

**What it is:**
Docker Desktop is a GUI application for Windows that runs the Docker Engine.
It lets you build and run containers — isolated Linux environments — on Windows.

**Why we need it:**
Kali Linux is a Linux distro. We can't install it natively on Windows without WSL.
Docker gives us a clean, isolated Kali environment that starts fresh each session.

**Key concepts:**
- **Image** — a blueprint (our `kali-mcp` image built from the Dockerfile)
- **Container** — a running instance of an image (spun up each time Claude connects)
- **`--rm` flag** — auto-deletes the container when it stops (keeps things clean)
- **`-i` flag** — interactive mode, keeps stdin open (required for MCP stdio transport)

**Download:** https://www.docker.com/products/docker-desktop
**Version needed:** Any recent version (4.x+). Enable MCP Toolkit in Settings.

---

## Component 2: MCP (Model Context Protocol)

**What it is:**
MCP is Anthropic's open protocol for giving Claude access to external tools and systems.
It defines how Claude communicates with "servers" that expose capabilities (tools).

**Transport used here:**
stdio — Claude Desktop launches the MCP server as a subprocess and communicates
over standard input/output. No HTTP, no ports, no network required.

**How Claude Desktop finds MCP servers:**
Via `claude_desktop_config.json`. Each entry under `mcpServers` tells Claude:
- What command to run to start the server
- What args to pass

Our entry:
```json
"kali": {
  "command": "docker",
  "args": ["run", "--rm", "-i", "kali-mcp"]
}
```
When Claude starts, it runs `docker run --rm -i kali-mcp`, which launches the container
and starts `server.py` inside it. Claude then talks to `server.py` over stdio.

**MCP Python SDK:**
`mcp>=1.0.0` (installed in the container via pip)
Provides: `Server`, `stdio_server`, `types.Tool`, `types.TextContent`

---

## Component 3: Kali Linux Base Image

**What it is:**
`kalilinux/kali-rolling` is the official Kali Linux Docker image maintained by Offensive Security.
"Rolling" means it gets continuous updates (same as Kali's rolling release model).

**What's installed in our Dockerfile:**
| Package | Purpose |
|---------|---------|
| python3 + pip | Run the MCP server |
| nmap | Network scanning |
| netcat-traditional | TCP connections, port checks |
| curl / wget | HTTP requests |
| git | Clone repos |
| whois | Domain lookups |
| dnsutils (dig, nslookup) | DNS enumeration |

**Image size:** ~500MB base + packages ≈ ~800MB total after build.
**First build time:** 3–10 minutes depending on internet speed.
**Subsequent builds:** Seconds (layers cached).

---

## Component 4: server.py (The MCP Server)

**What it does:**
Runs inside the Kali container. Listens on stdio for MCP messages from Claude.
When Claude calls a tool, this script executes it via `subprocess.run()` and returns output.

**Tools exposed to Claude:**

| Tool | What Claude Can Do |
|------|-------------------|
| `run_command` | Execute any shell command in Kali |
| `nmap_scan` | Scan a target with nmap flags |
| `read_file` | Read any file from the container filesystem |
| `write_file` | Write a file to the container filesystem |

**Security model:**
The container runs as root inside Kali (standard for pentesting containers).
It has no network ports exposed to the host. It can reach the internet unless
Docker networking is restricted. It cannot access host files unless you mount volumes.

---

## Component 5: claude_desktop_config.json

**Location:** `%APPDATA%\Claude\claude_desktop_config.json`
On Windows this resolves to: `C:\Users\<YOU>\AppData\Roaming\Claude\claude_desktop_config.json`

**Structure:**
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
If you already have other MCP servers configured (Desktop Commander, filesystem, etc.),
they stay in the `mcpServers` object alongside `kali`. Do not replace the whole file.

**After editing:** Claude Desktop must be fully restarted (not just the window — quit from system tray).

---

## Data Flow Diagram

```
Claude Desktop
     │
     │  spawns subprocess
     ▼
docker run --rm -i kali-mcp
     │
     │  starts inside container
     ▼
python3 server.py
     │
     │  listens on stdio (MCP protocol)
     │
Claude sends: {"tool": "run_command", "args": {"command": "nmap -sV 192.168.1.1"}}
     │
     ▼
subprocess.run("nmap -sV 192.168.1.1", shell=True)
     │
     ▼
Returns stdout/stderr back to Claude over stdio
     │
     ▼
Claude displays results / uses them in reasoning
```

---

## Optional Enhancements (Post-Setup)

### Persist files between sessions
Add a volume mount to the config:
```json
"args": ["run", "--rm", "-i", "-v", "C:\\kali-data:/data", "kali-mcp"]
```
Tell Claude to save things to `/data/` inside the container.

### Add more Kali tools to the image
Edit `Dockerfile`, add packages to the `apt-get install` line, rebuild:
```
docker build -t kali-mcp --no-cache .
```

### Give Claude network access to your LAN
By default Docker containers are NAT'd. To scan your local network, add `--network host`
to the docker args (Linux only) or use a specific Docker network on Windows.

### Add a `metasploit` tool
Install `metasploit-framework` in the Dockerfile and add an `msf_console` tool
to `server.py` using `pexpect` for interactive session management.
