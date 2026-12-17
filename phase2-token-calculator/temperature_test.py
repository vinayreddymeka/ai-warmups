import ollama

MODEL = "qwen3:1.7b"
PROMPT = "Write one sentence about a robot who finds a garden."

for temperature in (0, 1):
    print(f"\ntemperature {temperature}")
    for run in range(1, 4):
        response = ollama.chat(
            model=MODEL,
            messages=[{"role": "user", "content": PROMPT}],
            think=False,
            options={"temperature": temperature},
        )
        print(f"{run}. {response.message.content}")
