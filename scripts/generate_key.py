#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.core.encryption import TokenEncryption

def generate_new_key():
    key = TokenEncryption.generate_new_key()
    print(f"Key: {key}")
    print(f"\nUsage:\n  export ENCRYPTION_KEY='{key}'")

def show_current_key():
    encryption = TokenEncryption()
    key = encryption.get_key_string()
    
    if os.environ.get('ENCRYPTION_KEY'):
        source = "env"
    elif os.path.exists('.encryption_key'):
        source = "file"
    else:
        source = "generated"
    
    print(f"Key: {key}")
    print(f"Source: {source}")

def main():
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "generate":
            generate_new_key()
        elif cmd == "show":
            show_current_key()
        else:
            print(f"Unknown: {cmd}")
            print("Usage: python scripts/generate_key.py [generate|show]")
    else:
        print("Usage: python scripts/generate_key.py [generate|show]")

if __name__ == "__main__":
    main()

