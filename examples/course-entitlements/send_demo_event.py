"""Send one signed local demo event; this script never contacts a payment provider."""
import argparse
import hashlib
import hmac
import json
import os
import secrets
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('order_id')
    parser.add_argument('--state', choices=('paid', 'refunded'), required=True)
    parser.add_argument('--version', type=int, required=True)
    parser.add_argument('--base-url', default='http://127.0.0.1:8765')
    args = parser.parse_args()
    secret = os.environ.get('COURSE_DEMO_WEBHOOK_SECRET', '').encode('utf-8')
    if len(secret) < 32:
        raise SystemExit('请设置至少 32 字节的 COURSE_DEMO_WEBHOOK_SECRET。')
    event = {
        'event_id': 'event_' + secrets.token_urlsafe(12),
        'order_id': args.order_id,
        'amount_minor': 100,
        'currency': 'CNY',
        'state': args.state,
        'version': args.version,
    }
    raw = json.dumps(event, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
    signature = hmac.new(secret, raw, hashlib.sha256).hexdigest()
    request = Request(
        args.base_url.rstrip('/') + '/api/demo/payment-events',
        data=raw,
        headers={'Content-Type': 'application/json', 'X-Demo-Signature': signature},
        method='POST',
    )
    with urlopen(request, timeout=3) as response:
        print(response.read().decode('utf-8'))


if __name__ == '__main__':
    main()
