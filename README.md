# 🛡️ SPECTRALOCK

**Real-Time Distributional Shift Detection System for LLM Security**

SPECTRALOCK is an enterprise-grade observability and zero-trust security system designed to protect live Large Language Model (LLM) inference pipelines (like vLLM) against sophisticated supply-chain attacks, such as weight-poisoning or malicious LoRA adapters.

---

## 🛑 The Problem: Silent LLM Compromise

As LLMs are integrated into critical infrastructure, they become prime targets for attackers. Traditional cyber security tools monitor networks and endpoints, but they cannot see *inside* a neural network. 

If an attacker stealthily injects a malicious adapter (LoRA) or subtly poisons the model weights during an update, the LLM might still function normally for 99% of queries. However, it might be secretly conditioned to output malicious code, leak PII, or generate biased responses when triggered. These "silent" compromises are incredibly difficult to detect because the model doesn't crash; its fundamental behavior just quietly drifts.

## 💡 The Solution: Mathematical Zero-Trust

**SPECTRALOCK** operates as a lightweight "shadow monitor" that sits alongside a deployed inference server. Instead of just looking at the final text output, SPECTRALOCK continuously analyzes the mathematical "fingerprint" of the model—its output probability distributions (logprobs).

1. **Baseline Certification:** When a known-good, secure model is deployed, SPECTRALOCK runs a suite of benchmark prompts and records the exact multidimensional probability distribution across the vocabulary. This becomes the "Baseline Certificate."
2. **Continuous Shadow Monitoring:** During live operation, SPECTRALOCK continuously polls the local inference server with those same benchmark prompts in the background.
3. **KL-Divergence Calculation:** It calculates the **Kullback-Leibler (KL) Divergence**—a statistical measure of how one probability distribution differs from a second, reference probability distribution. 
4. **Automated Quarantine:** If a malicious LoRA is injected or weights are tampered with, the model's underlying probabilities fundamentally shift to accommodate the new malicious latent space. SPECTRALOCK mathematically detects this spectral shift. If the KL-Divergence spikes above a strict safety threshold (e.g., `0.15`), the dashboard instantly triggers a **QUARANTINE** alert.

## 🛠️ Technologies Used

- **Python:** Core backend monitoring logic and mathematical calculations.
- **NumPy & Pandas:** High-performance arrays and dataframes used to calculate KL-Divergence across massive token matrices and aggregate historical data.
- **FastAPI / vLLM (Target):** The system is designed to securely monitor OpenAI-compatible inference endpoints (specifically optimized for `vLLM`'s logprob outputs).
- **Streamlit:** Powers the dynamic, Python-native backend visualizer (`dashboard.py`), charting real-time KL-divergence streams using explicit Altair chronological axes.
- **HTML/JS & Tailwind CSS:** Provides the stunning, animated, "Command Center" frontend (`frontend/index.html`) that fetches the live JSONL streams and renders holographic security alerts.

## 🏗️ Architecture & Core Components

- **`shadow_monitor.py`:** The heart of the system. A daemon process that continuously queries the LLM API, compares incoming `logprobs` to the known-good baseline, calculates the KL shift, and appends the results to a time-series log. It includes a fallback data generator to simulate traffic if the live API is unavailable.
- **`entropy.py`:** The mathematical engine containing the optimized `compute_kl_divergence` logic to precisely measure the distance between the baseline and live model distributions.
- **`lora_attack_sim.py`:** A dedicated red-team simulation script. When run, it triggers a mock "malicious adapter injection," forcing the `shadow_monitor` to capture Gaussian noise simulating a poisoned model state.
- **`dashboard.py`:** The real-time Streamlit analytics portal. It ingests the JSONL logs, processes the time-series data via Pandas, and renders an unrestrained, anti-clipping Altair chart to visualize the spectral shift timeline.
- **`frontend/` (Command Center):** The primary UI for security administrators. A fully responsive, dark-mode, glassmorphic dashboard built with Tailwind that visualizes the system state, showing either a calming green "SYSTEM SECURE" or a flashing red "QUARANTINE TRIGGERED" state based on the live KL-Divergence stream.

## 🚀 How to Run the Demonstration

1. **Start the Shadow Monitor:**
   This will generate the secure `baseline_certificate.json` and begin logging live scans to `logs/monitor_log.jsonl`.
   ```bash
   python3 shadow_monitor.py
   ```

2. **Launch the Analytics Dashboard:**
   In a separate terminal, start the Streamlit watcher:
   ```bash
   python3 -m streamlit run dashboard.py
   ```
   *Note: Open `http://localhost:8501` to view.*

3. **Simulate a Supply-Chain Attack:**
   In a third terminal, run the red-team script to inject theoretical "poisoned" weights. Watch the dashboard instantly detect the shift and trigger the quarantine state.
   ```bash
   python3 lora_attack_sim.py
   ```
   *(Press Ctrl+C to abort the attack and watch the system stabilize back to 0.0 KL-Divergence).*
