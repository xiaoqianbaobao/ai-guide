#!/usr/bin/env bash
# Start isolated loopback services for one browser audit and always clean up.
set -eu
case "${1:-}" in
  check:interactive-browser|check:mermaid-browser|check:reading-browser|check:copy-browser) ;;
  *) printf '未知浏览器检查\n' >&2; exit 2 ;;
esac
audit_dir="$(mktemp -d)"
chrome_dir="$(mktemp -d)"
ln -s "$PWD/dist" "$audit_dir/ai-guide"
python3 -m http.server 18937 --bind 127.0.0.1 --directory "$audit_dir" > /tmp/ai-guide-http.log 2>&1 &
server_pid=$!
google-chrome --headless --no-sandbox --disable-dev-shm-usage --disable-gpu --remote-debugging-address=127.0.0.1 --remote-debugging-port=18938 --user-data-dir="$chrome_dir" about:blank > /tmp/ai-guide-chrome.log 2>&1 &
chrome_pid=$!
cleanup() {
  result=$?
  trap - EXIT
  kill "$server_pid" "$chrome_pid" 2>/dev/null || true
  wait "$server_pid" "$chrome_pid" 2>/dev/null || true
  rm -rf "$audit_dir" "$chrome_dir" || true
  exit "$result"
}
trap cleanup EXIT
if ! curl --fail --silent --retry 20 --retry-delay 1 --retry-connrefused http://127.0.0.1:18938/json/version > /dev/null; then
  printf '::error::无法连接本机 Chrome 调试端点\n' >&2
  tail -20 /tmp/ai-guide-chrome.log >&2 || true
  exit 1
fi
status=0
npm run "$1" > "$audit_dir/result.log" 2>&1 || status=$?
cat "$audit_dir/result.log"
if [ "$status" -ne 0 ]; then
  # Public workflow annotations contain only the tail of this public-site audit.
  python3 - "$audit_dir/result.log" <<'PY'
import sys
from pathlib import Path
lines = Path(sys.argv[1]).read_text(errors='replace').splitlines()[-25:]
message = '\n'.join(lines).replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')
print('::error::' + message)
PY
fi
exit "$status"
