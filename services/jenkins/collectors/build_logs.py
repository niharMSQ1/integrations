"""Collector: per-job last build summaries."""

from __future__ import annotations

from typing import Any

from ..client import JenkinsClient
from ._common import envelope


def collect(client: JenkinsClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/api/json"
    result = client.try_get_json(
        endpoint,
        params={"tree": "jobs[name,lastBuild[number,result,duration,timestamp,url]]"},
    )
    if result["status"] != "ok":
        return envelope(template, status=result["status"], reason=result.get("reason"))

    data = result["data"]
    jobs = data.get("jobs") or []
    summaries: list[dict[str, Any]] = []
    success = failed = unstable = aborted = no_build = 0
    for j in jobs:
        if not isinstance(j, dict):
            continue
        last = j.get("lastBuild") or {}
        result_code = last.get("result")
        summaries.append(
            {
                "job": j.get("name"),
                "build_number": last.get("number"),
                "result": result_code,
                "duration_ms": last.get("duration"),
                "timestamp_ms": last.get("timestamp"),
                "url": last.get("url"),
            }
        )
        if not last:
            no_build += 1
        elif result_code == "SUCCESS":
            success += 1
        elif result_code == "FAILURE":
            failed += 1
        elif result_code == "UNSTABLE":
            unstable += 1
        elif result_code == "ABORTED":
            aborted += 1
    return envelope(
        template,
        status="ok",
        summary={
            "job_count": len(summaries),
            "success": success,
            "failed": failed,
            "unstable": unstable,
            "aborted": aborted,
            "no_build": no_build,
        },
        raw={"builds": summaries},
    )
