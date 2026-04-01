#!/usr/bin/env python3
"""
Test script to check what ratings Tinkoff API actually provides
"""
import os
import sys
from dotenv import load_dotenv
from tinkoff.invest import Client

load_dotenv()

token = os.getenv('TINKOFF_TEST_TOKEN')
if not token:
    print("❌ Set TINKOFF_TEST_TOKEN in .env file for testing")
    sys.exit(1)

# Test bonds that should have ratings
TEST_BONDS = [
    "RU000A105DL4",  # From your logs
    "RU000A0ZYUL3",  # Sberbank bond (should have good rating)
    "RU000A0JXN21",  # Another from logs
]

print("Testing Tinkoff API ratings:")
print("=" * 80)

with Client(token) as client:
    for secid in TEST_BONDS:
        print(f"\n🔍 Bond: {secid}")
        try:
            bonds = client.instruments.bonds(instrument_status=1)
            bond = next((b for b in bonds.instruments if b.ticker == secid), None)
            
            if not bond:
                print(f"   ❌ Not found")
                continue
            
            print(f"   Name: {bond.name}")
            print(f"   FIGI: {bond.figi}")
            
            # Get detailed info
            bond_info = client.instruments.bond_by(id_type=1, id=bond.figi)
            
            print(f"\n   📊 Ratings:")
            
            # Moody's
            if hasattr(bond_info.instrument, 'rating_moody'):
                rating = bond_info.instrument.rating_moody
                print(f"      Moody's: {rating if rating else '❌ None'}")
            
            # S&P
            if hasattr(bond_info.instrument, 'rating_sp'):
                rating = bond_info.instrument.rating_sp
                print(f"      S&P:     {rating if rating else '❌ None'}")
            
            # Fitch
            if hasattr(bond_info.instrument, 'rating_fitch'):
                rating = bond_info.instrument.rating_fitch
                print(f"      Fitch:   {rating if rating else '❌ None'}")
            
            # Risk level (fallback)
            if hasattr(bond_info.instrument, 'risk_level'):
                risk = bond_info.instrument.risk_level
                print(f"      Risk Level: {risk}")
            
            print("-" * 80)
            
        except Exception as e:
            print(f"   ❌ Error: {e}")

print("\n" + "=" * 80)
print("Done! Check if you see real ratings like 'AA+', 'Baa1', 'BBB-' etc.")


