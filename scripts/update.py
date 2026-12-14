"""Collect public configs, TCP-test them, and build the Pages site data."""
import base64
import concurrent.futures
import json
import os
import re
import socket
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

SOURCES = [
    "https://raw.githubusercontent.com/barry-far/V2ray-Config/main/All_Configs_Sub.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-Config/main/Splitted-By-Protocol/vless.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-Config/main/Splitted-By-Protocol/trojan.txt",
]
PROTOCOLS = ("vless://", "trojan://", "vmess://", "ss://")
UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
MAX_CANDIDATES = 900
MAX_RESULTS = 200


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "config-panel/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        text = resp.read().decode("utf-8", "ignore")
    if "://" not in text:
        try:
            text = base64.b64decode(text + "==").decode("utf-8", "ignore")
        except Exception:
            pass
    return text


def b64decode(s):
    s = s.strip().replace("-", "+").replace("_", "/")
    return base64.b64decode(s + "=" * (-len(s) % 4))


def parse(uri):
    proto = uri.split("://", 1)[0].lower()
    name = ""
    host = ""
    port = 0
    try:
        if proto == "vmess":
            data = json.loads(b64decode(uri[8:].split("#")[0]))
            if not UUID_RE.match(str(data.get("id", ""))):
                return None
            host = str(data.get("add", ""))
            port = int(data.get("port", 0))
            name = str(data.get("ps", ""))
        else:
            parts = urllib.parse.urlparse(uri)
            if proto == "vless" and not UUID_RE.match(urllib.parse.unquote(parts.username or "")):
                return None
            host = parts.hostname or ""
            port = parts.port or 0
            name = urllib.parse.unquote(parts.fragment or "")
            if proto == "ss" and not host:
                decoded = b64decode(parts.netloc).decode("utf-8", "ignore")
                hostport = decoded.rsplit("@", 1)[-1]
                host, _, p = hostport.rpartition(":")
                port = int(p)
    except Exception:
        return None
    if not host or not (0 < port < 65536):
        return None
    return {"protocol": proto, "name": name[:80], "host": host, "port": port, "uri": uri}


def collect():
    seen = set()
    by_proto = {}
    for url in SOURCES:
        try:
            text = fetch(url)
        except Exception as exc:
            print("source failed:", url, exc)
            continue
        for line in text.splitlines():
            uri = line.strip()
            if not uri.lower().startswith(PROTOCOLS):
                continue
            key = uri.split("#", 1)[0]
            if key in seen:
                continue
            seen.add(key)
            item = parse(uri)
            if item:
                by_proto.setdefault(item["protocol"], []).append(item)
    candidates = []
    while len(candidates) < MAX_CANDIDATES and any(by_proto.values()):
        for proto in list(by_proto):
            if by_proto[proto] and len(candidates) < MAX_CANDIDATES:
                candidates.append(by_proto[proto].pop(0))
    print("candidates:", len(candidates))
    return candidates


def test(item):
    start = time.time()
    try:
        with socket.create_connection((item["host"], item["port"]), timeout=3):
            item = dict(item)
            item["latency_ms"] = max(1, int((time.time() - start) * 1000))
            return item
    except Exception:
        return None


def main():
    candidates = collect()
    with concurrent.futures.ThreadPoolExecutor(max_workers=100) as pool:
        results = [r for r in pool.map(test, candidates) if r]
    results.sort(key=lambda x: x["latency_ms"])
    results = results[:MAX_RESULTS]
    print("reachable:", len(results))
    if not results:
        raise SystemExit("No reachable configs found")
    os.makedirs("site", exist_ok=True)
    payload = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "count": len(results),
        "configs": results,
    }
    with open("site/configs.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    plain = "\n".join(r["uri"] for r in results) + "\n"
    with open("site/sub.txt", "w", encoding="utf-8") as f:
        f.write(plain)
    with open("site/sub64.txt", "w", encoding="utf-8") as f:
        f.write(base64.b64encode(plain.encode()).decode() + "\n")


if __name__ == "__main__":
    main()
