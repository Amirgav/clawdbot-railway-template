#!/usr/bin/env python3
"""CLI helper for Tavily Search API."""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from typing import List, Optional

API_URL = "https://api.tavily.com/search"


def parse_list(values: Optional[List[str]]) -> Optional[List[str]]:
    if not values:
        return None
    cleaned: List[str] = []
    for item in values:
        if not item:
            continue
        parts = [p.strip() for p in item.split(",") if p.strip()]
        cleaned.extend(parts)
    return cleaned or None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Query the Tavily Search API and print the JSON response."
    )
    parser.add_argument("query", help="Search query string")

    parser.add_argument(
        "--search-depth",
        choices=["basic", "advanced"],
        help="basic (fast) or advanced (slower but deeper crawl)",
    )
    parser.add_argument(
        "--topic",
        choices=["general", "news"],
        help="Optimize rankings for general web or time-sensitive news",
    )
    parser.add_argument(
        "--max-results",
        type=int,
        metavar="N",
        help="Limit number of result objects Tavily returns (default per API)",
    )
    parser.add_argument(
        "--include-answer",
        action="store_true",
        help="Ask Tavily to synthesize an 'answer' summary",
    )
    parser.add_argument(
        "--include-images",
        action="store_true",
        help="Include image search results when supported",
    )
    parser.add_argument(
        "--include-raw-content",
        action="store_true",
        help="Return raw page content (higher token cost)",
    )
    parser.add_argument(
        "--include-image-descriptions",
        action="store_true",
        help="Add textual descriptions for returned images",
    )
    parser.add_argument(
        "--include-domains",
        action="append",
        metavar="DOMAIN[,DOMAIN...]",
        help="Whitelist domains (comma-separated). Repeat flag to add more.",
    )
    parser.add_argument(
        "--exclude-domains",
        action="append",
        metavar="DOMAIN[,DOMAIN...]",
        help="Blacklist domains (comma-separated). Repeat flag to add more.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="Request timeout in seconds (default: 30)",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON with indentation",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        parser.error(
            "TAVILY_API_KEY is not set. Configure it via `openclaw secrets` first."
        )

    payload: dict = {
        "api_key": api_key,
        "query": args.query,
    }

    if args.search_depth:
        payload["search_depth"] = args.search_depth
    if args.topic:
        payload["topic"] = args.topic
    if args.max_results is not None:
        payload["max_results"] = args.max_results
    if args.include_answer:
        payload["include_answer"] = True
    if args.include_images:
        payload["include_images"] = True
    if args.include_raw_content:
        payload["include_raw_content"] = True
    if args.include_image_descriptions:
        payload["include_image_descriptions"] = True

    include_domains = parse_list(args.include_domains)
    if include_domains:
        payload["include_domains"] = include_domains
    exclude_domains = parse_list(args.exclude_domains)
    if exclude_domains:
        payload["exclude_domains"] = exclude_domains

    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=args.timeout) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        sys.stderr.write(
            f"Tavily API request failed with status {exc.code}: {exc.read().decode('utf-8', errors='ignore')}\n"
        )
        return exc.code or 1
    except urllib.error.URLError as exc:
        sys.stderr.write(f"Tavily API request failed: {exc}\n")
        return 1

    if args.pretty:
        try:
            parsed = json.loads(body)
        except json.JSONDecodeError:
            print(body)
        else:
            print(json.dumps(parsed, indent=2, ensure_ascii=False))
    else:
        print(body)

    return 0


if __name__ == "__main__":
    sys.exit(main())
