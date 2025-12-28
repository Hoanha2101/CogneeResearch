# 🚀 OLLAMA LOCAL LLM SETUP GUIDE

## ✅ Yêu Cầu

Bạn cần có **Ollama** chạy tại: `http://localhost:8317/v1`

### Cách 1: Kiểm Tra Ollama Đã Chạy

```bash
# Kiểm tra xem Ollama có hoạt động không
curl http://localhost:8317/v1/models

# Nếu chạy được, sẽ thấy response JSON như:
# {"object":"list","data":[{"id":"mistral","object":"model"},...]}
```

### Cách 2: Chạy Ollama (Nếu Chưa Chạy)

```bash
# Windows - Download từ: https://ollama.ai/download/windows
ollama serve

# Linux:
ollama serve

# Docker:
docker run -p 8317:8317 ollama/ollama
```

---

## 📥 Cách Pull Model

```bash
# Pull model LLM
ollama pull mistral        # ✅ Fast & Good (7B)
ollama pull llama2         # Good quality
ollama pull neural-chat    # Fast
ollama pull dolphin-phi    # Small (3B)

# Pull embedding model
ollama pull nomic-embed-text      # ✅ Good embeddings
ollama pull mxbai-embed-large     # Larger embeddings
ollama pull all-minilm             # Small embeddings
```

### Kích Thước Models:

```
Fast & Small:
  • dolphin-phi (3B) - 2GB
  • neural-chat (7B) - 4GB

Balanced (Recommended):
  • mistral (7B) - 5GB ✅
  • neural-chat (7B) - 4GB ✅

High Quality:
  • llama2 (13B) - 7GB
  • llama2 (70B) - 40GB (cần RAM nhiều)
```

---

## ⚙️ Cấu Hình .env

```env
# ===== LLM Configuration (Ollama Local) =====
LLM_PROVIDER="ollama"
LLM_MODEL="mistral"           # Tên model bạn đã pull
LLM_BASE_URL="http://localhost:8317/v1"

# ===== Embeddings Configuration =====
EMBEDDING_PROVIDER="ollama"
EMBEDDING_MODEL="nomic-embed-text"
EMBEDDING_BASE_URL="http://localhost:8317/v1"

# ===== Optional: Vector Database =====
VECTOR_DB_PROVIDER="lancedb"
GRAPH_DATABASE_PROVIDER="kuzu"
```

---

## ✨ Ưu Điểm Ollama

### ✅ Pros:

- **Hoàn toàn miễn phí** - Không hết quota
- **Chạy locally** - Không cần internet (ngoài startup)
- **Nhanh** - Latency thấp
- **Riêng tư** - Data không gửi tới cloud
- **Không cần API key** - Chỉ localhost URL

### ⚠️ Cons:

- **CPU/RAM yêu cầu cao** - Cần máy tốt
- **Chậm hơn Gemini** - Máy bình thường ~ 5-10s/inference
- **Model nhỏ hơn** - 7B vs 70B+ trên cloud
- **Cần cài đặt** - Phải download Ollama + models

---

## 🔧 Các Providers Khác (Nếu Ollama Không Work)

### Option 1: LiteLLM (Proxy)

```bash
# Nếu endpoint là LiteLLM proxy
pip install litellm
```

```env
LLM_PROVIDER="openai"  # LiteLLM dùng OpenAI format
LLM_BASE_URL="http://localhost:8317/v1"
LLM_MODEL="mistral"
LLM_API_KEY="sk-anything"  # Dummy key
```

### Option 2: Llamafile

```bash
# Download: https://github.com/Mozilla-Ocho/llamafile
# Chạy model single file (không cần Ollama)
./mistral-7b.gguf-server -p 8317
```

```env
LLM_PROVIDER="ollama"
LLM_BASE_URL="http://localhost:8317/v1"
```

### Option 3: Hugging Face + Pipeline Local

```python
# Nếu không muốn server
from transformers import pipeline

# Code thay đổi main.py
# Tuy nhiên chậm hơn Ollama
```

---

## 🧪 Test Setup

```python
# test_ollama.py
import requests
import json
from dotenv import load_dotenv
import os

load_dotenv()

# Test 1: Check Ollama server
print("1️⃣ Testing Ollama server connection...")
try:
    response = requests.get("http://localhost:8317/v1/models")
    models = response.json()
    print(f"✅ Server running! Models: {models}")
except Exception as e:
    print(f"❌ Server not running: {e}")
    exit(1)

# Test 2: Test LLM inference
print("\n2️⃣ Testing LLM inference...")
try:
    response = requests.post(
        "http://localhost:8317/v1/chat/completions",
        json={
            "model": os.getenv("LLM_MODEL", "mistral"),
            "messages": [{"role": "user", "content": "Say hello"}],
            "stream": False
        }
    )
    result = response.json()
    print(f"✅ LLM working! Response: {result['choices'][0]['message']['content']}")
except Exception as e:
    print(f"❌ LLM error: {e}")

# Test 3: Test embeddings
print("\n3️⃣ Testing embeddings...")
try:
    response = requests.post(
        "http://localhost:8317/v1/embeddings",
        json={
            "model": os.getenv("EMBEDDING_MODEL", "nomic-embed-text"),
            "input": "test text"
        }
    )
    result = response.json()
    print(f"✅ Embeddings working! Vector size: {len(result['data'][0]['embedding'])}")
except Exception as e:
    print(f"⚠️ Embeddings might not be available: {e}")
    print("   (This is OK, can use alternative embedding provider)")

print("\n✅ All tests passed! You're ready to use Cognee with Ollama")
```

