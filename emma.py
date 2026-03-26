import socket
import requests
import subprocess
import threading
from urllib.parse import urlparse
from colorama import Fore, init

init(autoreset=True)

print(Fore.GREEN + """
=================================
   EMMA SAFE SCANNER FIXED
=================================
""")

target = input("Target: ").strip()

parsed = urlparse(target)
host = parsed.netloc if parsed.netloc else target.replace("http://", "").replace("https://", "")

logs = []
lock = threading.Lock()

def log(msg):
    print(msg)
    with lock:
        logs.append(msg)

def run(cmd):
    return subprocess.getoutput(cmd)

# =========================
# SAFE NMAP
# =========================
def nmap_scan():
    try:
        log("[NMAP] scanning...")

        cmds = [
            f"nmap -sS {host}",
            f"nmap -sV {host}",
            f"nmap --top-ports 50 {host}"
        ]

        for c in cmds:
            log(run(c))

    except Exception as e:
        log(f"[ERROR NMAP] {e}")

# =========================
# PORT SCAN
# =========================
def port_scan():
    try:
        ports = [21,22,80,443,3306,8080]

        for p in ports:
            s = socket.socket()
            s.settimeout(1)

            if s.connect_ex((host, p)) == 0:
                log(f"[OPEN] {p}")

            s.close()

    except Exception as e:
        log(f"[ERROR PORT] {e}")

# =========================
# HEADER SCAN
# =========================
def header_scan():
    try:
        r = requests.get(target, timeout=5)
        h = r.headers

        for key in ["Server", "X-Frame-Options", "Content-Security-Policy"]:
            if key in h:
                log(f"[OK] {key}")
            else:
                log(f"[MISS] {key}")

    except Exception as e:
        log(f"[ERROR HEADER] {e}")

# =========================
# DNS SCAN
# =========================
def dns_scan():
    try:
        ip = socket.gethostbyname(host)
        log(f"[IP] {ip}")

    except Exception as e:
        log(f"[ERROR DNS] {e}")

# =========================
# DIRECTORY SCAN (SAFE)
# =========================
def dir_scan():
    try:
        paths = ["admin", "login", "backup", "config", "api"]

        for p in paths:
            url = f"{target}/{p}"
            r = requests.get(url, timeout=3)
            log(f"[{r.status_code}] {url}")

    except Exception as e:
        log(f"[ERROR DIR] {e}")

# =========================
# SAFE VULN CHECK
# =========================
def vuln_scan():
    try:
        payloads = ["test", "' OR 1=1"]

        for p in payloads:
            r = requests.get(target + "?q=" + p, timeout=4)

            if p in r.text:
                log(f"[REFLECTED] {p}")

    except Exception as e:
        log(f"[ERROR VULN] {e}")

# =========================
# AI SCORE
# =========================
def ai():
    score = 100

    for l in logs:
        if "MISS" in l:
            score -= 3
        if "OPEN" in l:
            score -= 2
        if "REFLECTED" in l:
            score -= 10

    log(f"[AI SCORE] {score}")

# =========================
# THREAD
# =========================
def run_thread(f):
    t = threading.Thread(target=f)
    t.start()
    return t

# =========================
# FULL SCAN
# =========================
def full():
    funcs = [nmap_scan, port_scan, header_scan, dns_scan, dir_scan, vuln_scan, ai]

    threads = []

    for f in funcs:
        threads.append(run_thread(f))

    for t in threads:
        t.join()

    log("[DONE] scan finished")

# =========================
# MENU
# =========================
while True:
    print("""
1) FULL SCAN
2) NMAP
3) PORT
4) DIR
5) AI
0) EXIT
""")

    c = input("> ")

    if c == "1":
        full()
    elif c == "2":
        nmap_scan()
    elif c == "3":
        port_scan()
    elif c == "4":
        dir_scan()
    elif c == "5":
        ai()
    elif c == "0":
        break
