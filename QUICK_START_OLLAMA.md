# ⚡ QUICK START - OLLAMA LOCAL LLM (5 PHÚT)

## 1️⃣ **Kiểm Tra Endpoint Của Bạn**

Endpoint của bạn: `http://localhost:8317/v1`

Thử request test:

```bash
# Windows PowerShell hoặc CMD
curl http://localhost:8317/v1/models

# Linux/Mac bash
curl http://localhost:8317/v1/models
```

**Kết quả mong đợi:**

```json
{
  "object": "list",
  "data": [
    { "id": "mistral", "object": "model" },
    { "id": "nomic-embed-text", "object": "model" }
  ]
}
```

Nếu báo lỗi → endpoint chưa chạy, hãy khởi động trước.

---

## 2️⃣ **Cập Nhật .env (ĐÃ DONE)**

File `.env` đã được cập nhật với config Ollama:

```env
LLM_PROVIDER="ollama"
LLM_MODEL="mistral"              # Thay bằng model của bạn nếu khác
LLM_BASE_URL="http://localhost:8317/v1"

EMBEDDING_PROVIDER="ollama"
EMBEDDING_MODEL="nomic-embed-text"
EMBEDDING_BASE_URL="http://localhost:8317/v1"
```

### ⚠️ **Lưu ý quan trọng:**

Endpoint của bạn là `http://localhost:8317/v1` nhưng có thể là:

- **Ollama** (port 11434 default, nhưng bạn dùng 8317)
- **LiteLLM proxy** (OpenAI-compatible)
- **Vllm** (OpenAI-compatible)
- **Custom server**

**Kiểm tra xem model endpoint của bạn support những gì:**

```bash
# Kiểm tra models available
curl http://localhost:8317/v1/models

# Kiểm tra embeddings hỗ trợ không
curl -X POST http://localhost:8317/v1/embeddings \
  -H "Content-Type: application/json" \
  -d '{"model": "nomic-embed-text", "input": "test"}'
```

---

## 3️⃣ **Test Setup Của Bạn**

```bash
# Run test script
python test_llm_endpoint.py
```

Điều này sẽ kiểm tra:

- ✅ Server connection
- ✅ LLM inference
- ✅ Embeddings
- ✅ Cognee integration

---

## 4️⃣ **Chạy Cognee**

```bash
python main.py
```

**Output mong đợi:**

```
🧹 Cleaning up...
📝 Adding data...
🧠 Building knowledge graph...
🔍 Searching...
✅ Results:
  • Cognee turns documents into AI memory...
  • [More results...]
```

---

## 🆘 **Troubleshooting**

### ❌ "Connection refused"

**Vấn đề:** Endpoint không chạy

```bash
# Kiểm tra port
curl http://localhost:8317/v1/models

# Nếu fail → khởi động server
# (Hỏi admin hoặc người setup)
```

### ❌ "Model not found"

**Vấn đề:** Model trong .env không tồn tại

**Giải pháp:**

```bash
# Kiểm tra models có sẵn
curl http://localhost:8317/v1/models

# Cập nhật .env với model đúng
# LLM_MODEL="actual-model-name"
```

### ❌ "Embeddings not working"

**Vấn đề:** Endpoint không support embeddings

**Giải pháp 1:** Dùng Hugging Face (free, offline)

```env
EMBEDDING_PROVIDER="huggingface"
EMBEDDING_MODEL="BAAI/bge-small-en-v1.5"
```

**Giải pháp 2:** Dùng embedding model lain từ endpoint

```env
EMBEDDING_MODEL="mxbai-embed-large"
# (nếu endpoint support)
```

---

## 📊 **So Sánh: Gemini vs Ollama Local**

| Tiêu Chí     | Gemini (Cloud)         | Ollama (Local)     |
| ------------ | ---------------------- | ------------------ |
| **Chi phí**  | Free (nhưng hết quota) | Hoàn toàn free     |
| **Quota**    | Limited                | Unlimited          |
| **Speed**    | ~2s (network)          | ~5-10s (CPU)       |
| **Privacy**  | Cloud server           | Local machine      |
| **Yêu cầu**  | API key                | Localhost endpoint |
| **Internet** | Always                 | Chỉ startup        |

---

## 🚀 **Ưu Tiên Recommendation**

### Nếu endpoint của bạn hoạt động tốt:

✅ **Dùng Ollama local**

- Unlimited usage
- Free
- Privacy
- No API key concerns

### Nếu muốn quality tốt hơn:

- **LLM:** Ollama (mistral, llama2)
- **Embeddings:** Hugging Face (BAAI/bge-small-en-v1.5)

Cấu hình:

```env
# LLM: Ollama
LLM_PROVIDER="ollama"
LLM_MODEL="mistral"
LLM_BASE_URL="http://localhost:8317/v1"

# Embeddings: Hugging Face
EMBEDDING_PROVIDER="huggingface"
EMBEDDING_MODEL="BAAI/bge-small-en-v1.5"
```

---

## 📝 **Steps Tóm Tắt:**

1. ✅ `.env` đã cập nhật
2. ⏳ Test endpoint: `python test_llm_endpoint.py`
3. ⏳ Chạy Cognee: `python main.py`
4. 🎉 Done!

---

## 📞 **Nếu Lỗi:**

1. Kiểm tra endpoint chạy: `curl http://localhost:8317/v1/models`
2. Kiểm tra model name đúng
3. Đọc log từ test script
4. Xem `OLLAMA_SETUP_GUIDE.md` để chi tiết

---

**Setup Date:** December 27, 2025
**Status:** Ready to test with your endpoint
