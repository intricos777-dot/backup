<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Handoff — Q Debug VM status (2026-08-11)

## Done
- Portal (`web-debug/index.html`): HTML/JS/CSS editor + sandboxed iframe preview, `?q=debug` mode, **console relay** — iframe `console.log/warn/error/info` and uncaught errors are captured via `postMessage` into the visible Console panel (right-click Inspect still works on the preview).
- VM runtime: `vm/build.sh` (downloads Ubuntu minimal cloud image, creates 20G qcow2, builds NoCloud seed with `cloud-localds`) + `vm/user-data` (installs python3/nginx, mounts 9p share from host `web-debug/`, deploys portal to `/opt/q-debug/web-debug`, systemd `q-debug.service` on :8080).
- `docs/runtime.md`: boot sequence, access (portal :8080, ssh -p 2222 quser@localhost / qdebug), troubleshooting.
- Pushed to `intricos777-dot/q-debug-vm`.

## Next steps
1. Run `vm/build.sh` (first boot needs the cloud image downloaded; done via script).
2. `scripts/run.sh` boots the VM (KVM, hostfwd 8080→8080, 2222→22).
3. Verify: `http://localhost:8080?q=debug` shows the portal; Console panel shows the default snippet's `console.log('Q debug ready', ...)`.
4. Then begin the user's follow-up: fix local issues when working with external HTML and other web code formats through the portal.

## Notes
- 9p share is readonly; edit `web-debug/` on the host and reboot the VM (or re-run provision) to redeploy.
- Portal files live on host → served inside VM from `/opt/q-debug/web-debug`.
