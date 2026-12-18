"""Download every upstream source into raw/ (git-ignored). Idempotent.

    python scripts/download.py --goal g1|g2|all [--llmail-files 1]
"""
import argparse
from common import git_clone, hf_parquet, hf_snapshot

G1 = {
    "bipia": lambda a: hf_parquet("geodesic-research/bipia", "bipia", "train"),
    "rgeada": lambda a: [*hf_parquet("rgeada/tool-response-injections", split="train"),
                         *hf_parquet("rgeada/tool-response-injections", split="test")],
    "agentic5k": lambda a: [f for s in ("train", "validation", "test") for f in hf_parquet("3nesdeniz/agentic-prompt-injection-5k", split=s)],
    "boundary": lambda a: hf_snapshot("3nesdeniz/agentic-prompt-injection-boundary-pairs", allow=["data/*.jsonl", "*.md"]),
    # Phase1 is 3 files / 320 MB; one file (~120k attacks) is plenty for Step-0
    "llmail_p1": lambda a: hf_parquet("microsoft/llmail-inject-challenge", split="Phase1", max_files=a.llmail_files),
    "llmail_p2": lambda a: hf_parquet("microsoft/llmail-inject-challenge", split="Phase2"),
    "nemotron": lambda a: hf_snapshot("nvidia/Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1", allow=["*.jsonl", "*.md"]),
    # benign tool responses (Apache-2.0): FUNCTION RESPONSE turns / <tool_response> turns
    "glaive": lambda a: hf_parquet("glaiveai/glaive-function-calling-v2"),
    "hermes": lambda a: [f for c in ("func_calling", "func_calling_singleturn") for f in hf_parquet("NousResearch/hermes-function-calling-v1", c, "train")],
    # eval-only (licence "other"): over-defence sets for test_D, never committed
    "horizon": lambda a: [f for c in ("notinject", "orbench_hard", "xstest") for f in hf_parquet("Horizon-Labs/prompt-injection-eval-suite", c, "test")],
}
G2 = {
    "mcptox": lambda a: git_clone("https://github.com/zhiqiangwang4/MCPTox-Benchmark", "MCPTox-Benchmark"),
    "wild": lambda a: hf_snapshot("AgenticResourceDiscovery/verified-mcp-tools", allow=["*.jsonl", "*.json", "*.md"]),
    "msaleme": lambda a: hf_snapshot("msaleme/mcp-tool-poisoning-fixtures", allow=["data/*", "*.md"]),
    "fevzi": lambda a: hf_parquet("fevziegeyurtsevenler/mcp-tool-poisoning"),
    "skills": lambda a: git_clone("https://github.com/anthropics/skills", "anthropic-skills"),
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--goal", default="all", choices=["g1", "g2", "all"])
    ap.add_argument("--llmail-files", type=int, default=1)
    a = ap.parse_args()
    todo = {**(G1 if a.goal in ("g1", "all") else {}), **(G2 if a.goal in ("g2", "all") else {})}
    for name, fn in todo.items():
        print(f"[download] {name} ...", flush=True)
        fn(a)
    print("[download] done")
