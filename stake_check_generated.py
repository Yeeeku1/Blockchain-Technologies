import sys  
from collections import Counter  # 
from pathlib import Path  
def audit_artificial(path_artificial):  
    counts_artificial = Counter(Path(path_artificial).read_text(encoding="utf-8-sig").split())  
    stakes_artificial = {"A":50, "B":30, "C":20}  
    total_artificial = sum(counts_artificial.values())  
    if total_artificial < 100 or counts_artificial.keys() - stakes_artificial.keys():  
        raise SystemExit("Need at least 100 entries, using only A, B and C separated by whitespace.")  
    print("Blocks:", total_artificial)  
    print("Validator   Blocks    Stake    Observed    Difference (pp)")  
    for name_artificial, stake_artificial in stakes_artificial.items():  
        n_artificial = counts_artificial[name_artificial]  
        percentage_artificial = 100 * n_artificial / total_artificial  
        print(f"{name_artificial:10} {n_artificial:7} {stake_artificial:7}% {percentage_artificial:10.2f}% {percentage_artificial-stake_artificial:+12.2f}")  # [AI]
if __name__ == "__main__":  
    if len(sys.argv) != 2:  
        raise SystemExit("Usage: python stake_check_generated.py winners.txt")  
    audit_artificial(sys.argv[1])  
