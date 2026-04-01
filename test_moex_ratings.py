#!/usr/bin/env python3
"""
Test script to explore MOEX ISS API for bond information and ratings
"""
import requests
import apimoex
import json

# Test with a real bond ISIN/SECID
TEST_BOND_SECID = "RU000A105DL4"  # Example bond from your logs

print(f"Testing MOEX ISS API for bond: {TEST_BOND_SECID}")
print("=" * 60)

with requests.Session() as session:
    # 1. Get bond description
    print("\n1. Bond Description:")
    try:
        url = f'https://iss.moex.com/iss/securities/{TEST_BOND_SECID}.json'
        response = session.get(url)
        data = response.json()
        
        # Print all available sections
        print(f"Available sections: {list(data.keys())}")
        
        # Check description section
        if 'description' in data:
            print("\nDescription fields:")
            for item in data['description']['data']:
                name = item[0]
                title = item[1]
                value = item[2]
                if 'rating' in str(name).lower() or 'рейтинг' in str(title).lower():
                    print(f"  {name} ({title}): {value}")
        
        # Print all description data for analysis
        print("\nAll description data:")
        if 'description' in data and 'data' in data['description']:
            for item in data['description']['data']:
                print(f"  {item}")
    except Exception as e:
        print(f"Error: {e}")
    
    # 2. Get board securities info
    print("\n\n2. Board Securities Info:")
    try:
        url = 'https://iss.moex.com/iss/engines/stock/markets/bonds/boards/TQCB/securities.json'
        params = {'securities': TEST_BOND_SECID}
        response = session.get(url, params=params)
        data = response.json()
        
        print(f"Available sections: {list(data.keys())}")
        
        if 'securities' in data:
            columns = data['securities']['columns']
            print(f"\nAvailable columns: {columns}")
            
            # Look for rating-related columns
            rating_columns = [col for col in columns if 'rating' in col.lower() or 'рейтинг' in col.lower()]
            if rating_columns:
                print(f"\nRating-related columns found: {rating_columns}")
    except Exception as e:
        print(f"Error: {e}")
    
    # 3. Try to get issuer info
    print("\n\n3. Trying to get issuer/emitent info:")
    try:
        # First get ISIN from bond description
        url = f'https://iss.moex.com/iss/securities/{TEST_BOND_SECID}.json'
        response = session.get(url)
        data = response.json()
        
        isin = None
        emitent_id = None
        
        if 'description' in data:
            for item in data['description']['data']:
                if item[0] == 'ISIN':
                    isin = item[2]
                elif item[0] == 'EMITENT_ID':
                    emitent_id = item[2]
        
        print(f"ISIN: {isin}")
        print(f"EMITENT_ID: {emitent_id}")
        
        # Try to get emitent info if we have ID
        if emitent_id:
            url = f'https://iss.moex.com/iss/securities/{TEST_BOND_SECID}/issuer.json'
            response = session.get(url)
            issuer_data = response.json()
            print(f"\nIssuer data sections: {list(issuer_data.keys())}")
            print(f"Issuer data: {json.dumps(issuer_data, indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"Error: {e}")

print("\n" + "=" * 60)
print("Done! Analyze the output above to find rating fields.")


