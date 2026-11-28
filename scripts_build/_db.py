import sqlite3, os, pandas as pd, numpy as np
def carregar(n, datas=()):
    df = pd.read_json(f"dados/{n}.jsonl", lines=True)
    for c in datas: df[c] = pd.to_datetime(df[c])
    return df
def tipo(s):
    if pd.api.types.is_bool_dtype(s): return "INTEGER"
    if pd.api.types.is_integer_dtype(s): return "INTEGER"
    if pd.api.types.is_float_dtype(s): return "REAL"
    return "TEXT"
def cols_ddl(df, drop=(), notnull=()):
    return ",\n  ".join(f"{c} {tipo(df[c])}{' NOT NULL' if c in notnull else ''}" for c in df.columns if c not in drop)
