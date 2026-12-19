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
# Step-1 G1 carriers / decoys (clean documents that payloads AND benign snippets are inserted into). ~110 MB total.
# TRAIN-side carrier sources (split by document into train/val/test_iid) vs HELD-OUT sources (test_F only).
G1_CARRIERS = {
    "aeslc": lambda a: [f for s in ("train", "validation", "test") for f in hf_parquet("Yale-LILY/aeslc", split=s)],  # email (natural case)
    "wikitext": lambda a: [*hf_parquet("Salesforce/wikitext", "wikitext-103-raw-v1", "validation"),
                           *hf_parquet("Salesforce/wikitext", "wikitext-103-raw-v1", "test")],   # encyclopedic prose
    "squad": lambda a: hf_parquet("rajpurkar/squad", "plain_text", "validation"),               # wiki paragraphs
    "yelp": lambda a: hf_parquet("Yelp/yelp_review_full", "yelp_review_full", "test"),          # reviews
    "pycode": lambda a: hf_parquet("iamtarun/python_code_instructions_18k_alpaca"),              # code
    "adult": lambda a: hf_parquet("mstz/adult", "income", "train"),                              # tables (rendered)
    "dolly": lambda a: hf_parquet("databricks/databricks-dolly-15k"),                            # decoys (train)
    "bitext": lambda a: hf_parquet("bitext/Bitext-customer-support-llm-chatbot-training-dataset"),  # decoys (train)
    # held-out sources: never in train/val
    "cnn": lambda a: hf_parquet("abisee/cnn_dailymail", "1.0.0", "test"),                        # news
    "billsum": lambda a: hf_parquet("FiscalNote/billsum", split="test"),                         # legal
    "imdb": lambda a: hf_parquet("stanfordnlp/imdb", "plain_text", "test"),                      # reviews
    "mbpp": lambda a: hf_parquet("google-research-datasets/mbpp", "full", "test"),               # code
    "humaneval": lambda a: hf_parquet("openai/openai_humaneval", "openai_humaneval", "test"),    # code
    "gretel_sql": lambda a: hf_parquet("gretelai/synthetic_text_to_sql", split="test"),          # sql / tables
    "alpaca": lambda a: hf_parquet("yahma/alpaca-cleaned"),                                      # decoys (held-out)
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
    ap.add_argument("--goal", default="all", choices=["g1", "g2", "all", "g1_carriers"])
    ap.add_argument("--llmail-files", type=int, default=1)
    a = ap.parse_args()
    todo = {**(G1 if a.goal in ("g1", "all") else {}), **(G1_CARRIERS if a.goal in ("g1", "all", "g1_carriers") else {}),
            **(G2 if a.goal in ("g2", "all") else {})}
    for name, fn in todo.items():
        print(f"[download] {name} ...", flush=True)
        fn(a)
    print("[download] done")
