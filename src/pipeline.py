from pathlib import Path
import pandas as pd
import numpy as np
BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw" / "automobileEDA_dirty_training.csv"

def load_data(path):
    return pd.read_csv(path)

def inspect_data(df):
    print(df.head())                # 5 baris pertama
    print("Ukuran:", df.shape)      # (baris, kolom)
    df.info()                       # nama kolom dan tipe data
    print(df.isnull().sum())        # data kosong per kolom
    print("Duplikat:", df.duplicated().sum())
    for col in df.select_dtypes(exclude="number"):
        print(col, df[col].unique())  # isi unik kolom teks

def clean_data(df):
    before = df
    df = df.copy()

    # 1. Rapikan teks: hapus spasi, jadikan huruf kecil
    for col in df.select_dtypes(exclude="number"):
        if col not in ["transaction_date", "horsepower-binned"]:
            df[col] = df[col].str.strip().str.lower()
    df["drive-wheels"] = df["drive-wheels"].replace("awd", "4wd")

    # 2. Samakan format tanggal
    dates = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
    for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y", "%d-%b-%Y"]:
        dates = dates.fillna(pd.to_datetime(df["transaction_date"], format=fmt, errors="coerce"))
    df["transaction_date"] = dates

    # 3. Hapus duplikat
    n = len(df)
    df = df.drop_duplicates()
    removed = n - len(df)

    # 4. Tangani data kosong
    df = df.dropna(subset=["price"])
    df["make"] = df["make"].fillna("unknown")
    df["num-of-doors"] = df["num-of-doors"].fillna(df["num-of-doors"].mode()[0])
    for col in ["stroke", "horsepower"]:
        df[col] = df[col].fillna(df[col].median())
    bins = np.linspace(df["horsepower"].min(), df["horsepower"].max(), 4)
    binned = pd.cut(df["horsepower"], bins, labels=["Low", "Medium", "High"], include_lowest=True)
    df["horsepower-binned"] = df["horsepower-binned"].fillna(binned.astype(str))

    print("\n=== HASIL CLEANING ===")
    print("Jumlah baris:", len(before), "->", len(df))
    print("Data kosong:", before.isnull().sum().sum(), "->", df.isnull().sum().sum())
    print("Duplikat dihapus:", removed)
    old = before.loc[df.index]
    print("Kolom berubah:", [c for c in df if not old[c].astype(str).equals(df[c].astype(str))])
    return df

def transform_data(df):
    df = df.copy()

    # Min-Max Scaling: ubah angka ke rentang 0 sampai 1
    for col in ["horsepower", "curb-weight"]:
        df[col + "_scaled"] = (df[col] - df[col].min()) / (df[col].max() - df[col].min())

    # One-hot encoding: ubah kategori jadi angka 0/1
    dummies = pd.get_dummies(df["drive-wheels"], prefix="drive", dtype=int)
    df = pd.concat([df, dummies], axis=1)

    print("\n=== HASIL TRANSFORMASI ===")
    print(df[["horsepower", "horsepower_scaled", "curb-weight", "curb-weight_scaled"]].head())
    print(df[["drive-wheels"] + list(dummies.columns)].head())
    return df

def save_data(df):
    output = BASE / "data" / "processed" / "automobileEDA_processed.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)
    print("\nTersimpan di:", output)

def run_pipeline():
    df = load_data(RAW)          # Extract
    inspect_data(df)
    df = clean_data(df)          # Transform
    df = transform_data(df)
    save_data(df)                # Load

if __name__ == "__main__":
    run_pipeline()