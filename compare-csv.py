import csv
import sys
import pandas as pd

COLS = ["url", "sha256sum", "module_name", "test_name"]

def load(path, skip_header=False):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))

    if skip_header:
        rows = rows[1:]

    # Warn about rows that don't have the same number of fields
    widths = {len(r) for r in rows}
    if len(widths) > 1:
        print(f"{path}: rows have varying field counts: {sorted(widths)}", file=sys.stderr)

    # Keep only the first four columns, padding short rows
    data = [(r + [""] * 4)[:4] for r in rows]
    df = pd.DataFrame(data, columns=COLS, dtype=str)
    return df.apply(lambda s: s.str.strip())

file1, file2 = sys.argv[1], sys.argv[2]
df1 = load(file1)
df2 = load(file2, skip_header=True)

# 1) Rows unique to CSV 1 (all four columns together)
merged = df1.merge(df2.drop_duplicates(), on=COLS, how="left", indicator=True)
unique_rows = merged[merged["_merge"] == "left_only"].drop(columns="_merge")
unique_rows.to_csv("unique_to_first.csv", index=False)
print(f"{len(unique_rows)} rows in {file1} not in {file2}", file=sys.stderr)

# 2) Per-column unique values
for c in COLS:
    only1 = sorted(set(df1[c]) - set(df2[c]))
    print(f"{c}: {len(only1)} values only in {file1}", file=sys.stderr)
    pd.Series(only1, name=c).to_csv(f"unique_{c}.csv", index=False)
