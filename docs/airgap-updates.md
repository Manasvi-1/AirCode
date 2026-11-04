# Air-gap updates

1. Build pipeline produces OS delta + container/model pack + SBOM + signatures (`cosign`).
2. Release: `aircode-update-YYYY.MM.DD.tar` + `.sig` + checksums on offline media.
3. Admin → Apply update from media → verify against **pinned root key** → reboot.
4. Rollback: retain previous generation (N-1).

Scripts: `scripts/sign-release.sh`, `scripts/apply-update.sh` (stubs — refuse unsigned).
