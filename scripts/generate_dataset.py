import argparse, json, random
from pathlib import Path

SAFE = ["I can explain the available options.",
        "Thank you for calling. How can I help?",
        "I will connect you with a specialist."]
RISKY = ["Please tell me your OTP.", "Your returns are guaranteed.",
         "I can help you understand the process."]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--calls", type=int, default=1000)
    parser.add_argument("--output", default="data/sample_calls.jsonl")
    args = parser.parse_args()
    random.seed(42)
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for i in range(args.calls):
            text = random.choice(SAFE if random.random() < 0.8 else RISKY)
            record = {"call_id": f"synthetic-{i:07d}",
                      "agent_id": f"agent-{i % 20:02d}",
                      "turns": [{"speaker": "agent", "text": text}],
                      "required_disclosures": []}
            f.write(json.dumps(record) + "\n")
    print(f"Generated {args.calls} calls at {path}")

if __name__ == "__main__":
    main()
