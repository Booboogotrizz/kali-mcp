import subprocess
import asyncio
import os
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

app = Server("kali-linux")


def run(cmd, timeout=30):
    """Run a shell command and return combined stdout+stderr."""
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=timeout
        )
        return (result.stdout + result.stderr).strip() or "(no output)"
    except subprocess.TimeoutExpired:
        return f"Command timed out after {timeout}s"
    except Exception as e:
        return f"Error: {e}"


def text(output):
    return [types.TextContent(type="text", text=output)]


@app.list_tools()
async def list_tools():
    return [

        # ── GENERAL ──────────────────────────────────────────────────────────

        types.Tool(
            name="run_command",
            description=(
                "Execute ANY shell command inside Kali Linux. "
                "Use this as a fallback for anything not covered by a dedicated tool, "
                "or to chain multiple commands together with pipes and redirects."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Shell command to run"},
                    "timeout": {"type": "integer", "description": "Timeout in seconds (default: 30)", "default": 30}
                },
                "required": ["command"]
            }
        ),

        types.Tool(
            name="read_file",
            description="Read a file from the Kali Linux container filesystem (e.g. /etc/passwd, scan output files).",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Absolute path to the file"}
                },
                "required": ["path"]
            }
        ),

        types.Tool(
            name="write_file",
            description="Write content to a file inside the Kali container (e.g. custom wordlists, scripts, notes).",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Absolute path to write to"},
                    "content": {"type": "string", "description": "Content to write"}
                },
                "required": ["path", "content"]
            }
        ),

        # ── RECONNAISSANCE / OSINT ───────────────────────────────────────────

        types.Tool(
            name="whois_lookup",
            description=(
                "Look up WHOIS registration data for a domain or IP. "
                "Reveals owner, registrar, registration/expiry dates, name servers, and contact info. "
                "Passive recon — no contact with the target system itself."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string", "description": "Domain name or IP (e.g. example.com or 8.8.8.8)"}
                },
                "required": ["target"]
            }
        ),

        types.Tool(
            name="dns_lookup",
            description=(
                "Query DNS records for a domain using dig. "
                "Can retrieve A (IP), AAAA (IPv6), MX (mail), NS (name servers), TXT, CNAME, SOA records. "
                "Good for mapping a target's infrastructure passively."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "domain": {"type": "string", "description": "Domain to query (e.g. example.com)"},
                    "record_type": {
                        "type": "string",
                        "description": "Record type: A, AAAA, MX, NS, TXT, CNAME, SOA, ANY (default: ANY)",
                        "default": "ANY"
                    }
                },
                "required": ["domain"]
            }
        ),

        types.Tool(
            name="dns_enum",
            description=(
                "Deep DNS enumeration using dnsrecon. "
                "Attempts zone transfers, enumerates standard record types, checks for wildcard records. "
                "More thorough than a basic DNS lookup. Can optionally brute-force subdomains."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "domain": {"type": "string", "description": "Target domain (e.g. example.com)"},
                    "brute_force": {
                        "type": "boolean",
                        "description": "Also brute-force common subdomains (slower, default: false)",
                        "default": False
                    }
                },
                "required": ["domain"]
            }
        ),

        types.Tool(
            name="subdomain_scan",
            description=(
                "Discover subdomains of a target domain by brute-forcing DNS using Gobuster. "
                "Finds hidden subdomains like admin.example.com, dev.example.com, api.example.com. "
                "Passive DNS queries — no direct contact with the web server."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "domain": {"type": "string", "description": "Target domain (e.g. example.com)"},
                    "wordlist": {
                        "type": "string",
                        "description": "Path to wordlist (default: built-in common list)",
                        "default": "/usr/share/wordlists/dirb/common.txt"
                    }
                },
                "required": ["domain"]
            }
        ),

        types.Tool(
            name="osint_harvest",
            description=(
                "Gather emails, subdomains, hosts, and URLs from public sources using theHarvester. "
                "Searches Google, Bing, and other public indexes. "
                "Pure OSINT — zero direct contact with the target."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "domain": {"type": "string", "description": "Target domain (e.g. example.com)"},
                    "sources": {
                        "type": "string",
                        "description": "Comma-separated sources: google, bing, linkedin, baidu, yahoo, all (default: google,bing)",
                        "default": "google,bing"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Max results per source (default: 100)",
                        "default": 100
                    }
                },
                "required": ["domain"]
            }
        ),

        types.Tool(
            name="web_fingerprint",
            description=(
                "Identify technologies used by a website using WhatWeb. "
                "Detects CMS (WordPress, Drupal, Joomla), web servers (Apache, Nginx, IIS), "
                "frameworks, JS libraries, analytics tools, and more. "
                "Low-noise recon — looks like a normal browser visit at aggression level 1."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Target URL (e.g. https://example.com)"},
                    "aggression": {
                        "type": "integer",
                        "description": "1=stealthy (default), 3=aggressive (more requests, more detail)",
                        "default": 1
                    }
                },
                "required": ["url"]
            }
        ),

        types.Tool(
            name="traceroute",
            description=(
                "Trace the network path from the Kali container to a target host. "
                "Shows each router hop and round-trip time. "
                "Useful for understanding network topology and detecting firewalls/load balancers."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string", "description": "Target IP or hostname"}
                },
                "required": ["target"]
            }
        ),

        # ── NETWORK SCANNING ─────────────────────────────────────────────────

        types.Tool(
            name="ping_sweep",
            description=(
                "Discover which hosts are alive on a network using nmap -sn (no port scan). "
                "Fast way to map all live devices in a subnet. "
                "Example: scan 192.168.1.0/24 to find every device on your local network."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string", "description": "IP, hostname, or CIDR range (e.g. 192.168.1.0/24)"}
                },
                "required": ["target"]
            }
        ),

        types.Tool(
            name="port_scan",
            description=(
                "Scan a target for open TCP ports using nmap. "
                "Use this first to discover what's open, then use service_scan or nmap_scan for deeper detail. "
                "Supports scanning top 100/1000 ports, all 65535 ports, or a custom range."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string", "description": "Target IP or hostname"},
                    "ports": {
                        "type": "string",
                        "description": "Port selection: 'top100', 'top1000' (default), '1-65535', or '80,443,8080'",
                        "default": "top1000"
                    },
                    "speed": {
                        "type": "integer",
                        "description": "Scan speed T1-T5 (T5=fastest, may miss results; T3=balanced; default: T4)",
                        "default": 4
                    }
                },
                "required": ["target"]
            }
        ),

        types.Tool(
            name="nmap_scan",
            description=(
                "Run a detailed nmap scan with service version detection (-sV) and default scripts (-sC). "
                "More thorough than port_scan. Good for detailed enumeration after you know which hosts are interesting. "
                "Supports custom nmap flags for advanced use."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string", "description": "Target IP, hostname, or CIDR range"},
                    "flags": {
                        "type": "string",
                        "description": "nmap flags (default: -sV -sC)",
                        "default": "-sV -sC"
                    }
                },
                "required": ["target"]
            }
        ),

        types.Tool(
            name="service_scan",
            description=(
                "Detect exact software versions on open ports using nmap -sV. "
                "Knowing exact versions (e.g. 'OpenSSH 7.4', 'Apache 2.4.49') is critical "
                "for finding matching CVEs and known vulnerabilities."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string", "description": "Target IP or hostname"},
                    "ports": {
                        "type": "string",
                        "description": "Specific ports to probe (e.g. '22,80,443'). Leave empty to probe common ports."
                    }
                },
                "required": ["target"]
            }
        ),

        types.Tool(
            name="vuln_scan",
            description=(
                "Run nmap vulnerability detection scripts (--script vuln) against a target. "
                "Checks for known CVEs, default credentials, anonymous access, and common misconfigurations. "
                "More intrusive than a basic port scan — generates more traffic."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string", "description": "Target IP or hostname"},
                    "ports": {
                        "type": "string",
                        "description": "Specific ports to test (e.g. '80,443'). Leave empty for common ports."
                    }
                },
                "required": ["target"]
            }
        ),

        # ── WEB APPLICATION ──────────────────────────────────────────────────

        types.Tool(
            name="web_scan",
            description=(
                "Scan a web server for vulnerabilities using Nikto. "
                "Checks 6700+ issues: outdated server software, dangerous files, "
                "insecure HTTP headers, default credentials, and known CVEs. "
                "Active scan — makes many HTTP requests to the target."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string", "description": "Target URL or IP (e.g. https://example.com or 192.168.1.5)"},
                    "port": {"type": "integer", "description": "Port number (leave empty to auto-detect from URL)"}
                },
                "required": ["target"]
            }
        ),

        types.Tool(
            name="dir_scan",
            description=(
                "Brute-force discover hidden directories and files on a web server using Gobuster. "
                "Finds admin panels (/admin), login pages, backup files (.bak), "
                "API endpoints (/api/v1), and config files not linked publicly. "
                "Optionally hunt for specific file extensions."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Target URL (e.g. http://example.com)"},
                    "wordlist": {
                        "type": "string",
                        "description": "Wordlist path (default: /usr/share/wordlists/dirb/common.txt)",
                        "default": "/usr/share/wordlists/dirb/common.txt"
                    },
                    "extensions": {
                        "type": "string",
                        "description": "File extensions to append (e.g. 'php,html,txt'). Leave empty for directories only."
                    }
                },
                "required": ["url"]
            }
        ),

        types.Tool(
            name="sql_scan",
            description=(
                "Test a URL for SQL injection vulnerabilities using SQLMap. "
                "Automatically finds injectable parameters, identifies the database type, "
                "and can extract data. "
                "WARNING: Only use on systems you have explicit written permission to test."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Target URL with parameters (e.g. http://example.com/page?id=1)"},
                    "data": {"type": "string", "description": "POST data for form testing (e.g. 'username=admin&password=test')"},
                    "level": {
                        "type": "integer",
                        "description": "Test thoroughness 1-5 (1=basic, 5=exhaustive; default: 1)",
                        "default": 1
                    }
                },
                "required": ["url"]
            }
        ),

        types.Tool(
            name="http_request",
            description=(
                "Make HTTP/HTTPS requests using curl. "
                "Fetch web pages, test API endpoints, examine response headers, "
                "send POST data, or test for specific behaviors. "
                "Useful for manual web app probing."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Target URL"},
                    "method": {
                        "type": "string",
                        "description": "HTTP method: GET, POST, PUT, DELETE, HEAD, OPTIONS (default: GET)",
                        "default": "GET"
                    },
                    "headers": {"type": "string", "description": "Custom header (e.g. 'Authorization: Bearer token123')"},
                    "data": {"type": "string", "description": "Request body / POST data"},
                    "follow_redirects": {"type": "boolean", "description": "Follow HTTP redirects (default: true)", "default": True},
                    "show_headers": {"type": "boolean", "description": "Include response headers in output (default: false)", "default": False}
                },
                "required": ["url"]
            }
        ),

        # ── PASSWORDS & CREDENTIALS ──────────────────────────────────────────

        types.Tool(
            name="brute_force",
            description=(
                "Brute-force login credentials using Hydra. "
                "Supports many protocols: SSH, FTP, HTTP-Basic, HTTP-Form, RDP, SMB, Telnet, POP3, SMTP. "
                "Tries username/password combinations from a wordlist against a live service. "
                "WARNING: Only use on systems you own or have written permission to test."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string", "description": "Target IP or hostname"},
                    "protocol": {
                        "type": "string",
                        "description": "Protocol: ssh, ftp, http-get, http-post-form, smb, rdp, telnet, pop3, smtp, etc."
                    },
                    "username": {
                        "type": "string",
                        "description": "Single username (e.g. 'admin') or path to a username list file"
                    },
                    "password_list": {
                        "type": "string",
                        "description": "Path to password wordlist (e.g. /usr/share/wordlists/rockyou.txt)"
                    },
                    "extra_args": {
                        "type": "string",
                        "description": "Extra hydra args, e.g. for HTTP forms: '/login:user=^USER^&pass=^PASS^:Invalid credentials'"
                    }
                },
                "required": ["target", "protocol", "username", "password_list"]
            }
        ),

        types.Tool(
            name="hash_identify",
            description=(
                "Identify the type of a password hash using hashid. "
                "Tells you whether a hash is MD5, SHA1, SHA256, bcrypt, NTLM, etc., "
                "so you know which cracking tool and settings to use."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "hash": {"type": "string", "description": "The hash string to identify (e.g. 5f4dcc3b5aa765d61d8327deb882cf99)"}
                },
                "required": ["hash"]
            }
        ),

        types.Tool(
            name="crack_hash",
            description=(
                "Crack a password hash using John the Ripper with a dictionary attack. "
                "Supports hundreds of formats: MD5, SHA1, SHA256, bcrypt, NTLM, and more. "
                "Provide the hash directly or a path to a file containing hashes."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "hash": {"type": "string", "description": "Hash string to crack, or absolute path to a hash file"},
                    "wordlist": {
                        "type": "string",
                        "description": "Path to wordlist (default: /usr/share/wordlists/rockyou.txt)",
                        "default": "/usr/share/wordlists/rockyou.txt"
                    },
                    "format": {
                        "type": "string",
                        "description": "Hash format hint (e.g. md5, sha1, bcrypt, nt). Leave empty for auto-detect."
                    }
                },
                "required": ["hash"]
            }
        ),

        # ── EXPLOITATION RESEARCH ────────────────────────────────────────────

        types.Tool(
            name="search_exploits",
            description=(
                "Search the Exploit-DB database using searchsploit for known public exploits. "
                "Find proof-of-concept code for specific software versions "
                "(e.g. 'apache 2.4.49', 'vsftpd 2.3.4', 'wordpress 5.6'). "
                "Results are local files you can read and study."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search term, ideally software name + version (e.g. 'OpenSSH 7.4')"}
                },
                "required": ["query"]
            }
        ),

        # ── WINDOWS / SMB ────────────────────────────────────────────────────

        types.Tool(
            name="smb_enum",
            description=(
                "Enumerate Windows/Samba targets using enum4linux. "
                "Discovers: shared folders, usernames, groups, password policies, and OS version "
                "via SMB and NetBIOS. Very useful for Windows and Active Directory recon."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string", "description": "Target IP address of the Windows/Samba host"}
                },
                "required": ["target"]
            }
        ),

        # ── UTILITIES ────────────────────────────────────────────────────────

        types.Tool(
            name="banner_grab",
            description=(
                "Connect to a host/port and capture the service banner using netcat. "
                "Banners reveal the software and version running on a port "
                "(e.g. 'SSH-2.0-OpenSSH_7.4', '220 vsftpd 3.0.3'). "
                "Quick and stealthy — single TCP connection."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "host": {"type": "string", "description": "Target hostname or IP"},
                    "port": {"type": "integer", "description": "Port number to connect to"}
                },
                "required": ["host", "port"]
            }
        ),

    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict):

    # ── GENERAL ──────────────────────────────────────────────────────────────

    if name == "run_command":
        output = run(arguments["command"], arguments.get("timeout", 30))
        return text(output)

    elif name == "read_file":
        path = arguments["path"]
        try:
            with open(path, "r", errors="replace") as f:
                return text(f.read())
        except Exception as e:
            return text(f"Error reading {path}: {e}")

    elif name == "write_file":
        path, content = arguments["path"], arguments["content"]
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(content)
            return text(f"Successfully wrote to {path}")
        except Exception as e:
            return text(f"Error writing {path}: {e}")

    # ── RECONNAISSANCE / OSINT ───────────────────────────────────────────────

    elif name == "whois_lookup":
        return text(run(f"whois {arguments['target']}", timeout=30))

    elif name == "dns_lookup":
        domain = arguments["domain"]
        record_type = arguments.get("record_type", "ANY")
        return text(run(f"dig {domain} {record_type} +noall +answer +authority +additional", timeout=30))

    elif name == "dns_enum":
        domain = arguments["domain"]
        brute = arguments.get("brute_force", False)
        cmd = f"dnsrecon -d {domain} -t brt" if brute else f"dnsrecon -d {domain}"
        return text(run(cmd, timeout=180))

    elif name == "subdomain_scan":
        domain = arguments["domain"]
        wordlist = arguments.get("wordlist", "/usr/share/wordlists/dirb/common.txt")
        return text(run(f"gobuster dns -d {domain} -w {wordlist} --timeout 5s 2>&1", timeout=180))

    elif name == "osint_harvest":
        domain = arguments["domain"]
        sources = arguments.get("sources", "google,bing")
        limit = arguments.get("limit", 100)
        return text(run(f"theHarvester -d {domain} -b {sources} -l {limit}", timeout=120))

    elif name == "web_fingerprint":
        url = arguments["url"]
        aggression = arguments.get("aggression", 1)
        return text(run(f"whatweb --aggression={aggression} {url}", timeout=60))

    elif name == "traceroute":
        return text(run(f"traceroute {arguments['target']}", timeout=60))

    # ── NETWORK SCANNING ─────────────────────────────────────────────────────

    elif name == "ping_sweep":
        return text(run(f"nmap -sn {arguments['target']}", timeout=120))

    elif name == "port_scan":
        target = arguments["target"]
        ports = arguments.get("ports", "top1000")
        speed = arguments.get("speed", 4)
        if ports == "top100":
            port_flag = "--top-ports 100"
        elif ports == "top1000":
            port_flag = "--top-ports 1000"
        elif ports == "1-65535":
            port_flag = "-p-"
        else:
            port_flag = f"-p {ports}"
        return text(run(f"nmap -sT {port_flag} -T{speed} {target}", timeout=300))

    elif name == "nmap_scan":
        flags = arguments.get("flags", "-sV -sC")
        return text(run(f"nmap {flags} {arguments['target']}", timeout=300))

    elif name == "service_scan":
        target = arguments["target"]
        ports = arguments.get("ports", "")
        port_flag = f"-p {ports}" if ports else "--top-ports 1000"
        return text(run(f"nmap -sV {port_flag} {target}", timeout=300))

    elif name == "vuln_scan":
        target = arguments["target"]
        ports = arguments.get("ports", "")
        port_flag = f"-p {ports}" if ports else ""
        return text(run(f"nmap --script vuln {port_flag} {target}", timeout=300))

    # ── WEB APPLICATION ──────────────────────────────────────────────────────

    elif name == "web_scan":
        target = arguments["target"]
        port = arguments.get("port", "")
        port_flag = f"-port {port}" if port else ""
        return text(run(f"nikto -h {target} {port_flag} -nointeractive", timeout=300))

    elif name == "dir_scan":
        url = arguments["url"]
        wordlist = arguments.get("wordlist", "/usr/share/wordlists/dirb/common.txt")
        extensions = arguments.get("extensions", "")
        ext_flag = f"-x {extensions}" if extensions else ""
        return text(run(f"gobuster dir -u {url} -w {wordlist} {ext_flag} --timeout 10s -q 2>&1", timeout=300))

    elif name == "sql_scan":
        url = arguments["url"]
        data = arguments.get("data", "")
        level = arguments.get("level", 1)
        data_flag = f"--data='{data}'" if data else ""
        return text(run(
            f"sqlmap -u '{url}' {data_flag} --level={level} --batch --output-dir=/tmp/sqlmap",
            timeout=300
        ))

    elif name == "http_request":
        url = arguments["url"]
        method = arguments.get("method", "GET")
        headers = arguments.get("headers", "")
        data = arguments.get("data", "")
        follow = arguments.get("follow_redirects", True)
        show_headers = arguments.get("show_headers", False)
        flags = [f"-X {method}"]
        if headers:
            flags.append(f'-H "{headers}"')
        if data:
            flags.append(f"--data '{data}'")
        if follow:
            flags.append("-L")
        if show_headers:
            flags.append("-i")
        flags.append("--max-time 30")
        return text(run(f"curl -s {' '.join(flags)} '{url}'", timeout=35))

    # ── PASSWORDS & CREDENTIALS ──────────────────────────────────────────────

    elif name == "brute_force":
        target = arguments["target"]
        protocol = arguments["protocol"]
        username = arguments["username"]
        password_list = arguments["password_list"]
        extra = arguments.get("extra_args", "")
        user_flag = f"-L {username}" if username.startswith("/") else f"-l {username}"
        return text(run(
            f"hydra {user_flag} -P {password_list} {target} {protocol} {extra} -t 4",
            timeout=300
        ))

    elif name == "hash_identify":
        return text(run(f"hashid '{arguments['hash']}'", timeout=10))

    elif name == "crack_hash":
        hash_input = arguments["hash"]
        wordlist = arguments.get("wordlist", "/usr/share/wordlists/rockyou.txt")
        fmt = arguments.get("format", "")
        format_flag = f"--format={fmt}" if fmt else ""

        if not hash_input.startswith("/"):
            hash_file = "/tmp/hash_to_crack.txt"
            run(f"printf '%s' '{hash_input}' > {hash_file}")
        else:
            hash_file = hash_input

        # Decompress rockyou.txt if only the .gz exists
        if wordlist == "/usr/share/wordlists/rockyou.txt" and not os.path.exists(wordlist):
            run("gunzip -k /usr/share/wordlists/rockyou.txt.gz 2>/dev/null || true")

        crack_out = run(f"john {hash_file} --wordlist={wordlist} {format_flag}", timeout=300)
        show_out = run(f"john {hash_file} --show {format_flag}", timeout=10)
        return text(f"{crack_out}\n\n--- Cracked passwords ---\n{show_out}")

    # ── EXPLOITATION RESEARCH ────────────────────────────────────────────────

    elif name == "search_exploits":
        return text(run(f"searchsploit '{arguments['query']}'", timeout=30))

    # ── WINDOWS / SMB ────────────────────────────────────────────────────────

    elif name == "smb_enum":
        return text(run(f"enum4linux -a {arguments['target']}", timeout=120))

    # ── UTILITIES ────────────────────────────────────────────────────────────

    elif name == "banner_grab":
        host = arguments["host"]
        port = arguments["port"]
        output = run(f"echo '' | nc -w 3 {host} {port} 2>&1", timeout=10)
        return text(output or "(no banner received)")

    return text(f"Unknown tool: {name}")


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
