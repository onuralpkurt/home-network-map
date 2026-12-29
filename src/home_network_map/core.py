"""Read only the local OS neighbor table; this module never sends network traffic."""
from __future__ import annotations
import json
import platform
import re
import socket
import subprocess
from datetime import datetime, timezone
from pathlib import Path

MAC_RE = re.compile(r"^(?:[0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}$")

def parse_neighbors(text: str, source: str = "unknown") -> list[dict]:
    """Parse common `ip neigh`, Windows `arp -a`, and Unix `arp -an` output."""
    found = {}
    for line in text.splitlines():
        parts = line.split()
        if not parts:
            continue
        ip = mac = state = ""
        if "lladdr" in parts:  # ip neigh: IP dev ... lladdr MAC STATE
            ip = parts[0]
            idx = parts.index("lladdr")
            if idx + 1 < len(parts): mac = parts[idx + 1]
            state = parts[-1] if parts[-1].upper() in {"REACHABLE","STALE","DELAY","PROBE","FAILED","INCOMPLETE","PERMANENT","NOARP"} else ""
        elif len(parts) >= 3 and MAC_RE.match(parts[1]):  # Windows arp -a
            ip, mac = parts[0], parts[1]
            state = parts[2] if len(parts) > 2 else ""
        elif len(parts) >= 4:  # arp -an: ? (IP) at MAC on interface
            match = re.search(r"\(([0-9.]+)\)", line)
            mac_token = next((part for part in parts if MAC_RE.match(part)), "")
            if match and mac_token: ip, mac = match.group(1), mac_token
        if ip and mac and MAC_RE.match(mac):
            key = (ip, mac.lower().replace("-", ":"))
            found[key] = {"ip": ip, "mac": key[1], "state": state, "source": source}
    return sorted(found.values(), key=lambda row: (row["ip"], row["mac"]))

def neighbor_command(system: str | None = None) -> list[str]:
    system = system or platform.system()
    return ["arp", "-a"] if system == "Windows" else ["ip", "neigh"]

def collect(command_runner=subprocess.run, system: str | None = None, resolve: bool = False) -> list[dict]:
    """Invoke the OS table display command only; optionally do local resolver lookups."""
    cmd = neighbor_command(system)
    try:
        result = command_runner(cmd, capture_output=True, text=True, check=False, timeout=5)
    except (OSError, subprocess.SubprocessError) as exc:
        raise RuntimeError(f"Could not read local neighbor table using {cmd[0]}: {exc}") from exc
    if result.returncode:
        raise RuntimeError(f"{cmd[0]} returned status {result.returncode}: {result.stderr.strip()}")
    entries = parse_neighbors(result.stdout, source=" ".join(cmd))
    if resolve:
        for item in entries:
            try: item["hostname"] = socket.gethostbyaddr(item["ip"])[0]
            except (OSError, socket.herror): item["hostname"] = None
    return entries

def compare_baseline(entries: list[dict], baseline: list[dict]) -> list[dict]:
    known = {x.get("mac", "").lower().replace("-", ":") for x in baseline}
    return [dict(x, unseen=True) for x in entries if x.get("mac", "").lower().replace("-", ":") not in known]

def save_baseline(path: str, entries: list[dict]) -> None:
    Path(path).write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")

def load_baseline(path: str) -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))

def output_document(entries: list[dict], baseline_path: str | None = None) -> dict:
    return {"generated_at": datetime.now(timezone.utc).isoformat(), "scope": "local OS neighbor cache; not a complete device list", "devices": entries, "unseen": compare_baseline(entries, load_baseline(baseline_path)) if baseline_path and Path(baseline_path).exists() else []}
