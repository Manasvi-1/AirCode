# Offline coding eval harness

## Automated (GPU-free)

```bash
# Local artifact checks (no gateway required)
python3 evals/airgap-demo.py --offline-only

# Against a running gateway
AIRCODE_API_TOKEN=dev-token python3 evals/airgap-demo.py --gateway http://127.0.0.1:8080
```

## Manual demo (design partner)

1. Explain auth flow in a sample repo (RAG citations).
2. Fix a failing unit test via chat + `/v1/agent/apply` with `confirm:true`.
3. Answer a policy question from indexed Markdown.
4. Unplug NIC / show no default route.

Do not send eval prompts to cloud models.
