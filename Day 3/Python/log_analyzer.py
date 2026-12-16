# --- DAY 3 PROJECT: LOG ANALYZER ---
# Parses a log file, counts total entries, and flags specific security terms.

log_path = "sample_auth.log"
target_keyword = "Failed"

print(f"=== ANALYZING LOG FILE: {log_path} ===")

try:
    total_lines = 0
    matched_events = 0

    with open(log_path, "r") as f:
        for line in f:
            total_lines += 1
            if target_keyword in line:
                matched_events += 1
                print(f"[!] Flagged Event (Line {total_lines}): {line.strip()}")

    print(f"\nScan Complete. Total lines: {total_lines} | Flagged '{target_keyword}' events: {matched_events}")

except FileNotFoundError:
    simulated_lines = [
        "Dec 15 06:10:01 host sshd[101]: Failed password for admin from 192.0.2.10 port 51222 ssh2",
        "Dec 15 06:10:04 host sshd[102]: Accepted password for deploy from 192.0.2.20 port 51225 ssh2",
        "Dec 15 06:10:09 host sshd[103]: Failed password for root from 192.0.2.10 port 51230 ssh2",
    ]
    sim_matches = sum(1 for line in simulated_lines if target_keyword in line)
    print(f"[-] Note: '{log_path}' not found in current directory. Running simulated demo sample.")
    print(f"[SIMULATED DEMO] Sample lines: {len(simulated_lines)} | Matching '{target_keyword}': {sim_matches}")
