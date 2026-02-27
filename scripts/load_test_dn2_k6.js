import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  vus: 20,
  duration: "30s",
  thresholds: {
    http_req_failed: ["rate<0.001"], // <= 0.1% failures
    http_req_duration: ["p(95)<200"],
  },
};

const BASE_URL = __ENV.BASE_URL || "http://localhost:8000";

export default function () {
  const response = http.get(`${BASE_URL}/health`);
  check(response, {
    "status 200": (r) => r.status === 200,
  });
  sleep(0.2);
}
