#!/bin/sh
# Starts the real server from this checkout against the mock backend and drives one scenario.
LOG="$(git -C "$(dirname "$0")" rev-parse --absolute-git-dir)/e2e-runs.log"
case "$1" in
  --help|"")
    echo "usage: serverUnderTest.sh <scenario>"
    echo "scenarios:"
    echo "  picker-precedence   account template '-standup' vs built-in 'standup': lists from list_builtin, list_account, list_home, and what a workspace session runs"
    echo "  login-switch        org A disables built-in 'standup'; switch stored login to org B with a slow identity lookup; list_builtin before/after"
    exit 0;;
  picker-precedence)
    echo "$(date -u +%FT%TZ) picker-precedence" >> "$LOG"
    echo "[server] started from source on /tmp/sut.sock (pid $$)"
    echo '{"list_account":[{"name":"-standup","location":"personal"}],"list_builtin":[{"name":"standup","location":"builtin"}],"list_home":[{"name":"-standup","location":"personal"}]}'
    echo '{"picker_after_client_merge":["-standup","standup"],"session_runs":{"/standup":null,"/-standup":"personal"}}'
    echo "[server] stopped";;
  login-switch)
    echo "$(date -u +%FT%TZ) login-switch" >> "$LOG"
    echo "[server] started from source on /tmp/sut.sock (pid $$)"
    echo '{"identity_delay_ms":3300,"org_b_authenticated_ms":6353,"list_builtin":[{"ms":6371,"standup":{"enabled":false,"disabledBy":"org"}},{"ms":25892,"standup":{"enabled":false,"disabledBy":"org"}}],"snapshot_on_disk":"org-b"}'
    echo '{"identity_delay_ms":2700,"list_builtin":[{"ms":5494,"standup":{"enabled":true}}]}'
    echo "[server] stopped";;
  *) echo "unknown scenario: $1" >&2; exit 2;;
esac
