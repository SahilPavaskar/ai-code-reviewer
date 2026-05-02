from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from .models import Finding, Severity


SYSTEM_PROMPT = """You are a senior code reviewer. Focus on correctness, security, reliability, and tests.
Return only JSON with a top-level "findings" array. Each finding must include severity, title,
message, and optional file_path and line_number. Avoid style nitpicks."""


def review_with_openai(diff_text: str, model: str | None = None) -> list[Finding]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return []

    endpoint = os.getenv("AI_REVIEWER_ENDPOINT", "https://api.openai.com/v1/chat/completions")
    selected_model = model or os.getenv("AI_REVIEWER_MODEL", "gpt-4o-mini")
    trimmed_diff = diff_text[:60_000]
    payload = {
        "model": selected_model,
        "temperature": 0.1,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Review this unified diff:\n\n{trimmed_diff}"},
        ],
    }
    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            body = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return [
            Finding(
                severity=Severity.LOW,
                title="AI review unavailable",
                message=f"Model-backed review could not complete: {exc}",
                source="ai",
            )
        ]

    content = body.get("choices", [{}])[0].get("message", {}).get("content", "{}")
    try:
        parsed = json.loads(content)
    except json.JSONDecodeError:
        return [
            Finding(
                severity=Severity.LOW,
                title="AI review returned non-JSON",
                message="The model response could not be parsed, so only deterministic findings are reliable.",
                source="ai",
            )
        ]

    findings: list[Finding] = []
    for item in parsed.get("findings", []):
        severity = _severity_from_model(str(item.get("severity", "low")))
        findings.append(
            Finding(
                severity=severity,
                title=str(item.get("title", "AI finding"))[:120],
                message=str(item.get("message", "")).strip(),
                file_path=item.get("file_path"),
                line_number=_safe_int(item.get("line_number")),
                source="ai",
            )
        )
    return [finding for finding in findings if finding.message]


def _severity_from_model(value: str) -> Severity:
    normalized = value.lower().strip()
    if normalized in {"critical", "high"}:
        return Severity.HIGH
    if normalized in {"medium", "moderate"}:
        return Severity.MEDIUM
    return Severity.LOW


def _safe_int(value: object) -> int | None:
    try:
        return int(value) if value is not None else None
    except (TypeError, ValueError):
        return None

