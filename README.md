# Climate Policy Uncertainty and Stock Market Returns
**49 U.S. industries · January 2000 to December 2025 · 15,288 industry-months**

Two industries initially stood out. A one-standard-deviation rise in the monthly log change of the narrow climate policy uncertainty index coincided with lower excess returns for textiles (−0.80 percentage points) and construction materials (−0.43 points). Neither association survived correction for 49 tests at a 5% false discovery rate.

![forest](results/forest.png)

## How robust are the signals?

| Industry | Raw p | Benjamini–Hochberg q |
|---|---:|---:|
| Textiles | 0.0266 | 0.6515 |
| Construction materials | 0.0043 | 0.2102 |

[All estimates](results/estimates.csv) include the broad index, a one-month lag and a sample excluding 2020. For each industry, OLS relates value-weighted monthly returns net of the risk-free rate to the uncertainty change and the Fama–French five factors. Inference uses six-lag Newey–West standard errors and normal reference probabilities. Adjustments apply separately within each specification.

The rolling 60-month windows track industries selected for extreme full-sample coefficients. These exploratory comparisons cannot establish causality or validate a trading rule.

Sources include the Climate Policy Uncertainty series by Gavriilidis, Känzig, Raghavan and Stock and Kenneth R. French’s Data Library.

## Further evidence

![index](results/index.png)

![heat](results/heat.png)

![robustness](results/robustness.png)

![rolling](results/rolling.png)

![wealth](results/wealth.png)

## Reproduce the analysis

Use Python 3.12 from the repository root. The archived inputs allow an offline run after installation.

```bash
python -m pip install -r requirements.txt
python analysis.py
```

[Source URLs and SHA-256 hashes](sources.csv) identify the input versions. Optional `python download.py` restores matching files only. Publishers may update their downloads. See [results](results/) for machine-readable tables and figures. Source data remain subject to their providers' terms.
