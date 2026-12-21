"""Charge : 200 requetes, 10 en parallele. python tests/charge.py [URL]"""
import os
if os.path.exists("certs/client.pem"):          # fait confiance a notre certificat local pour HTTPS
    os.environ["REQUESTS_CA_BUNDLE"] = "certs/client.pem"
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

URL = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000") + "/v1/predict"
CORPS = {"product": "Laptop", "country": "France", "quantity": 2, "month": 11, "dayofweek": 2}
CLE = {"X-API-Key": sys.argv[2]} if len(sys.argv) > 2 else {}


def un_appel(_):
    t = time.perf_counter()
    r = requests.post(URL, json=CORPS, headers=CLE, timeout=30)
    return (time.perf_counter() - t) * 1000, r.status_code


debut = time.perf_counter()
with ThreadPoolExecutor(10) as ex:
    res = list(ex.map(un_appel, range(200)))
total = time.perf_counter() - debut
ms = sorted(r[0] for r in res)
print(f"200 requetes en {total:.1f} s -> {200 / total:.0f} req/s")
print(f"latence mediane {statistics.median(ms):.0f} ms | p95 {ms[int(.95 * len(ms))]:.0f} ms")
print("codes :", {c: sum(1 for r in res if r[1] == c) for c in set(r[1] for r in res)})
