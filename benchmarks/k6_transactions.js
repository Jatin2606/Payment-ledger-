import http from 'k6/http';
import { check } from 'k6';

export const options = {
  scenarios: {
    ledger_posts: {
      executor: 'constant-vus',
      vus: Number(__ENV.VUS || 25),
      duration: __ENV.DURATION || '30s',
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<250', 'p(99)<400'],
  },
};

const BASE_URL = __ENV.BASE_URL || 'http://127.0.0.1:8000';
const WALLET_ACCOUNT_ID = __ENV.WALLET_ACCOUNT_ID;
const SETTLEMENT_ACCOUNT_ID = __ENV.SETTLEMENT_ACCOUNT_ID;

if (!WALLET_ACCOUNT_ID || !SETTLEMENT_ACCOUNT_ID) {
  throw new Error('WALLET_ACCOUNT_ID and SETTLEMENT_ACCOUNT_ID environment variables are required');
}

export default function () {
  const payload = JSON.stringify({
    reference: `PAY-${__VU}-${__ITER}-${Date.now()}`,
    idempotency_key: `IK-${__VU}-${__ITER}-${Date.now()}`,
    description: 'Concurrent payment benchmark',
    currency: 'USD',
    entries: [
      {
        account_id: WALLET_ACCOUNT_ID,
        direction: 'debit',
        amount: '10.00',
      },
      {
        account_id: SETTLEMENT_ACCOUNT_ID,
        direction: 'credit',
        amount: '10.00',
      },
    ],
  });

  const res = http.post(`${BASE_URL}/api/v1/transactions`, payload, {
    headers: { 'Content-Type': 'application/json' },
  });

  check(res, {
    'status is 201': (r) => r.status === 201,
  });
}

