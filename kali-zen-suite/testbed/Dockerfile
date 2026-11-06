FROM kalilinux/kali-rolling:latest

ARG DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    kali-linux-default kali-tools-top10 \
    nmap masscan sqlmap metasploit-framework \
    john hydra hashcat nikto gobuster ffuf feroxbuster \
    burpsuite zaproxy wpscan nuclei \
    aircrack-ng kismet bettercap \
    wireshark tshark \
    autopsy binwalk foremost sleuthkit \
    ghidra radare2 rz-ghidra \
    git curl wget python3 python3-pip \
    && rm -rf /var/lib/apt/lists/*

# packages with mismatched names / missing in rolling
RUN pip3 install --no-cache-dir volatility3 cutter || true

COPY vuln-app/ /opt/vuln-app/
WORKDIR /opt/vuln-app
RUN pip3 install -r requirements.txt || true

EXPOSE 8080 8000 3000
CMD ["python3", "server.py"]
