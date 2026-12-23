#!/usr/bin/env python3
"""Point out known failure signatures in a saved Cisco CUBE debug log.

Usage:  python cube_triage.py LOGFILE [LOGFILE ...]

Runs offline: it reads the files you name and prints to the screen. Nothing is sent anywhere.
A match is a place to start looking, not proof of the root cause.
"""
import re
import sys

BASE = "https://iptbuzz.blogspot.com/2026/12/"
# (name, pattern, what to check first, guide)
SIGNATURES = [
    ("Untrusted source address", r"Ip Trust List Authentication failed|Toll fraud call rejected",
     "Add only the sender's signaling address to 'ip address trusted list'.",
     "cube-toll-fraud-rejection-cause-21.html"),
    ("TLS: issuer not trusted", r"No suitable trustpoints found|Unable to locate cert record by issuername",
     "Load the CA that issued the far end's certificate.",
     "cube-sip-tls-handshake-failure-find.html"),
    ("TLS: far end rejected CUBE's certificate", r"alert read:fatal",
     "The other side sent the alert. Check the certificate CUBE presents and what the far end trusts.",
     "cube-sip-tls-handshake-failure-find.html"),
    ("TLS: CUBE rejected the far end", r"alert write:fatal|CRYPTO_INVALID_CERT",
     "CUBE sent the alert. Check trust, expiry, and the certificate name.",
     "cube-sip-tls-handshake-failure-find.html"),
    ("Media mismatch (488)", r"SIP/2\.0 488 ",
     "Find which side sent the 488, then compare codecs and RTP/SRTP in the offer.",
     "cube-488-not-acceptable-media-codec.html"),
    ("Call refused (403)", r"SIP/2\.0 403 ",
     "Check who sent it. From a provider: caller ID in From and P-Asserted-Identity. From CUBE: trusted list.",
     "cube-403-forbidden-on-forwarded-or.html"),
    ("Dropped for a missing ACK", r"Reason: Q\.850;cause=86\b",
     "Look for repeated 200 OK. Check the Contact address the ACK is sent to.",
     "cube-calls-drop-after-30-seconds-or-15.html"),
    ("Dial-peer busied out by keepalive", r"DIALPEER_STATUS: VoIP dial-Peer <\d+> is Busied Out",
     "Check OPTIONS replies. If one miss does it despite 'retry', see bug CSCwq14252.",
     "cube-dial-peer-busied-out-after-one.html"),
    ("Inbound call used dial-peer 0", r"\bpid:0 Answer\b",
     "Give the neighbor its own inbound dial-peer with 'incoming uri via'.",
     "cube-matches-wrong-dial-peer-488-or.html"),
]


def scan(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        lines = handle.read().splitlines()
    hits = []
    for name, pattern, check, page in SIGNATURES:
        found = [n for n, line in enumerate(lines, 1) if re.search(pattern, line, re.I)]
        if found:
            hits.append((found[0], len(found), name, check, page))
    return sorted(hits), len(lines)


def main(paths):
    if not paths or paths[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if paths else 2
    failed = False
    for path in paths:
        try:
            hits, total = scan(path)
        except OSError as err:
            print(f"{path}: cannot read ({err.strerror})", file=sys.stderr)
            failed = True
            continue
        print(f"\n{path}: {total} lines, {len(hits)} signature(s)")
        for line, count, name, check, page in hits:
            print(f"  line {line} (x{count})  {name}\n      {check}\n      {BASE}{page}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
