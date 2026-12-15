"""Curate a local ChEMBL export or retrieve activities for one target."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

KEY = ["molecule_chembl_id", "canonical_smiles", "target_chembl_id", "assay_chembl_id"]
FIELDS = KEY + ["standard_type", "standard_units", "standard_relation", "standard_value"]
FLAG = "data_validity_comment"


def download(target, endpoint):
    from chembl_webresource_client.new_client import new_client
    query = new_client.activity.filter(
        target_chembl_id=target, standard_type=endpoint, standard_units="nM"
    ).only(FIELDS + [FLAG])
    return pd.DataFrame(list(query), columns=FIELDS + [FLAG])


def curate(frame, endpoint="IC50"):
    df = frame.copy()
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    df.rename(columns={"smiles": "canonical_smiles"}, inplace=True)
    if not df.columns.is_unique:
        raise ValueError("Duplicate headers after normalization. Keep one SMILES field.")
    missing = set(FIELDS) - set(df)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    for col in FIELDS:
        df[col] = df[col].astype("string").str.strip()
    value = pd.to_numeric(df.standard_value, errors="coerce").astype(float)
    keep = (df.standard_type.eq(endpoint) & df.standard_units.eq("nM")
            & df.standard_relation.str.strip("' ").eq("=")
            & np.isfinite(value) & value.gt(0)
            & df[KEY].fillna("").ne("").all(axis=1))
    if FLAG in df:
        keep &= df[FLAG].fillna("").astype(str).str.strip().eq("")
    else:
        print("Warning: no data_validity_comment column. Validity flags unchecked.")
    df["standard_value"] = value
    clean = df.loc[keep].copy()
    p = "p" + endpoint
    clean[p] = 9 - np.log10(clean.standard_value)
    summary = clean.groupby(KEY, as_index=False).agg(
        median_nM=("standard_value", "median"), measurements=("standard_value", "size"))
    summary["standard_type"] = endpoint
    summary[p] = 9 - np.log10(summary.median_nM)
    summary["activity_class"] = pd.cut(
        summary.median_nM, [0, 100, 1000, 10000, np.inf],
        labels=["Highly Active", "Active", "Moderately Active", "Inactive"])
    return clean, summary


def describe(summary):
    from rdkit import Chem
    from rdkit.Chem import Descriptors as D, Lipinski as L
    result = summary.copy()
    mol = result.canonical_smiles.map(Chem.MolFromSmiles)
    result["valid_smiles"] = mol.notna()
    for name, func in dict(MW=D.MolWt, LogP=D.MolLogP, HBD=L.NumHDonors,
                           HBA=L.NumHAcceptors, TPSA=D.TPSA).items():
        result[name] = [func(m) if m is not None else np.nan for m in mol]
    result["passes_cutoffs"] = ((result.MW <= 500) & (result.LogP <= 5)
                                & (result.HBD <= 5) & (result.HBA <= 10))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="CSV or TSV export")
    source.add_argument("--target", help="ChEMBL target ID for online retrieval")
    parser.add_argument("--endpoint", choices=["IC50", "EC50", "Ki", "Kd"], default="IC50")
    parser.add_argument("--out", type=Path, default=Path("outputs"))
    parser.add_argument("--rdkit", action="store_true", help="Calculate descriptors")
    parser.add_argument("--lipinski", action="store_true", help="Also save strict subset")
    args = parser.parse_args()
    if args.out.exists() and any(args.out.iterdir()):
        parser.error("Output folder is not empty. Choose a fresh folder with --out.")
    if args.input:
        raw = pd.read_csv(args.input, sep=None, engine="python", dtype=str,
                          encoding="utf-8-sig", keep_default_na=False)
    else:
        raw = download(args.target.upper(), args.endpoint)
    clean, summary = curate(raw, args.endpoint)
    files = {"filtered": clean, "summary": summary}
    if args.target:
        files["download"] = raw
    if args.rdkit or args.lipinski:
        desc = describe(summary)
        files["descriptors"] = desc
        if args.lipinski:
            files["lipinski"] = desc.loc[desc.passes_cutoffs]
    args.out.mkdir(parents=True, exist_ok=True)
    for name, table in files.items():
        table.to_csv(args.out / (name + ".csv"), index=False)
    print(f"{len(raw)} input rows, {len(clean)} retained, {len(summary)} groups in {args.out}")


if __name__ == "__main__":
    main()
