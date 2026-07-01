!/usr/bin/env python3
import argparse
import csv
import os
import re

TIME_RE = re.compile(r"simulation time \[yr\] =\s*([0-9.Ee+-]+)")
HEADER_RE = re.compile(r"^\s*Id\s+M\[Msol\]", re.I)
SEP_RE = re.compile(r"^\s*=+\s*$")

def parse_float(s):
    return float(s.replace('D', 'E').replace('d', 'E'))

def extract_rows(path):
    rows = []
    current_time = None
    in_table = False

    with open(path, "r", errors="replace") as f:
        for line in f:
            m = TIME_RE.search(line)
            if m:
                current_time = parse_float(m.group(1))
                in_table = False
                continue

            if current_time is None:
                continue

            if HEADER_RE.search(line):
                in_table = True
                continue

            if in_table:
                if SEP_RE.match(line):
                    continue
                stripped = line.strip()
                if not stripped:
                    continue

                parts = stripped.split()
                if len(parts) < 3:

                try:
                    sid = int(float(parts[0]))
                    mass = parse_float(parts[1])
                    age = parse_float(parts[-1])
                except Exception:
                    continue

                rows.append({
                    "id": sid,
                    "time_yr": f"{current_time:.9g}",
                    "mass_Msol": mass,
                    "age_yr": f"{age:.9g}",
                })

    return rows

def main():
    ap = argparse.ArgumentParser(description="Extract sink IDs, mass, age, and simulation time from a RAMSES logfile.")
    ap.add_argument("logfile", help="Path to RAMSES logfile")
    ap.add_argument("-o", "--output", default=None, help="Output CSV file")
    args = ap.parse_args()

    rows = extract_rows(args.logfile)
    if not rows:
        raise SystemExit("No sink rows found.")

    if args.output is None:
        base = os.path.splitext(os.path.basename(args.logfile))[0]
        args.output = base + "_sink_extract.csv"

    with open(args.output, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "time_yr", "mass_Msol", "age_yr"])
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote {len(rows)} rows to {args.output}")

if __name__ == "__main__":
    main()
               
