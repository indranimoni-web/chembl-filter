# ChEMBL bioactivity filter

Turn a ChEMBL activity export into a table of individual measurements and a second table of assay-specific medians. Choose one endpoint per run. Start with the offline demo to check your installation.

## 1. Install

Use Python 3.12. Unzip the project and open a terminal in the folder containing this README. On a Mac, type `cd ` with a trailing space, drag the extracted folder into Terminal, and press Return.

**macOS or Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**Windows Command Prompt**

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

In a new terminal, return to this folder and repeat the activation line. Installation requires internet access. Local filtering works offline after installation.

## 2. Check the demo

```bash
python filter_chembl.py --input examples/demo.csv --out outputs-demo
```

Expect **10 input rows, 4 retained, 3 groups**. Open `outputs-demo/summary.csv` and compare it with [the expected table](examples/expected_summary.csv). All demo measurements and IDs are fictional.

| Molecule | Assay | Input IC50 (nM) | Median (nM) | pIC50 |
| --- | --- | --- | ---: | ---: |
| M1 | A1 | 20, 80 | 50 | 7.301 |
| M1 | A2 | 500 | 500 | 6.301 |
| M2 | A1 | 12000 | 12000 | 4.921 |

M1 appears twice because the two assays may have different experimental conditions. For A1, the program takes the median in nM first, then computes 9 − log10(50).

## 3. Run your data

Create a folder named `data` inside the project. Put your activity export there. Replace the filename below and select IC50, EC50, Ki or Kd with exact capitalization.

```bash
python filter_chembl.py --input "data/my activities.csv" --endpoint EC50 --out outputs-ec50
```

Use a fresh output directory each time. See the [data guide](GUIDE.md) for column names, interpretation and troubleshooting.

## 4. Optional features

Install the additional dependencies once for RDKit or direct downloads.

```bash
python -m pip install -r requirements-full.txt
```

**Calculate descriptors** for the demo. Replace `--rdkit` with `--lipinski` to also save a subset passing all four cutoffs.

```bash
python filter_chembl.py --input examples/demo.csv --rdkit --out outputs-properties
```

**Download from ChEMBL** using a target ID from the [ChEMBL website](https://www.ebi.ac.uk/chembl/). Replace the example ID with your chosen target. This command requires internet access and retrieves all matching records into memory.

```bash
python filter_chembl.py --target CHEMBL203 --endpoint IC50 --out outputs-online
```

## 5. Run tests or use Jupyter

Run `python -m unittest -v` from the project folder. The tests simulate the API response and run offline. Run `python filter_chembl.py --help` for command options.

For an interactive walkthrough, install JupyterLab with `python -m pip install jupyterlab` and run `python -m jupyterlab walkthrough.ipynb`. Select the project environment if prompted, then run the cells in order.

## 6. Publish on GitHub

1. Create an empty repository called `chembl-filter` at [github.com/new](https://github.com/new). Leave the README option unchecked.
2. Choose the link to upload existing files. Drag the **contents** of the extracted folder into the upload area. Include the examples folder and both requirements files. Keep README.md at the top level.
3. Check that `.gitignore` is included. On macOS, press **Command + Shift + .** in Finder to show hidden files. If needed, create that file separately on GitHub using the supplied contents.
4. Exclude your virtual environment, downloaded datasets, personal files and generated outputs. Browser uploads require manual review. Commit the files and confirm the README displays on the repository homepage.

Alternatively, from the extracted folder, replace YOUR-USERNAME and run the following with Git installed and authenticated.

```bash
git init -b main
git add README.md GUIDE.md .gitignore requirements*.txt filter_chembl.py test_filter.py walkthrough.ipynb examples
git status
git commit -m "Add ChEMBL activity filtering workflow and demo"
git remote add origin https://github.com/YOUR-USERNAME/chembl-filter.git
git push -u origin main
```

No software license is selected. Choose one before granting public reuse rights. For analyses using real data, record the ChEMBL release, retrieval date, target and assay IDs, and review the source's attribution and redistribution terms.
