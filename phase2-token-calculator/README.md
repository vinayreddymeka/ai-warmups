# token-calculator

Small scripts that measure what a language model costs to run, and how well embeddings find similar text. Everything runs locally and free with [Ollama](https://ollama.com).

## Three models, five prompts

Averages over a short question, a long text, some code, a customer email and a JSON document. Answers were capped at 300 tokens. Measured on an Intel Mac, on the CPU, on 16 December 2026.

| Model | Input tokens | Output tokens | Seconds per answer | Output tokens per second | Memory |
|---|---|---|---|---|---|
| `qwen3:0.6b` | 102 | 39 | 1.0 | 55 | 1.0 GB |
| `qwen3:1.7b` | 102 | 46 | 3.0 | 21 | 1.9 GB |
| `qwen3:4b-instruct` | 94 | 45 | 6.0 | 10 | 3.2 GB |

**Conclusion:** the 4B model writes about five times slower than the 0.6B one and needs three times the memory, so use the smallest model that still answers well enough.

This compares speed and size only. It doesn't score how good the answers are.

### What it would cost on a hosted API

For the same average request (94 input and 45 output tokens), at 10,000 requests a day for 30 days. Prices were copied on 15 December 2026 from [Claude's pricing page](https://platform.claude.com/docs/en/about-claude/pricing). It's an estimate, because each model counts tokens a little differently.

| Model | Per request | Per month |
|---|---|---|
| Claude Opus 5.5 | $0.001267 | $380.16 |
| Claude Sonnet 5.5 | $0.000634 | $190.08 |
| Claude Haiku 5.5 | $0.000032 | $9.50 |

## Similar is not the same as agreeing

`embed.py` turns 10 sentences about failing systems into vectors with `nomic-embed-text`, then compares every pair with cosine similarity.

| Score | Pair |
|---|---|
| **0.917** | "payments is not responding" and "payments is responding normally" |
| 0.773 | "payments is not responding" and "requests to the payments service time out" |
| 0.641 | "connection pool timed out" and "no free database connections left" |

The highest score goes to two sentences that mean the **opposite**. The embedding mostly picks up what a sentence is about, so a search built on it can return the wrong answer with a high score.

## Run it

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and Ollama.

```bash
git clone https://github.com/vinayreddymeka/ai-warmups.git
cd ai-warmups/phase2-token-calculator

ollama pull qwen3:0.6b
ollama pull qwen3:1.7b
ollama pull qwen3:4b-instruct
ollama pull nomic-embed-text

uv run calculator.py
uv run embed.py
uv run pytest
```

| File | What it does |
|---|---|
| `count_tokens.py` | Counts input and output tokens for five prompts |
| `calculator.py` | Compares the three models and estimates the hosted cost |
| `temperature_test.py` | Runs one prompt three times at temperature 0 and at 1 |
| `similarity.py` | Cosine similarity, written with NumPy |
| `embed.py` | Embeds 10 sentences and ranks every pair |
| `test_similarity.py` | Tests for `similarity.py` |
