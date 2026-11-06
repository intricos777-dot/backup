<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# session-log

Daily archive of agent work on this host: what was asked, what was done, and
what is still unfinished. Generated — the markdown and JSON are written by
`capture-day.py` in `../session-log-tools`, not edited by hand.

**Private repo.** It contains real session text. Keep it private.

## Layout

    sessions/YYYY-MM-DD.md   one file per day: sessions, prompts, token counts
    data/YYYY-MM-DD.json     the same day, machine-readable
    work/open-items.md      uncommitted repos and open threads, regenerated
                            fresh on every run (always current, not per-day)

## Running it

    python3 ../session-log-tools/capture-day.py                  # today
    python3 ../session-log-tools/capture-day.py --date 2026-09-26
    python3 ../session-log-tools/capture-day.py --dry-run         # no writes
    python3 ../session-log-tools/test-redact.py                   # 15 assertions

A systemd timer runs this at 23:40 local, then commits and pushes. See
`../session-log-tools/session-log.service` and `.timer`.

## Redaction

Session text can contain credentials that were pasted in, tokens echoed back
by a tool, or the contents of 0600 files. All of it gets pushed, so
`capture-day.py` runs every prompt through a redactor before writing:

    GitHub classic + fine-grained PATs, OpenAI/Anthropic/Google/AWS/Slack keys,
    bearer headers, JWTs, PEM private-key blocks, and generic
    password/secret/token/api_key assignments in both env and JSON form.

It also hashes the live `~/.lia-cli/inbox/token` and masks that exact value if
it ever appears in a transcript.

When anything is masked, the day's markdown carries a **Redaction notice**
listing which patterns fired and how many times. `data/*.json` records the same
counts under `redactions`, so an unexpected spike is visible without reading
prose.

`test-redact.py` asserts 15 real-world secret shapes are masked and that clean
text passes through untouched. Run it after touching `RULES` — two of the
patterns were wrong on the first attempt (`\b` does not fire before `PASSWORD`
in `DB_PASSWORD=`, and a separator group that allowed a quote only before `:`
missed the `KEY="value"` env form entirely).

This is a safety net, not a guarantee. A secret in a shape none of the rules
recognise will be archived verbatim. If you paste a credential into a session,
delete the day's file and re-capture after rotating the credential.

## Known blemishes in the history

Commit `38fd8d0` has a garbled message: `log: capture /home/livings/.config/
systemd/user-.../credentials/session-log.service agent sessions`. systemd
expanded `%Y-%m-%d` as *credential* specifiers rather than as a date. The unit
now builds the message with `date +%F` instead, but that commit is already
published and rewriting published history for a cosmetic message is not worth
a force-push. Its *content* is correct; only the subject line is wrong.
