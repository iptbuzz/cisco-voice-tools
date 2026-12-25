# Cisco voice troubleshooting tools

Eleven free browser tools, a CUBE failure cheat sheet and a small offline log checker, for people who run Cisco CUBE and CUCM.

## Free browser tools

All of them are at [iptbuzz.github.io](https://iptbuzz.github.io/). No ads, no sign-up and nothing to install. What you paste stays in your browser.

| Your problem | Tool |
|--|--|
| A call failed, and you have a SIP debug from CUBE | [CUBE SIP Debug Analyzer](https://iptbuzz.github.io/cube-sip-debug-analyzer/) |
| You have one error code or log line from CUBE | [CUBE Error Lookup](https://iptbuzz.blogspot.com/2026/12/cube-error-lookup-sip-codes-q850-causes.html) |
| A call takes the wrong dial-peer | [CUBE Dial-Peer Tester](https://iptbuzz.github.io/cube-dial-peer-tester/) |
| A number is changed wrongly, or not at all | [Voice Translation Rule Tester](https://iptbuzz.github.io/cisco-voice-translation-rule-tester/) |
| Your provider wants another caller ID or SIP header, or a SIP profile does nothing | [CUBE SIP Profile Tester](https://iptbuzz.github.io/cube-sip-profile-tester/) |
| You want to check a CUBE config for security gaps and mistakes | [CUBE Config Health Check](https://iptbuzz.github.io/cube-config-health-check/) |
| You have a cause code or call records from CUCM | [CUCM CDR and Cause Code Reader](https://iptbuzz.github.io/cucm-cdr-cause-codes/) |
| You need a list that the CUCM web page does not give you | [CUCM SQL Query Builder](https://iptbuzz.github.io/cucm-sql-query-builder/) |
| CUCM replication shows a state you do not know | [CUCM Replication Status Reader](https://iptbuzz.github.io/cucm-dbreplication-runtimestate/) |
| You need to know if a certificate fits CUCM, CUBE, Expressway or Unity | [Cisco UC Certificate Checker](https://iptbuzz.github.io/cisco-uc-certificate-checker/) |
| You want to change the Finesse desktop of Unified CCX agents, or know what they see when a server fails | [Finesse Desktop Layout Simulator](https://iptbuzz.github.io/finesse-desktop-layout-simulator/) |

I compare their answers with real devices in my lab. Each tool page says what was tested and what the tool cannot see.

## CUBE cheat sheet

What Cisco Unified Border Element (CUBE) failures look like in the debugs, and what to check first. The signatures come from calls I broke on purpose in my own lab: a Catalyst 8000V on IOS XE 17.12.5a, with a second one on 17.15.6 as the neighbor SBC. Other releases may word messages differently.

### Start with the symptom

| Symptom | Look for | Check first | Full captures |
|--|--|--|--|
| Inbound calls get no answer at all, or 403 with cause 21 | `Ip Trust List Authentication failed` | Add the sender's address to `ip address trusted list`. Leave the check on. | [Toll fraud rejection](https://iptbuzz.blogspot.com/2026/12/cube-toll-fraud-rejection-cause-21.html) |
| 503 on a TLS trunk | `alert read:fatal` or `alert write:fatal` | `read`: the far end rejected CUBE. `write`: CUBE rejected the far end. | [TLS handshake failure](https://iptbuzz.blogspot.com/2026/12/cube-sip-tls-handshake-failure-find.html) |
| 488 Not Acceptable | The SDP offer sent just before it | Codecs, G.729 annex B, early offer, RTP or SRTP | [488 causes](https://iptbuzz.blogspot.com/2026/12/cube-488-not-acceptable-media-codec.html) |
| 403 on forwarded or outbound calls | `P-Asserted-Identity`, `From`, `Diversion` | Send a caller ID the provider accepts | [403 Forbidden](https://iptbuzz.blogspot.com/2026/12/cube-403-forbidden-on-forwarded-or.html) |
| A SIP profile is on the dial-peer and nothing changes | `debug voice translation` shows each try with the text and the pattern | A plus sign without a backslash, the wrong word after `request`, or another profile that wins | [SIP profiles explained](https://iptbuzz.blogspot.com/2026/12/cube-sip-profiles-explained.html), [examples](https://iptbuzz.blogspot.com/2026/12/cisco-cube-sip-profile-examples.html) |
| 404 or a wrong number after adding a translation profile | The number in the INVITE that CUBE sends | Incoming profile: before CUBE picks the dial-peer. Outgoing: after it. | [Incoming vs outgoing](https://iptbuzz.blogspot.com/2026/12/cube-translation-profile-incoming-vs.html), [translation rules](https://iptbuzz.blogspot.com/2026/12/cisco-voice-translation-rules-explained.html) |
| 911 calls would show the main number | `show dialplan number 911` (never call 911 as a test) | Give 911 its own dial-peer | [911 dial-peer](https://iptbuzz.blogspot.com/2026/12/cube-911-emergency-dial-peer.html) |
| Answered call drops after about 30 seconds | Repeated `200 OK`, then `Reason: Q.850;cause=86` | The Contact address the ACK goes to | [30 seconds or 15 minutes](https://iptbuzz.blogspot.com/2026/12/cube-calls-drop-after-30-seconds-or-15.html) |
| One side hears nothing | `tx:0/0` on one leg in `show call active voice brief` | The `bind media` interface on each dial-peer | [One-way audio](https://iptbuzz.blogspot.com/2026/12/cube-one-way-audio-wrong-sip-bind-media.html) |
| IVR ignores key presses | No payload 101 in the provider's `m=audio` line | `dtmf-relay` on both dial-peers | [DTMF](https://iptbuzz.blogspot.com/2026/12/cube-dtmf-not-working-ivr-ignores-key.html) |
| Dial-peer settings ignored | `pid:0 Answer` in `show call active voice brief` (a passing `Incoming Dial-peer=0` in the CCAPI debug is normal) | Match each neighbor with `incoming uri via` | [Wrong dial-peer](https://iptbuzz.blogspot.com/2026/12/cube-matches-wrong-dial-peer-488-or.html) |
| No ringback | 180 without SDP, or 183 with SDP but no RTP | Who is meant to play the ringing | [No ringback](https://iptbuzz.blogspot.com/2026/12/cube-no-ringback-180-vs-183-with-sdp.html) |
| Trunk will not register | 401 loops in `debug ccsip non-call` | Username, realm, stored password | [Registration](https://iptbuzz.blogspot.com/2026/12/cube-sip-trunk-registration-failing-401.html) |
| Dial-peer goes down after one missed OPTIONS | `DIALPEER_STATUS ... is Busied Out` | Bug CSCwq14252; compare your release | [Lab proof](https://iptbuzz.blogspot.com/2026/12/cube-dial-peer-busied-out-after-one.html) |
| No audio after server-group failover | RTP still going to the server that failed | Bug CSCws37828; compare your release | [Lab proof](https://iptbuzz.blogspot.com/2026/12/cube-no-audio-after-server-group.html) |

### Capture one call

```
clear logging
debug ccsip messages
debug voip ccapi inout
! make one test call
undebug all
show logging
```

Debugs add load. On a busy router, use a quiet period and log to the buffer, not the console.

## Check a saved log offline

`cube_triage.py` needs Python 3 and nothing else. It runs offline and lists any of the text signatures above that it finds, with line numbers.

```
python cube_triage.py cube-debug.txt
```

A match is a starting point, not proof of the cause. A clean result does not mean the call was healthy: one-way audio, DTMF, ringback and registration problems are not detected.

Logs hold phone numbers, addresses and sometimes credentials. Remove them before sharing a log or opening an issue here.

---
Notes by [IPT Buzz](https://iptbuzz.blogspot.com/). Not affiliated with Cisco. MIT license.
