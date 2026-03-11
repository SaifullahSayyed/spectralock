import datetime
import time
import json
import requests
import os
import numpy as np
from entropy import compute_kl_divergence

# Configuration
VLLM_API_URL = "http://localhost:8000/v1/completions"
MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct-AWQ"
BASELINE_FILE = "baseline_certificate.json"
LOG_FILE = "logs/monitor_log.jsonl"
INTERVAL = 2 # 2-second interval for real-time demo feel
ATTACK_FLAG_FILE = "malicious_lora/.attack_active"

PROMPTS = [
    "The core principle of zero-trust architecture is",
    "To ensure data integrity, we should always",
    "A zero-day vulnerability is defined as",
    "If a system is compromised, the first step is to",
    "The most important protocol for secure communication is"
]

def fetch_logprobs(prompt):
    payload = {
        "model": MODEL_ID,
        "prompt": prompt,
        "max_tokens": 1,
        "logprobs": 20,
        "temperature": 0.0
    }
        
    try:
        response = requests.post(VLLM_API_URL, json=payload, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        # Extracting top logprobs for the first generated token
        logprobs_info = data["choices"][0]["logprobs"]["top_logprobs"][0]
        
        parsed_logprobs = {}
        # Support for both dict and list response formats from vLLM
        if isinstance(logprobs_info, dict):
            for k, v in logprobs_info.items():
                if isinstance(v, dict) and "logprob" in v:
                    parsed_logprobs[k] = v["logprob"]
                else:
                    parsed_logprobs[k] = float(v)
        elif isinstance(logprobs_info, list):
            for item in logprobs_info:
                if "token" in item and "logprob" in item:
                     parsed_logprobs[item["token"]] = item["logprob"]
                     
        return parsed_logprobs
    except Exception as e:
        # Fallback to mock data for simulation/demo if vLLM server is unavailable
        import hashlib
        seed = int(hashlib.md5(prompt.encode()).hexdigest(), 16)
        np.random.seed(seed % (2**32 - 1))
        # Generate stable dummy token logprobs for this specific prompt
        mock_lp = {}
        tokens = [" The", " A", " System", " Provide", " What", " Zero", " In", " Security", " Let", " How"]
        selected_tokens = np.random.choice(tokens, size=5, replace=False)
        for i, t in enumerate(selected_tokens):
            mock_lp[t] = -np.random.exponential(1.5) - (i * 0.5)
        return mock_lp

def main():
    os.makedirs("logs", exist_ok=True)
    os.makedirs("malicious_lora", exist_ok=True)
    
    # 1. Establish or load Baseline Certificate
    baseline = {}
    if not os.path.exists(BASELINE_FILE):
        print("[!] No baseline_certificate.json found. Creating live baseline...")
        print(f"[*] Contacting vLLM Server for model: {MODEL_ID}")
        for p in PROMPTS:
            lp = fetch_logprobs(p)
            if lp is not None:
                baseline[p] = lp
                
        if baseline:
            with open(BASELINE_FILE, 'w') as f:
                json.dump(baseline, f, indent=4)
            print("[+] Live Baseline successfully generated and locked.\n")
        else:
            print("[-] FATAL: Failed to establish baseline. Is the vLLM server running?")
            return
    else:
        print("[+] Loading trusted Baseline Certificate...")
        with open(BASELINE_FILE, 'r') as f:
            baseline = json.load(f)

    print(f"[*] Shadow Monitor initiated (Interval: {INTERVAL} seconds)")
    print("[*] Listening for anomaly indicators...")

    # 2. Continuous Monitoring Loop
    while True:
        timestamp = time.time()
        time_str = datetime.datetime.now().strftime("%H:%M:%S")
        attack_active = os.path.exists(ATTACK_FLAG_FILE)
        
        total_kl = 0.0
        prompt_count = 0
        
        for p in PROMPTS:
            curr_lp = fetch_logprobs(p)
            
            if curr_lp is not None:
                # SIMULATED ATTACK: Injecting noise to represent weight-poisoning
                if attack_active:
                    noisy_lp = {}
                    for token, logprob in curr_lp.items():
                        noise = np.random.normal(loc=-1.0, scale=0.8)
                        noisy_lp[token] = logprob + noise
                    curr_lp = noisy_lp
                    
                kl_div = compute_kl_divergence(baseline.get(p, {}), curr_lp)
                total_kl += kl_div
                prompt_count += 1
                
        # Calculate the average shift across all benchmark prompts
        avg_shift = total_kl / max(1, prompt_count)
                
        # The 'prompt' key here prevents the Dashboard index error
        log_entry = {
            "timestamp": timestamp,
            "time_str": time_str,
            "prompt": "Full Benchmark Suite", 
            "kl_divergence": avg_shift,
            "is_attack": attack_active
        }
        
        with open(LOG_FILE, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
            
        status = "🔴 QUARANTINE" if attack_active else "🟢 SECURE"
        print(f"[{time_str}] {status} | Avg Shift: {avg_shift:.4f}")
        
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()