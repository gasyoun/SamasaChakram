#!/usr/bin/env python3
"""SC-H6 blinded cross-family probe over the 58 samāsa leaf subtypes.

Reuses the leak-free STATES, GOLD curator mapping, QUESTION_TEXT, and 58-leaf
taxonomy loader from `samasa_subtype_jev_choice_probe.py` so prompt content stays
identical to H5278 (no duplicate prompt definitions, `--prior` strictly OFF).

Supports OpenAI-compatible HTTP providers via a uniform PROVIDERS table:
  - deepseek    -> https://api.deepseek.com/chat/completions
  - nvidia      -> https://integrate.api.nvidia.com/v1/chat/completions
  - openrouter  -> https://openrouter.ai/api/v1/chat/completions

Credentials are resolved from the provider's env var first (e.g.
DEEPSEEK_API_KEY, NVIDIA_API_KEY, OPENROUTER_API_KEY) and then from the user's
local OpenCode auth store (`~/.local/share/opencode/auth.json`) — never logged
or written to disk. Dry-run by default; pass `--run` for live execution.
Stdlib only; Python >= 3.9.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import importlib.util
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
DEFAULT_TAXONOMY = HERE / "samasacakra-taxonomy.json"

PROVIDERS: dict[str, dict[str, Any]] = {
    "deepseek": {
        "endpoint": "https://api.deepseek.com/chat/completions",
        "env_var": "DEEPSEEK_API_KEY",
        "auth_key": "deepseek",
        "default_model": "deepseek-flash",
        "json_mode": True,
    },
    "nvidia": {
        "endpoint": "https://integrate.api.nvidia.com/v1/chat/completions",
        "env_var": "NVIDIA_API_KEY",
        "auth_key": "nvidia",
        "default_model": "nvidia/nemotron-3-ultra-550b-a55b",
        "json_mode": False,
    },
    "openrouter": {
        "endpoint": "https://openrouter.ai/api/v1/chat/completions",
        "env_var": "OPENROUTER_API_KEY",
        "auth_key": "openrouter",
        "default_model": "deepseek/deepseek-v3.2",
        "json_mode": True,
    },
}

SYSTEM_PROMPT = (
    "You are an expert Sanskrit grammarian classifying Sanskrit compounds "
    "(samāsa) according to the provided 58-leaf samāsa-cakra taxonomy.\n"
    "Classify the compound as a WHOLE (top-level classification). "
    "Copy EXACTLY ONE ASCII option id verbatim from Allowed Options (never convert ids to IAST diacritics).\n"
    "Reply with a single valid JSON object and nothing else:\n"
    '{"choice": "<exact_option_id>", "confidence": <float between 0.0 and 1.0>}'
)


def load_base_probe():
    """Import STATES, GOLD, taxonomy loader, and criteria builder from H5278."""
    path = HERE / "samasa_subtype_jev_choice_probe.py"
    spec = importlib.util.spec_from_file_location("samasa_subtype_jev_choice_probe", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import base probe at {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def format_user_prompt(state: str, question: str, criteria: dict[str, str]) -> str:
    """Format state + question + 58 option descriptions cleanly as one prompt."""
    options_block = "\n".join(f"- {k}: {v}" for k, v in criteria.items())
    return (
        f"{state}\n\n"
        f"Question: {question}\n\n"
        f"Allowed Options ({len(criteria)} leaf ids):\n{options_block}\n\n"
        'Return JSON: {"choice": "<exact_option_id>", "confidence": <0.0..1.0>}'
    )


def parse_choice_response(raw_text: str, valid_ids: set[str]) -> tuple[str, float]:
    """Parse strict JSON object and validate choice against the 58 leaf ids."""
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE | re.DOTALL).strip()
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not m:
            raise ValueError(f"non-JSON model output: {raw_text[:200]!r}")
        payload = json.loads(m.group(0))
    if not isinstance(payload, dict):
        raise ValueError(f"expected JSON object, got {type(payload).__name__}")
    choice = str(payload.get("choice", "")).strip()
    if choice not in valid_ids:
        raise ValueError(f"choice {choice!r} not in 58 allowed leaf ids")
    try:
        conf = float(payload.get("confidence", 0.5))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"invalid confidence {payload.get('confidence')!r}") from exc
    conf = max(0.0, min(1.0, conf))
    return choice, conf


def _extract_message_text(body: dict[str, Any]) -> str:
    choices = body.get("choices") or []
    if not choices:
        raise ValueError(f"missing choices in response: {body}")
    msg = choices[0].get("message") or {}
    content = msg.get("content", "")
    if isinstance(content, list):
        content = "".join(
            part.get("text", "") for part in content if isinstance(part, dict)
        )
    return str(content)


def resolve_api_key(provider: str) -> str:
    """Resolve provider API key from env var or ~/.local/share/opencode/auth.json."""
    cfg = PROVIDERS[provider]
    val = os.environ.get(cfg["env_var"], "").strip()
    if val:
        return val
    auth_path = Path.home() / ".local" / "share" / "opencode" / "auth.json"
    if auth_path.exists():
        try:
            auth = json.loads(auth_path.read_text(encoding="utf-8"))
            entry = auth.get(cfg["auth_key"], {})
            key = str(entry.get("key") or entry.get("apiKey") or "").strip()
            if key:
                return key
        except (OSError, json.JSONDecodeError):
            pass
    return ""


def call_chat_completion(
    *,
    provider: str,
    api_key: str,
    model: str,
    user_prompt: str,
    valid_ids: set[str],
    temperature: float = 0.0,
    timeout_s: int = 90,
    attempts: int = 3,
    backoff_s: float = 4.0,
) -> tuple[str, float, dict[str, Any]]:
    """Call OpenAI-compatible /chat/completions with retries on HTTP/schema errors."""
    cfg = PROVIDERS[provider]
    req_body: dict[str, Any] = {
        "model": model,
        "temperature": temperature,
        "max_tokens": 512,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    }
    if cfg["json_mode"]:
        req_body["response_format"] = {"type": "json_object"}
    if provider == "nvidia":
        req_body["chat_template_kwargs"] = {"enable_thinking": False}
    data = json.dumps(req_body, ensure_ascii=False).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    if provider == "openrouter":
        headers["HTTP-Referer"] = "https://github.com/gasyoun/SamasaChakram"
        headers["X-Title"] = "SamasaChakram SC-H6 Cross-Family Probe"

    last_err: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            req = urllib.request.Request(
                cfg["endpoint"], data=data, headers=headers, method="POST"
            )
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            text = _extract_message_text(body)
            choice, conf = parse_choice_response(text, valid_ids)
            return choice, conf, body
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError, KeyError) as exc:
            last_err = exc
            if isinstance(exc, urllib.error.HTTPError):
                err_txt = exc.read().decode("utf-8", errors="replace")[:300]
                last_err = RuntimeError(f"HTTP {exc.code}: {err_txt}")
                if exc.code in (400, 401, 403, 404):
                    raise last_err
            if attempt < attempts:
                time.sleep(backoff_s * attempt)
    raise RuntimeError(f"{provider} call failed after {attempts} attempts: {last_err}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    ap.add_argument("--provider", choices=sorted(PROVIDERS), default="deepseek")
    ap.add_argument("--model", type=str, default=None, help="Override provider default model.")
    ap.add_argument("--out", type=Path, default=None, help="Output results JSON path.")
    ap.add_argument("--limit", type=int, default=0, help="Only evaluate first N stems.")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--timeout", type=int, default=120, help="Per-request HTTP timeout (seconds).")
    ap.add_argument("--workers", type=int, default=4, help="Concurrent API workers for --run.")
    ap.add_argument("--run", action="store_true", help="Live API execution (default: dry-run).")
    args = ap.parse_args(argv)

    model = args.model or PROVIDERS[args.provider]["default_model"]
    base = load_base_probe()
    leaves = base.load_leaves(args.taxonomy)
    criteria = base.build_criteria(leaves)
    valid_ids = set(criteria.keys())
    stems = [s for s in base.GOLD if s in base.STATES]
    missing = sorted(set(base.GOLD) - set(base.STATES))
    if missing:
        sys.exit(f"missing leak-free states for gold compounds: {missing}")
    if args.limit:
        stems = stems[: args.limit]

    api_key = resolve_api_key(args.provider) if args.run else ""
    if args.run and not api_key:
        sys.exit(f"missing credentials for provider={args.provider!r} ({PROVIDERS[args.provider]['env_var']} or opencode auth)")

    results_by_idx: dict[int, dict[str, Any]] = {}
    prompts = [format_user_prompt(base.build_state(s), base.QUESTION_TEXT, criteria) for s in stems]

    if not args.run:
        for idx, (stem, user_prompt) in enumerate(zip(stems, prompts), 1):
            gold = base.GOLD[stem]
            print(f"[dry-run {idx}/{len(stems)}] {stem}: provider={args.provider} model={model} chars={len(user_prompt)} gold={gold}", flush=True)
        return 0

    def _run_one(item: tuple[int, str, str]) -> tuple[int, dict[str, Any]]:
        idx, stem, user_prompt = item
        gold = base.GOLD[stem]
        choice, conf, body = call_chat_completion(
            provider=args.provider,
            api_key=api_key,
            model=model,
            user_prompt=user_prompt,
            valid_ids=valid_ids,
            temperature=args.temperature,
            timeout_s=args.timeout,
        )
        usage = body.get("usage", {})
        cost = usage.get("cost")
        hit = choice == gold
        rec = {
            "stem": stem,
            "gold": gold,
            "predicted": choice,
            "confidence": round(conf, 4),
            "hit": hit,
            "usage": usage,
            "cost_usd": cost,
            "model": body.get("model", model),
        }
        return idx, rec

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futs = [pool.submit(_run_one, (idx, stem, up)) for idx, (stem, up) in enumerate(zip(stems, prompts), 1)]
        for fut in concurrent.futures.as_completed(futs):
            idx, rec = fut.result()
            results_by_idx[idx] = rec
            print(
                f"[{idx}/{len(stems)}] {rec['stem']}: pred={rec['predicted']!r} gold={rec['gold']!r} conf={rec['confidence']:.2f} hit={rec['hit']}",
                flush=True,
            )

    results = [results_by_idx[idx] for idx in range(1, len(stems) + 1)]
    hits = sum(1 for r in results if r["hit"])
    total_cost = sum(float(r["cost_usd"]) for r in results if isinstance(r.get("cost_usd"), (int, float)))

    if args.out:
        payload = {
            "probe": "SC-H6 cross-family samasa-subtype choice",
            "provider": args.provider,
            "model": model,
            "n_options": len(criteria),
            "temperature": args.temperature,
            "prior": {"enabled": False},
            "hits": hits,
            "total": len(results),
            "accuracy": round(hits / len(results), 4) if results else 0.0,
            "total_cost_usd": round(total_cost, 6),
            "items": results,
        }
        args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {args.out} ({hits}/{len(results)} = {payload['accuracy']:.1%}, cost=${total_cost:.6f})", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
