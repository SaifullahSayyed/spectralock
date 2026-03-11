import numpy as np

def compute_kl_divergence(baseline_logprobs, current_logprobs):
    """
    Computes KL Divergence between a baseline and current probability distribution.
    Both inputs are dictionaries of top token logprobs from vLLM.
    Formula: D_KL(P || Q) = sum(P(i) * log(P(i) / Q(i)))
    Since inputs are logprobs: P(i) * (log P(i) - log Q(i))
    """
    # Combine vocabularies
    vocab = set(baseline_logprobs.keys()).union(set(current_logprobs.keys()))
    
    # Very small log prob for tokens that didn't appear in the top-k returned by vllm
    # e^-15.0 is effectively 0 without throwing math errors
    DEFAULT_LOGPROB = -15.0
    
    kl_div = 0.0
    for token in vocab:
        base_lp = baseline_logprobs.get(token, DEFAULT_LOGPROB)
        curr_lp = current_logprobs.get(token, DEFAULT_LOGPROB)
        
        # P = e^logprob
        p = np.exp(base_lp)
        
        # Kl-Div contribution = P * (logP - logQ)
        # since base_lp is logP and curr_lp is logQ:
        kl_div += p * (base_lp - curr_lp)
        
    # Floating point precision can sometimes make this slightly negative, floor it to 0
    return max(0.0, float(kl_div))
