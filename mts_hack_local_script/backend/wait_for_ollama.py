#!/usr/bin/env python3
"""Wait for Ollama to be ready"""
import time
import requests
import sys
import os

ollama_host = os.environ.get("OLLAMA_HOST", "http://ollama:11434")
max_retries = 30
retry_delay = 3

print(f"Waiting for Ollama at {ollama_host}...")

for i in range(max_retries):
    try:
        r = requests.get(f"{ollama_host}/api/tags", timeout=10)
        if r.status_code == 200:
            data = r.json()
            models = data.get("models", [])
            if models:
                print(f"Ollama is ready! Models available: {len(models)}")
                time.sleep(2)
                sys.exit(0)
            else:
                print(f"Ollama is running but no models loaded. Waiting... ({i+1}/{max_retries})")
    except requests.exceptions.ConnectionError as e:
        print(f"Connection failed: {e}")
    except Exception as e:
        print(f"Error: {e}")
    print(f"Retry {i+1}/{max_retries}...")
    time.sleep(retry_delay)

print("Warning: Ollama not responding, proceeding anyway...")
sys.exit(0)