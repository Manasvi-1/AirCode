# Air-Gap Proof Notes — AirCode

**Date:** YYYY-MM-DD  
**Operator:**  
**Machine:** (AC-Dev candidate / hostname)  
**OS:** Ubuntu 24.04  
**GPU / VRAM:**  
**Runtime:** Ollama + model tag:  
**Desk:** Code - OSS / VS Code + Continue  

---

## 1. Purpose

Record reproducible evidence that AirCode Desk completions + chat work with **no internet egress**.

---

## 2. Pre-check (online OK)

```bash
# Paste outputs or attach files
nvidia-smi --query-gpu=name,memory.total --format=csv
ollama list
curl -s http://127.0.0.1:11434/api/tags | head
ip route show
```

**Result:** pass / fail  
**Notes:**

---

## 3. Egress removal method used

Pick one and document exactly:

- [ ] Physical unplug Ethernet / disable Wi-Fi  
- [ ] `nmcli networking off`  
- [ ] Interface down: `sudo ip link set <iface> down`  
- [ ] UFW default deny outgoing (with loopback allow)  
- [ ] Other: ________

**Commands run:**

```bash
# paste
```

**Undo commands (required before leaving machine):**

```bash
# paste
```

---

## 4. Proof — no default route

```bash
ip route show
# Expected: no "default via ..."
```

**Screenshot / file path:** `~/aircode-bootstrap/…`

---

## 5. Proof — Desk still works

| Test | Pass? | Notes |
|---|---|---|
| Inline completion in editor | Y/N | |
| Chat reply from local model | Y/N | |
| (Optional) RAG question with citation | Y/N | |

**Failure if:** Desk silently fell back to a cloud model, or request hung waiting on DNS/internet.

---

## 6. Proof — unexpected egress check (optional but preferred)

```bash
# Example: while reproducing chat, watch connections
sudo ss -tunap | grep -v 127.0.0.1
# or tcpdump on WAN iface — should be quiet in air-gap mode
```

**Result:**

---

## 7. Audit log sample (Day 5+)

```bash
tail -n 3 ~/aircode-bootstrap/audit-proxy/audit.jsonl
```

Confirm: metadata only (no full prompt) unless explicitly testing opt-in.

---

## 8. Restore networking

- [ ] Undo applied  
- [ ] `ip route` shows expected default  
- [ ] apt/DNS works again if this is a daily driver  

---

## 9. Sign-off

**Demo reliable offline?** Y/N  
**Blockers:**  
**Next fix:**  

**Signature / initials:** ________
