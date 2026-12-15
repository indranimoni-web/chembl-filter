# Data guide

[Return to setup](README.md)

## Input checklist

Use a UTF-8 text export with a header row. The script detects common delimiters including semicolons, commas and tabs. Export Excel workbooks as CSV first.

| Export header | API field | Selection rule |
| --- | --- | --- |
| Molecule ChEMBL ID | molecule_chembl_id | Required and nonblank |
| Smiles | canonical_smiles | Required and nonblank |
| Target ChEMBL ID | target_chembl_id | Required and nonblank |
| Assay ChEMBL ID | assay_chembl_id | Required and nonblank |
| Standard Type | standard_type | Exact endpoint, default IC50 |
| Standard Units | standard_units | nM only |
| Standard Relation | standard_relation | Exact equality, including single-quoted equals signs |
| Standard Value | standard_value | Positive finite number |
| Data Validity Comment | data_validity_comment | Blank if present. Missing column triggers a warning |

Local files may include multiple targets. All are retained separately. The online target option cannot be combined with a local file. Values in other units are excluded without conversion. Censored measurements such as >10000 are excluded.

## Which file should I open?

- **filtered.csv** contains retained rows with normalized headers and a calculated pActivity column named for the endpoint, such as pKi. Use it to review individual records.
- **summary.csv** groups by molecule ID, exact SMILES, target ID and assay ID. The measurement count includes repeated rows. Check source duplicates before interpreting counts as independent replicates.
- **download.csv** contains the selected API fields before local filtering, only for online runs.
- **descriptors.csv** adds molecular weight, calculated LogP, donor and acceptor counts, and TPSA. Invalid structures stay visible with valid_smiles set to False and missing descriptors.
- **lipinski.csv** contains valid structures meeting MW ≤ 500, LogP ≤ 5, HBD ≤ 5 and HBA ≤ 10. Skip this subset for macrocycles unless those limits suit your analysis.

## Interpret the labels

The illustrative bins use median concentrations in nM. Highly Active is ≤100, Active is >100 through 1000, Moderately Active is >1000 through 10000, and Inactive is >10000. Edit the boundaries in the pd.cut call in filter_chembl.py to change them. The same bins apply to each endpoint.

Before modeling, review assay compatibility, target identity, structure standardization and replicate disagreement. This script does not normalize salts or tautomers, reconcile different SMILES strings, or verify assay quality. Keep related compounds together when splitting training and test data to reduce leakage.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| File not found | Run from the project folder and quote paths containing spaces. |
| Missing columns | Compare the header with examples/demo.csv. Check that you exported activities and selected the required columns. |
| Empty summary | Check endpoint spelling, nM units, equality signs, validity flags and missing IDs. |
| Output folder is not empty | Change the value after --out to a new directory. |
| Module missing | Activate the environment and install requirements-full.txt for optional features. |
| Download fails | Check connectivity and target ID. If the service is unavailable, use a previously exported activity CSV. |
