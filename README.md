# Has the euro-area core/periphery map survived?

Camille Valat · DSBA · Advanced Machine Learning · December 2026

[Five-page report](report/AML_Camille_Valat.pdf) · [Analysis notebook](euro_area_core_periphery.ipynb) · [LaTeX source](report/AML_Camille_Valat.tex)

France's ten-year spread over Germany was 154 basis points in November 2011
and 152 in November 2026. Six countries had wider spreads in the first
month. None did in the second. Did France start moving with the countries
once labelled peripheral?

The clearest change was with Austria. Its correlation with France fell
from 0.86 to 0.40, while Italy's moved from 0.67 to 0.63. France's earlier
tilt towards the core weakened. The latest five years still leave considerable
uncertainty about which group it resembles more closely.

## Reading the results

The five figures in the paper use the same colours as the notebook.
The notebook includes five additional diagnostic plots.

| Question | Notebook | Key output |
| --- | --- | --- |
| Which countries move together? | 1–2. Spreads and clustering | [Two partitions](results/02_clusters.csv) |
| What changed for France? | 3. Correlations and rolling PCA | [Differences and intervals](results/03_comparison.csv) |
| Do the intervals depend on block length? | 3. Sensitivity checks | [Circular blocks](results/03_circular_blocks.csv) |
| Was October 2026 unusual across countries? | 4. Gaussian mixture and t-SNE | [Monthly probabilities](results/04_regimes.csv) |
| Can a model fitted before 2024 recover France from the other nine spreads? | 5. NMF | [Masked reconstruction](results/05_holdout.csv) |
| How much does October influence the slope? | 6. Huber and least squares | [French observations and fits](results/06_france.csv) |

The two comparison windows cover January 2010 to December 2014 and
December 2021 to November 2026. In the rolling tables, `end` is the last
month of the window and `gap` is France's mean correlation with the periphery
minus its mean correlation with the core. The bootstrap bands are pointwise.
In section 6 the slope is in basis points per unit of the average of the
other available standardised changes.

## Reproducing the analysis

The notebook is saved with its outputs. To recompute everything from the
repository root, use Python 3.12 and the package versions in
[requirements.txt](requirements.txt).

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
python report/figures.py
```

On Windows use `.venv\Scripts\activate` for the activation step.
The first script runs the notebook in order, refreshes the tables and PNGs,
and saves the new outputs to the notebook. The block resampling and mixture
fits take several minutes. Alternatively, open the notebook with the same
Python environment in Jupyter and run all cells. The second script creates
the five vector plots in `report/plots/`.

To rebuild only the paper, the vector plots are already included. Run
these commands with a standard TeX Live installation or open the TeX file
in Overleaf with its `plots/` directory.

```bash
cd report
pdflatex -halt-on-error AML_Camille_Valat.tex
pdflatex -halt-on-error AML_Camille_Valat.tex
```

## Data and scope

The local [ECB extract](data/irs_10y_mensuel_brut.csv) contains monthly yields
for eleven countries, January 2000 to November 2026. The [ECB Data Portal](https://data.ecb.europa.eu/)
series key is `IRS.M.<country>.L.L40.CI.0000.EUR.N.Z`. The notebook uses the
archived data offline. If the file is absent, it requests a fresh extract,
which may reflect revisions.

The raw extract is unchanged. The Greek yield is missing in July 2015.
The main change series also omits Greece's March 2012 change. Section 2
checks how restoring it affects the first tree. Section 5 uses complete spread
levels from 2008 and estimates the separate masked reconstruction with
training means and weights fixed through December 2023.

The project studies co-movement. It cannot identify the cause of the French
spread increase. The AI-use declaration is at the top of the report.
