#!/usr/bin/env python3
"""
Test script to get emitent info from MOEX ISS API
"""
import requests
import json

EMITTER_ID = "12606"  # From previous test

print(f"Testing MOEX ISS API for emitter: {EMITTER_ID}")
print("=" * 60)

with requests.Session() as session:
    # Try different endpoints for emitent info
    
    # 1. Direct emitent endpoint
    print("\n1. Emitent endpoint:")
    try:
        url = f'https://iss.moex.com/iss/securities/RU000A105DL4/issuer.json'
        response = session.get(url)
        data = response.json()
        print(json.dumps(data, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Error: {e}")
    
    # 2. Try aggregates endpoint
    print("\n\n2. Aggregates endpoint:")
    try:
        url = f'https://iss.moex.com/iss/securities/RU000A105DL4/aggregates.json'
        response = session.get(url)
        data = response.json()
        print(json.dumps(data, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Error: {e}")
    
    # 3. Try indices endpoint
    print("\n\n3. Indices endpoint:")
    try:
        url = f'https://iss.moex.com/iss/securities/RU000A105DL4/indices.json'
        response = session.get(url)
        data = response.json()
        print(json.dumps(data, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Error: {e}")

print("\n" + "=" * 60)


