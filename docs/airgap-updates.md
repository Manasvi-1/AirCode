# Air-gap updates

1. Build pipeline produces OS delta + container/model pack + SBOM + signatures (`cosign`).
2. Release: `aircode-update-YYYY.MM.DD.tar` + `.sig` + checksums on offline media.
3. Admin → Apply update from media → verify against **pinned root key** → reboot.
4. Rollback: retain previous generation (N-1).

Model-weight USB packs (separate from OS/app updates): [`docs/operations/model-packs.md`](operations/model-packs.md) · `scripts/verify-model-pack.py`.

## Scripts

| Script | Role |
|---|---|
| `scripts/verify-update.py` | Offline verify (HMAC bootstrap for CI; cosign when available) |
| `scripts/verify-model-pack.py` | Offline model-pack sha256 + optional HMAC (`pack.sig`) |
| `scripts/fetch-model-pack.sh` | **Founder/dev_tether only** — `ollama pull` wrapper (not for customer images) |
| `scripts/sign-release.sh` | Cosign sign-blob (founder offline key) |
| `scripts/apply-update.sh` | Verify then apply; `AIRCODE_UPDATE_DRY_RUN=1` verify-only |
| Admin API | `POST /admin/updates/verify` · `POST /admin/model-packs/verify` (allowlisted media paths) |

### HMAC bootstrap (CI / founder dry-run)

```bash
echo 'dev-only-key' > /tmp/root.hmac
python3 scripts/verify-update.py --bundle update.tar --key /tmp/root.hmac --sign
AIRCODE_ROOT_PUBKEY=/tmp/root.hmac AIRCODE_UPDATE_DRY_RUN=1 \
  bash scripts/apply-update.sh update.tar
```

Production customer images should pin a cosign public key at `/etc/aircode/root.pub` and refuse unsigned media.
