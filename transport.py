"""Read a small, operator-approved JSON catalogue. No remote book downloads."""
import base64
import hashlib
import ipaddress
import json
import os
import re
import socket
import subprocess

LIMIT = 65536


def onion_valid(host):
    if not re.fullmatch(r"[a-z2-7]{56}\.onion", host):
        return False
    raw = base64.b32decode(host[:56].upper())
    digest = hashlib.sha3_256(b".onion checksum" + raw[:32] + b"\x03").digest()
    return raw[-1] == 3 and raw[32:34] == digest[:2]


def route(mode, host):
    if mode == "tor" and onion_valid(host):
        return ["--socks5-hostname", "127.0.0.1:9050"], "http"
    if mode != "direct" or not re.fullmatch(
        r"(?:[a-z0-9][a-z0-9-]{0,62}\.)+[a-z]{2,63}", host
    ) or host.endswith(".onion"):
        raise ValueError
    # Pin the validated IPv4 address so curl cannot resolve a second answer.
    ip = ipaddress.IPv4Address(socket.gethostbyname(host))
    if not ip.is_global or ip.is_multicast:
        raise ValueError
    return ["--proxy", "", "--resolve", f"{host}:443:{ip}"], "https"


def fetch(mode):
    key = {"tor": "BOOK_ONION_HOST", "direct": "BOOK_HTTPS_HOST"}[mode]
    host = os.environ.get(key, "")
    options, scheme = route(mode, host)
    command = [
        "curl", "-q", "--silent", "--proto", "=" + scheme,
        "--max-time", "15", "--max-filesize", str(LIMIT),
        "--write-out", "%{http_code}", *options, f"{scheme}://{host}/catalog.json",
    ]
    result = subprocess.run(command, check=True, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, timeout=17,
                            env={"PATH": os.environ.get("PATH", os.defpath)})
    body, status = result.stdout[:-3], result.stdout[-3:]
    if status != b"200" or len(body) > LIMIT:
        raise ValueError
    return json.loads(body.decode("utf-8"))


def lookup(mode, command, value):
    if command not in ("search", "show") or not value.strip() or len(value) > 150:
        raise ValueError
    rows = fetch(mode)
    if type(rows) is not list:
        raise ValueError
    seen = set()
    matches = []
    for row in rows:
        if type(row) is not dict or set(row) != {
            "id", "title", "author", "edition", "year", "language", "format", "bytes"
        }:
            raise ValueError
        for field in ("id", "title", "author", "edition", "language", "format"):
            s = row[field]
            if not isinstance(s, str) or not s.strip() or len(s) > 150 or not s.isprintable():
                raise ValueError
            if any(c in s for c in "<>/"):
                raise ValueError
        if (not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", row["id"]) or row["id"] in seen
                or row["format"] not in ("EPUB", "PDF")
                or type(row["year"]) is not int or not 1 <= row["year"] <= 9999
                or type(row["bytes"]) is not int or not 0 < row["bytes"] <= 10**10):
            raise ValueError
        seen.add(row["id"])
        if command == "show":
            if value == row["id"]:
                matches.append(row)
        elif any(value.strip().casefold() in row[k].casefold()
                 for k in ("title", "author", "edition")):
            matches.append(row)
    if command == "show":
        if not matches:
            raise ValueError
        return matches[0]
    return matches[:5]
