"""Profile every data file in data/raw. Read-only: changes nothing in the data."""
from pathlib import Path
import pandas as pd

RAW = Path("data/raw")
OUT = Path("reports/profile.txt")


def read(path):
    """Read everything as text so nothing is silently converted."""
    ext = path.suffix.lower()
    if ext == ".csv":
        return {path.name: pd.read_csv(path, dtype=str)}
    if ext == ".parquet":
        return {path.name: pd.read_parquet(path)}
    if ext in (".xlsx", ".xls"):
        sheets = pd.read_excel(path, sheet_name=None, dtype=str)
        return {f"{path.name}:{name}": df for name, df in sheets.items()}
    return {}


def profile(name, df):
    lines = [f"\n{'=' * 70}\n{name}: {len(df):,} rows x {df.shape[1]} columns"]
    lines.append(f"Fully duplicated rows: {df.duplicated().sum():,}")
    for col in df.columns:
        s = df[col]
        text = s.dropna().astype(str)
        n = text.nunique()
        lines.append(f"\n- {col}: nulls={s.isna().sum():,}, unique={n:,}")
        if col.lower().endswith("id"):
            lines.append(f"  repeated values={text.duplicated().sum():,}")
        if n <= 40:
            lines.append(f"  values: {text.value_counts().to_dict()}")
        else:
            lines.append(f"  sample: {text.sample(min(5, len(text)), random_state=1).tolist()}")
        # Count the different text shapes (digits shown as 9): exposes mixed timestamp formats
        if any(k in col.lower() for k in ("time", "date", "_at", "_ts")):
            shapes = text.str.replace(r"\d", "9", regex=True).value_counts().head(10)
            lines.append(f"  formats: {shapes.to_dict()}")
    return "\n".join(lines)


def main():
    files = sorted(p for p in RAW.rglob("*") if p.is_file())
    if not files:
        raise SystemExit("No files found in data/raw - extract the dataset there first.")
    report = ["FILES:"] + [f"  {p.relative_to(RAW)} ({p.stat().st_size / 1e6:.2f} MB)" for p in files]
    for path in files:
        tables = read(path)
        for name, df in tables.items():
            report.append(profile(name, df))
        if not tables and path.suffix.lower() in (".md", ".txt"):
            report.append(f"\n{'=' * 70}\n{path.name}\n{path.read_text(encoding='utf-8')}")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("\n".join(report), encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
