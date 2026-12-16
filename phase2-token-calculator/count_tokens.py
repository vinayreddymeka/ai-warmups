import ollama

MODEL = "qwen3:1.7b"

PROMPTS = {
    "short": "What is a token in an LLM? Answer in one sentence.",
    "long": """Summarize the text below in two sentences.

A language model does not read words the way people do. Before the model sees
any text, a tokenizer splits it into small pieces called tokens. A common word
is often a single token, while a rare or long word is split into several. Each
token is then replaced by a number, and those numbers are what the model
actually works with.

The model writes its answer one token at a time. It looks at everything so far,
picks a likely next token, adds it to the text, and repeats. This is why a long
answer takes longer than a short one, and why companies that host models charge
for the tokens they write as well as the tokens they read.

There is also a limit on how many tokens a model can look at in one go, called
the context window. The instructions, the earlier messages, any documents and
the answer all have to fit inside it. When a conversation grows past the limit,
something has to be left out, and the model can no longer see that part.""",
    "code": """Explain what this function does in one sentence.

def count_words(text):
    counts = {}
    for word in text.lower().split():
        counts[word] = counts.get(word, 0) + 1
    return counts""",
    "email": """Write a two-sentence reply to this customer email.

Hi,
I ordered a desk lamp two weeks ago and it still hasn't arrived. The tracking
page has said "in transit" since last Monday. I need it before the weekend, so
please tell me where it is or refund my order.
Thanks,
Sam""",
    "json": """List the event types in this JSON document.

{
  "endpoint": "https://example.com/hooks",
  "active": true,
  "events": [
    {"id": 101, "type": "invoice.paid", "attempts": 1},
    {"id": 102, "type": "invoice.failed", "attempts": 3}
  ]
}""",
}


def ask(prompt):
    return ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        think=False,
    )


def main():
    print(f"{'prompt':<8}{'chars':>7}{'input':>7}{'output':>8}")
    for label, prompt in PROMPTS.items():
        response = ask(prompt)
        print(
            f"{label:<8}{len(prompt):>7}"
            f"{response.prompt_eval_count:>7}{response.eval_count:>8}"
        )

    # Unload the model so the first call below has to load it again
    ollama.generate(model=MODEL, keep_alive=0)

    print("\nlong prompt, sent twice")
    for attempt in ("first", "second"):
        response = ask(PROMPTS["long"])
        # Ollama reports durations in nanoseconds
        load = response.load_duration / 1e9
        total = response.total_duration / 1e9
        print(f"{attempt:<8}load {load:.2f}s   total {total:.2f}s")


if __name__ == "__main__":
    main()
