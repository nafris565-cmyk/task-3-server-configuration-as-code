import os

SERVERS = ["api-01", "api-02", "web-01"]

def read(path):
    if not os.path.exists(path):
        return ""
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def packages(server):
    result = {}
    for line in read(f"snapshots/{server}/packages.txt").splitlines():
        parts = line.split()
        if len(parts) >= 2:
            result[parts[0]] = parts[1]
    return result

def services(server):
    result = {}
    for line in read(f"snapshots/{server}/services.txt").splitlines():
        parts = line.split()
        if len(parts) >= 2:
            result[parts[0]] = parts[1]
    return result

def sshd(server):
    result = {}
    for line in read(f"snapshots/{server}/sshd_config").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 2 and parts[0] not in result:
            result[parts[0]] = parts[1]
    return result

lines = []

for server in SERVERS:
    pkg = packages(server)
    svc = services(server)
    ssh = sshd(server)

    checks = [
        ("openssh-server version", "1:8.9p1-3ubuntu0.11", pkg.get("openssh-server", "missing")),
        ("openssl version", "3.0.2-0ubuntu1.19", pkg.get("openssl", "missing")),
        ("telnetd not installed", "absent", "present" if "telnetd" in pkg else "absent"),
        ("rsh-server not installed", "absent", "present" if "rsh-server" in pkg else "absent"),
        ("ssh service", "running", svc.get("ssh", "missing")),
        ("chrony service", "running", svc.get("chrony", "missing")),
        ("PermitRootLogin", "no", ssh.get("PermitRootLogin", "missing")),
        ("PasswordAuthentication", "no", ssh.get("PasswordAuthentication", "missing")),
        ("MaxAuthTries", "3", ssh.get("MaxAuthTries", "missing")),
        ("X11Forwarding", "no", ssh.get("X11Forwarding", "missing")),
    ]

    lines.append(f"\n=== {server} ===")
    for name, expected, actual in checks:
        status = "OK" if actual == expected else "DIFFERENT"
        lines.append(f"{name}: expected={expected} actual={actual} {status}")

output = "\n".join(lines)
print(output)

with open("result.txt", "w", encoding="utf-8") as f:
    f.write("Task 3: Server Configuration as Code\n")
    f.write(output + "\n")