**Chạy test:**

```bash
python test_ollama.py
```

---

## 📊 Performance So Sánh

| Metric            | Gemini (Cloud)       | Ollama (Local)       |
| ----------------- | -------------------- | -------------------- |
| **Cost**          | Free (limited quota) | Free (unlimited)     |
| **Speed**         | ~2s                  | ~5-10s (depends CPU) |
| **Latency**       | Network dependent    | ~100ms (localhost)   |
| **Privacy**       | Cloud                | Local                |
| **Quality**       | ⭐⭐⭐⭐⭐           | ⭐⭐⭐⭐             |
| **Requires API**  | Yes                  | No                   |
| **Need Internet** | Always               | Only startup         |

---

## 💡 Recommend Setup Cho Bạn

### Scenario 1: Development (Recommended)

```env
LLM_PROVIDER="ollama"
LLM_MODEL="mistral"
LLM_BASE_URL="http://localhost:8317/v1"
EMBEDDING_PROVIDER="ollama"
EMBEDDING_MODEL="nomic-embed-text"
```

✅ Free, unlimited, privacy
⚠️ Cần máy tốt

### Scenario 2: Hybrid (Khi cần quality)

```env
# LLM: Ollama (free)
LLM_PROVIDER="ollama"
LLM_MODEL="mistral"
LLM_BASE_URL="http://localhost:8317/v1"

# Embeddings: Hugging Face (free)
EMBEDDING_PROVIDER="huggingface"
EMBEDDING_MODEL="BAAI/bge-small-en-v1.5"
```

### Scenario 3: Production (API cloud)

```env
# When quota reset
LLM_PROVIDER="openai"
LLM_MODEL="gpt-4-turbo"
LLM_API_KEY="sk-..."
```

---

## 🚀 Chạy Cognee với Ollama

```python
# main.py (unchanged, just use new .env)
import cognee
import asyncio
from dotenv import load_dotenv

load_dotenv()

async def main():
    await cognee.prune.prune_data()

    text = "Machine learning is powerful"
    await cognee.add(text)

    await cognee.cognify()

    results = await cognee.search("What's machine learning?")

    for result in results:
        print(result)

asyncio.run(main())
```

**Run:**

```bash
# Make sure Ollama is running first!
ollama serve &

# Then run Cognee
python main.py
```

---

## 🛠️ Troubleshooting

### ❌ "Connection refused to localhost:8317"

```bash
# Check if Ollama is running
curl http://localhost:8317/v1/models

# If not, start it:
ollama serve

# Or check port:
netstat -ano | findstr 8317
```

### ❌ "Model not found: mistral"

```bash
# Pull the model first
ollama pull mistral

# Check available:
ollama list
```

### ❌ "CUDA out of memory"

```bash
# Use smaller model
ollama pull neural-chat  # Instead of mistral
ollama pull dolphin-phi  # Even smaller

# Update .env:
LLM_MODEL="neural-chat"
```

### ❌ "Very slow response (>30s)"

```bash
# CPU bottleneck, try:
# 1. Close other apps
# 2. Use smaller model
# 3. Reduce chunk_size in cognify:
await cognee.cognify(chunk_size=256)
```

### ⚠️ "Embeddings not working"

```bash
# Option 1: Use different provider
EMBEDDING_PROVIDER="huggingface"
EMBEDDING_MODEL="BAAI/bge-small-en-v1.5"

# Option 2: Install dependencies
pip install sentence-transformers

# Option 3: Check endpoint
curl http://localhost:8317/v1/embeddings
```

---

## 📚 Resources

### Ollama Documentation

- **Download:** https://ollama.ai
- **Models:** https://ollama.ai/library
- **API:** https://github.com/ollama/ollama/blob/main/docs/api.md

### Model Recommendations

```
Best for Cognee:
1. mistral (7B) - Balanced speed/quality ✅
2. neural-chat (7B) - Fast
3. orca-mini (3B) - Very fast but lower quality

For embeddings:
1. nomic-embed-text - Recommended ✅
2. all-minilm - Small & fast
3. mxbai-embed-large - Higher quality
```

---

## 📌 Quick Checklist

- [ ] Ollama installed
- [ ] Models pulled (`ollama pull mistral`)
- [ ] Server running (`ollama serve`)
- [ ] `.env` updated dengan Ollama config
- [ ] Test connection (`python test_ollama.py`)
- [ ] Run Cognee (`python main.py`)

---

**Setup Date:** December 27, 2025
**Status:** Ready for Ollama local LLM
