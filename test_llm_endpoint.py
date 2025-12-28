#!/usr/bin/env python3
"""
Test script to verify Ollama/Local LLM endpoint setup
Checks: Server connection, LLM inference, Embeddings
"""

import requests
import json
import sys
from dotenv import load_dotenv
import os
import time

load_dotenv()

# Colors for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_success(msg):
    print(f"{GREEN}✅ {msg}{RESET}")

def print_error(msg):
    print(f"{RED}❌ {msg}{RESET}")

def print_warning(msg):
    print(f"{YELLOW}⚠️  {msg}{RESET}")

def print_info(msg):
    print(f"{BLUE}ℹ️  {msg}{RESET}")

def test_server_connection():
    """Test if Ollama server is running"""
    print("\n" + "="*60)
    print("TEST 1: Server Connection")
    print("="*60)
    
    base_url = os.getenv("LLM_BASE_URL", "http://localhost:8317/v1")
    print_info(f"Testing connection to: {base_url}")
    
    try:
        response = requests.get(f"{base_url}/models", timeout=5)
        if response.status_code == 200:
            models = response.json()
            print_success(f"Server is running!")
            
            if 'data' in models:
                print_info(f"Available models:")
                for model in models['data']:
                    print(f"  • {model.get('id', 'unknown')}")
            
            return True
        else:
            print_error(f"Server returned status {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_error(f"Cannot connect to {base_url}")
        print_warning("Make sure Ollama is running: ollama serve")
        return False
    except Exception as e:
        print_error(f"Connection test failed: {e}")
        return False

def test_llm_inference():
    """Test if LLM inference works"""
    print("\n" + "="*60)
    print("TEST 2: LLM Inference")
    print("="*60)
    
    base_url = os.getenv("LLM_BASE_URL", "http://localhost:8317/v1")
    model = os.getenv("LLM_MODEL", "mistral")
    
    print_info(f"Testing LLM model: {model}")
    
    try:
        payload = {
            "model": model,
            "messages": [
                {"role": "user", "content": "Say 'Hello! I am ready to process with Cognee.' in one sentence."}
            ],
            "stream": False,
            "temperature": 0.7
        }
        
        print_info("Sending inference request...")
        response = requests.post(
            f"{base_url}/chat/completions",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            
            if 'choices' in result and len(result['choices']) > 0:
                message = result['choices'][0]['message']['content']
                print_success("LLM inference works!")
                print_info(f"Response: {message}")
                
                # Show usage stats if available
                if 'usage' in result:
                    usage = result['usage']
                    print_info(f"Tokens used - Input: {usage.get('prompt_tokens', 'N/A')}, "
                             f"Output: {usage.get('completion_tokens', 'N/A')}")
                
                return True
            else:
                print_error("Response missing choices")
                return False
        else:
            print_error(f"LLM returned status {response.status_code}")
            print_info(f"Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print_error("Request timed out - LLM might be slow or not running")
        return False
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to LLM endpoint")
        return False
    except Exception as e:
        print_error(f"LLM test failed: {e}")
        return False

def test_embeddings():
    """Test if embeddings work"""
    print("\n" + "="*60)
    print("TEST 3: Embeddings")
    print("="*60)
    
    base_url = os.getenv("LLM_BASE_URL", "http://localhost:8317/v1")
    embedding_model = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
    
    print_info(f"Testing embedding model: {embedding_model}")
    
    try:
        payload = {
            "model": embedding_model,
            "input": "This is a test sentence for embeddings"
        }
        
        print_info("Sending embedding request...")
        response = requests.post(
            f"{base_url}/embeddings",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            
            if 'data' in result and len(result['data']) > 0:
                embedding = result['data'][0]['embedding']
                print_success("Embeddings work!")
                print_info(f"Embedding vector dimension: {len(embedding)}")
                print_info(f"Sample values: {embedding[:5]}")
                return True
            else:
                print_error("Response missing embedding data")
                return False
        else:
            print_error(f"Embedding returned status {response.status_code}")
            print_info(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_warning("Embeddings endpoint not available")
        print_info("Alternative: Use Hugging Face embeddings")
        print_info("Set: EMBEDDING_PROVIDER=huggingface")
        return None  # Not a failure, just alternative
    except Exception as e:
        print_warning(f"Embeddings test inconclusive: {e}")
        return None

def test_cognee_integration():
    """Test Cognee integration"""
    print("\n" + "="*60)
    print("TEST 4: Cognee Integration")
    print("="*60)
    
    try:
        import cognee
        print_success("Cognee is installed!")
        
        # Check if we can access the main functions
        print_info("Checking available functions...")
        functions = [
            'add', 'cognify', 'search', 'prune', 'delete', 
            'update', 'datasets', 'visualize_graph', 'SearchType'
        ]
        
        for func in functions:
            if hasattr(cognee, func):
                print_info(f"  ✓ cognee.{func}")
            else:
                print_warning(f"  ✗ cognee.{func} (might be OK)")
        
        return True
        
    except ImportError:
        print_error("Cognee is not installed!")
        print_info("Install with: pip install cognee")
        return False
    except Exception as e:
        print_error(f"Cognee check failed: {e}")
        return False

def test_env_config():
    """Verify .env configuration"""
    print("\n" + "="*60)
    print("TEST 5: Environment Configuration")
    print("="*60)
    
    required = {
        'LLM_PROVIDER': 'Provider for LLM (ollama, openai, etc)',
        'LLM_MODEL': 'Model name',
        'LLM_BASE_URL': 'Base URL for LLM endpoint',
        'EMBEDDING_PROVIDER': 'Provider for embeddings',
        'EMBEDDING_MODEL': 'Embedding model name',
    }
    
    all_set = True
    
    for key, description in required.items():
        value = os.getenv(key)
        if value:
            print_success(f"{key}: {value}")
        else:
            print_warning(f"{key}: NOT SET ({description})")
            all_set = False
    
    return all_set

def main():
    """Run all tests"""
    print(f"\n{BLUE}" + "="*60)
    print("OLLAMA/LOCAL LLM ENDPOINT TEST")
    print("="*60 + f"{RESET}")
    
    results = {}
    
    # Test configuration
    results['config'] = test_env_config()
    
    # Test server
    results['server'] = test_server_connection()
    if not results['server']:
        print_error("\nServer not running! Please start Ollama:")
        print("  Windows: ollama serve")
        print("  Linux/Mac: ollama serve")
        print("  Docker: docker run -p 8317:8317 ollama/ollama")
        sys.exit(1)
    
    # Test LLM
    results['llm'] = test_llm_inference()
    
    # Test embeddings
    results['embeddings'] = test_embeddings()
    
    # Test Cognee
    results['cognee'] = test_cognee_integration()
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    status_map = {True: '✅ PASS', False: '❌ FAIL', None: '⚠️  OPTIONAL'}
    
    for test_name, result in results.items():
        status = status_map.get(result, 'UNKNOWN')
        print(f"{test_name.upper():.<20} {status}")
    
    # Final verdict
    print("\n" + "="*60)
    
    if all(v is not False for v in results.values()):
        print_success("All tests passed! Ready to use Cognee with local LLM")
        print_info("Run: python main.py")
        return 0
    else:
        print_error("Some tests failed. Check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
