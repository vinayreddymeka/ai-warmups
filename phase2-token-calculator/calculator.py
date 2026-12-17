import ollama

from count_tokens import PROMPTS

MODELS = ["qwen3:0.6b", "qwen3:1.7b", "qwen3:4b-instruct"]

# US dollars per million tokens, copied on 2026-12-15 from
# https://platform.claude.com/docs/en/about-claude/pricing
# Haiku costs more for prompts over 100,000 tokens; ours are far below that
HOSTED_PRICES = {
    "Claude Opus 5.5": {"input": 4.00, "output": 20.00},
    "Claude Sonnet 5.5": {"input": 2.00, "output": 10.00},
    "Claude Haiku 5.5": {"input": 0.10, "output": 0.50},
}

REQUESTS_PER_DAY = 10_000
DAYS_PER_MONTH = 30


def cost(input_tokens, output_tokens, price):
    total = input_tokens * price["input"] + output_tokens * price["output"]
    return total / 1_000_000


def measure(model, prompt):
    response = ollama.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        think=False,
        options={"num_predict": 300},
    )
    return {
        "input": response.prompt_eval_count,
        "output": response.eval_count,
        # Ollama reports durations in nanoseconds
        "seconds": response.total_duration / 1e9,
        "speed": response.eval_count / (response.eval_duration / 1e9),
    }


def memory_gb(model):
    for running in ollama.ps().models:
        if running.model == model:
            return running.size / 1e9
    return 0


def compare_models():
    print(f"{'model':<19}{'prompt':<8}{'input':>6}{'output':>8}{'seconds':>9}{'tok/s':>7}{'GB':>6}")
    results = {}
    for model in MODELS:
        # Load the model first, so loading isn't counted in the first prompt's time
        ollama.generate(model=model)
        memory = memory_gb(model)
        results[model] = []
        for label, prompt in PROMPTS.items():
            row = measure(model, prompt)
            results[model].append(row)
            print(
                f"{model:<19}{label:<8}{row['input']:>6}{row['output']:>8}"
                f"{row['seconds']:>9.1f}{row['speed']:>7.1f}{memory:>6.1f}"
            )
        # Unload it, so only one model is in memory at a time
        ollama.generate(model=model, keep_alive=0)
    return results


def estimate_hosted_cost(rows):
    input_tokens = sum(row["input"] for row in rows) / len(rows)
    output_tokens = sum(row["output"] for row in rows) / len(rows)

    print(f"\naverage request: {input_tokens:.0f} input, {output_tokens:.0f} output tokens")
    print(f"{'hosted model':<19}{'per request':>12}{'per month':>12}")
    for name, price in HOSTED_PRICES.items():
        per_request = cost(input_tokens, output_tokens, price)
        per_month = per_request * REQUESTS_PER_DAY * DAYS_PER_MONTH
        print(f"{name:<19}{f'${per_request:.6f}':>12}{f'${per_month:,.2f}':>12}")


if __name__ == "__main__":
    results = compare_models()
    # An estimate: each hosted model counts tokens a little differently
    estimate_hosted_cost(results["qwen3:4b-instruct"])
