"""Exercise the local teaching UI with isolated databases and a fake model."""
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'examples' / 'enterprise-agent-lab'))
from server import make_server
from test_model_http import FakeProvider


def main():
    chrome = shutil.which('google-chrome') or '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    if not Path(chrome).is_file():
        raise RuntimeError('Chrome not found')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
        root = Path(temporary)
        servers = [make_server(str(root / 'offline.sqlite3'), port=0),
                   make_server(str(root / 'model.sqlite3'), port=0, provider_factory=FakeProvider)]
        threads = [threading.Thread(target=server.serve_forever, daemon=True) for server in servers]
        for thread in threads:
            thread.start()
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            debug_port = sock.getsockname()[1]
        browser = None
        try:
            browser = subprocess.Popen([chrome, '--headless=new', '--no-sandbox', '--disable-dev-shm-usage',
                                        '--disable-gpu', f'--remote-debugging-port={debug_port}',
                                        f'--user-data-dir={root / "chrome"}', 'about:blank'],
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            debug = f'http://127.0.0.1:{debug_port}/'
            for _ in range(100):
                try:
                    with urlopen(debug + 'json/version', timeout=1) as response:
                        if response.status == 200:
                            break
                except (URLError, OSError):
                    time.sleep(.1)
            else:
                raise RuntimeError('Local Chrome did not start')
            env = {**os.environ, 'LAB_OFFLINE_URL': f'http://127.0.0.1:{servers[0].server_port}/',
                   'LAB_FAKE_MODEL_URL': f'http://127.0.0.1:{servers[1].server_port}/', 'CHROME_DEBUG_URL': debug}
            subprocess.run(['node', 'scripts/check-enterprise-lab-browser.mjs'], cwd=ROOT, env=env, check=True)
        finally:
            if browser is not None:
                try:
                    os.killpg(browser.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    browser.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(browser.pid, signal.SIGKILL)
                    browser.wait()
            for server in servers:
                server.shutdown()
                server.server_close()
            for thread in threads:
                thread.join(timeout=3)


if __name__ == '__main__':
    main()
