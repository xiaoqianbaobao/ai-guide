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
trap 'kill "$server_pid" "$chrome_pid" 2>/dev/null || true; rm -rf "$audit_dir" "$chrome_dir"' EXIT
curl --fail --silent --retry 20 --retry-delay 1 --retry-connrefused http://127.0.0.1:18938/json/version > /dev/null
npm run "$1"
