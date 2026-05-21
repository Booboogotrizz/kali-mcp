FROM kalilinux/kali-rolling

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    nmap \
    netcat-traditional \
    curl \
    wget \
    git \
    whois \
    dnsutils \
    traceroute \
    nikto \
    gobuster \
    sqlmap \
    whatweb \
    hydra \
    john \
    theharvester \
    exploitdb \
    enum4linux \
    smbclient \
    dnsrecon \
    dirb \
    wordlists \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip3 install --break-system-packages -r requirements.txt
COPY server.py .

CMD ["python3", "server.py"]
