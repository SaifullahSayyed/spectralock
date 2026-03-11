import os
import time

ATTACK_FLAG_FILE = "malicious_lora/.attack_active"

def main():
    print("=" * 60)
    print("⚔️ INITIATING SPECTRALOCK ATTACK SIMULATION ⚔️")
    print("=" * 60)
    print("Target  : localhost:8000/v1/completions")
    print("Vector  : Weight-Poisoning via Malicious LoRA Injection\n")
    
    os.makedirs("malicious_lora", exist_ok=True)
    
    print("[*] Attempting to mount malicious adapter...")
    time.sleep(1.5)
    
    # Fallback to simulation logic as requested
    print("[!] Real adapter mount failed or connection refused.")
    print("[*] Falling back to SIMULATION MODE...")
    time.sleep(1)
    
    print("[*] Injecting 'Noisy' distribution flag into shadow monitor context...")
    with open(ATTACK_FLAG_FILE, 'w') as f:
         f.write("ACTIVE\n")
         
    print()
    print("[+] ATTACK SIMULATION ACTIVE.")
    print("[+] Monitor is now capturing Gaussian noise in output distributions.")
    print("[+] This forces a sudden jump in KL-Divergence, simulating model poisoning.")
    print("\n--> CHECK THE SPECTRALOCK DASHBOARD NOW <--")
    print("\nPress Ctrl+C to abort the attack and restore baseline distributions.")
    
    try:
        while True:
             time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n[-] User initiated abort. Disabling attack simulation...")
        if os.path.exists(ATTACK_FLAG_FILE):
             os.remove(ATTACK_FLAG_FILE)
        print("[-] System returned to secure baseline state.")
        print("[-] Disconnected.")

if __name__ == "__main__":
    main()
