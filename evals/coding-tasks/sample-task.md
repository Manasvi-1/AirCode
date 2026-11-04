# Sample task — offline demo

**Setup:** Gateway healthy, Desk → `http://<appliance>:8080/v1`, NIC unplugged.

1. Index `packages/policy/acceptable-use.md` via `POST /v1/rag/index`.
2. Ask Desk: "What is AirCode's rule about training on customer code?"
3. Expect answer grounded in policy with no egress.
