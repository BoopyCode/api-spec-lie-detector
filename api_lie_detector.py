#!/usr/bin/env python3
"""API Lie Detector - Because docs are fiction, endpoints are reality."""

import sys
import json
import argparse
from typing import Dict, Any
from urllib.request import Request, urlopen
from urllib.error import HTTPError


def detect_lies(endpoint: str, method: str = "GET", expected_fields: list = None) -> Dict[str, Any]:
    """
    Compare API promises (docs) with cold, hard reality.
    Returns a report card for your lying API.
    """
    
    # The moment of truth - actually call the endpoint
    req = Request(endpoint, method=method)
    
    try:
        with urlopen(req) as response:
            actual_status = response.status
            body = response.read().decode('utf-8')
            
            # Try to parse JSON, because APIs love JSON (or claim to)
            try:
                actual_data = json.loads(body)
                data_keys = list(actual_data.keys()) if isinstance(actual_data, dict) else []
            except json.JSONDecodeError:
                actual_data = body
                data_keys = []
                
    except HTTPError as e:
        actual_status = e.code
        actual_data = e.read().decode('utf-8')
        data_keys = []
    except Exception as e:
        return {
            "verdict": "API is playing hide and seek",
            "error": str(e),
            "lies": ["The API exists (it doesn't)"]
        }
    
    # Start collecting the lies
    lies = []
    
    # Check if promised fields exist in reality
    if expected_fields:
        for field in expected_fields:
            if field not in data_keys:
                lies.append(f"Promised '{field}' but it's on vacation")
    
    # Generate verdict based on lies found
    if lies:
        verdict = "API is a dirty liar"
    elif actual_status >= 400:
        verdict = "API is having a bad day (but at least it's honest)"
    else:
        verdict = "API might be telling the truth (shocking!)"
    
    return {
        "verdict": verdict,
        "status": actual_status,
        "data_keys": data_keys,
        "lies": lies,
        "reality_check": "Docs are suggestions, not promises"
    }


def main():
    """Main function - because every script needs one."""
    parser = argparse.ArgumentParser(description="Catch your API in a lie")
    parser.add_argument("endpoint", help="URL to test (the alleged truth)")
    parser.add_argument("--method", default="GET", help="HTTP method to use")
    parser.add_argument("--fields", nargs="+", help="Fields that should exist (according to docs)")
    
    args = parser.parse_args()
    
    print(f"\n🔍 Investigating: {args.endpoint}")
    print("Comparing docs (fiction) vs reality (often disappointing)...\n")
    
    result = detect_lies(args.endpoint, args.method, args.fields)
    
    print(f"Verdict: {result['verdict']}")
    print(f"Status: {result['status']}")
    print(f"Actual fields: {result['data_keys']}")
    
    if result['lies']:
        print("\n📝 Lies detected:")
        for lie in result['lies']:
            print(f"  • {lie}")
    
    print(f"\n💡 {result['reality_check']}")
    
    return 0 if not result['lies'] else 1


if __name__ == "__main__":
    sys.exit(main())