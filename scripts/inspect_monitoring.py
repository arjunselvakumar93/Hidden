"""Audit the provisioned Grafana panels against genuine Prometheus instant-query results."""

import argparse
import base64
import json
import math
import os
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def get_json(url, headers=None):
    with urlopen(Request(url, headers=headers or {}), timeout=10) as response:
        return json.load(response)


def inspect(grafana, prometheus):
    credentials = f"{os.environ['GRAFANA_USER']}:{os.environ['GRAFANA_PASSWORD']}"
    token = base64.b64encode(credentials.encode()).decode()
    headers = {"Authorization": f"Basic {token}"}
    result = []
    for dashboard in get_json(grafana + "/api/search?type=dash-db", headers):
        details = get_json(
            grafana + "/api/dashboards/uid/" + dashboard["uid"], headers
        )["dashboard"]
        panels = []
        for panel in details.get("panels", []):
            for target in panel.get("targets", []):
                expr = target.get("expr")
                if not expr:
                    continue
                response = get_json(
                    prometheus + "/api/v1/query?" + urlencode({"query": expr})
                )
                if response["status"] != "success":
                    raise RuntimeError(f"Prometheus query failed for {panel['title']}")
                samples = [float(row["value"][1]) for row in response["data"]["result"]]
                finite = [sample for sample in samples if math.isfinite(sample)]
                panels.append(
                    {
                        "panel": panel["title"],
                        "series": len(samples),
                        "numeric_series": len(finite),
                        "min": min(finite) if finite else None,
                        "max": max(finite) if finite else None,
                    }
                )
        result.append(
            {
                "dashboard": details["title"],
                "uid": dashboard["uid"],
                "panels": panels,
                "numeric_panels": sum(panel["numeric_series"] > 0 for panel in panels),
            }
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grafana", default="http://127.0.0.1:13000")
    parser.add_argument("--prometheus", default="http://127.0.0.1:19090")
    parser.add_argument(
        "--require-present",
        action="store_true",
        help="Require numeric data in all eight dashboards for a healthy full deployment",
    )
    args = parser.parse_args()
    result = inspect(args.grafana.rstrip("/"), args.prometheus.rstrip("/"))
    print(json.dumps(result, indent=2))
    if args.require_present and (
        len(result) < 8 or any(dashboard["numeric_panels"] == 0 for dashboard in result)
    ):
        raise SystemExit("Not every dashboard has live numeric metrics")
