from pathlib import Path
import pandas as pd, numpy as np, os
from scipy import stats
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt

os.chdir(Path(__file__).parent)
P = Path("results")
P.mkdir(exist_ok=True)
N, T, G, R = "#122e47", "#007d79", "#d89a25", "#b34443"
mpl.rcParams.update(
    {
        "axes.spines.top": False,
        "axes.spines.right": False,
        "text.color": N,
        "axes.labelcolor": N,
        "axes.edgecolor": "#adbbc5",
        "font.size": 11,
        "axes.prop_cycle": mpl.cycler(color=[T, G, N, R]),
    }
)


def save(data, name):
    data.to_csv(P / (name + ".csv"), index=False)


def plot(title, note, h=5.4):
    f, ax = plt.subplots(figsize=(10, h))
    f.subplots_adjust(left=0.14, right=0.95, top=1 - 0.99 / h, bottom=0.78 / h)
    f.text(0.055, 1 - 0.37 / h, title, fontsize=17, weight="bold")
    f.text(0.055, 1 - 0.68 / h, note, fontsize=10, color="#476071")
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=0.22)
    return ax


def end(name):
    plt.gcf().text(0.055, 0.025, source, fontsize=8, color="#476071")
    plt.savefig(P / (name + ".png"), dpi=150)
    plt.close()


import zipfile, io, re

source = "Sources   /   Climate Policy Uncertainty dataset and Kenneth R. French Data Library     •     2000–2025"


def french(f):
    z = zipfile.ZipFile("raw/" + f + ".zip")
    lines = z.read(z.namelist()[0]).decode("latin1").splitlines()
    j = next(i for i, s in enumerate(lines) if re.match(r"^\d{6},", s))
    k = j
    while re.match(r"^\d{6},", lines[k]):
        k += 1
    x = pd.read_csv(io.StringIO("\n".join(lines[j - 1 : k])), index_col=0)
    x.columns = x.columns.str.strip()
    return x.replace([-99.99, -999], np.nan)


ind = french("ind")
ff = french("ff")
c = pd.read_excel("raw/cpu.xlsx", sheet_name="data")
c.index = c.date.str.replace("M", "").astype(int)
d = ind.join(ff).join(c[["cpu_index_narrow", "cpu_index_broad"]])
for key in ["narrow", "broad"]:
    d[key] = np.log(d["cpu_index_" + key]).diff()
d = d.loc[200001:202512].copy()
assert d.shape[0] == 312 and not d.isna().any().any()
save(d.rename_axis("month").reset_index(), "monthly")


def fit(x, y, l=6):
    X = np.column_stack([np.ones(len(x)), x])
    B = np.linalg.pinv(X)
    b = B @ y
    u = B * (y - X @ b)
    V = u @ u.T
    for k in range(1, l + 1):
        a = u[:, k:] @ u[:, :-k].T
        V += (a + a.T) * (1 - k / (l + 1))
    se = np.sqrt(V[-1, -1])
    return b[-1], se, 2 * stats.norm.sf(abs(b[-1] / se))


F = d[ff.columns[:-1]]
Y = ind.loc[d.index].sub(d.RF, axis=0)
Z = (d.narrow - d.narrow.mean()) / d.narrow.std()
rows = []
for label, v in [
    ("main", Z),
    ("broad", d.broad / d.broad.std()),
    ("lag", Z.shift()),
    ("exclude2020", Z.where(d.index // 100 != 2020)),
]:
    X = F.assign(cpu=v).dropna()
    for col in Y:
        rows.append([label, col, len(X), *fit(X, Y.loc[X.index, col].values)])
a = pd.DataFrame(rows, columns=["spec", "industry", "n", "beta", "se", "p"])
a["q"] = a.groupby("spec").p.transform(lambda x: stats.false_discovery_control(x))
save(a, "estimates")
m = a.query("spec=='main'").sort_values("beta")
print(m.iloc[[0, -1]], (m.q < 0.05).sum(), (m.p < 0.05).sum())
date = pd.to_datetime(d.index.astype(str), format="%Y%m")
ax = plot(
    "Climate policy uncertainty in the United States",
    "Monthly narrow index   /   12-month trailing mean in gold",
)
ax.plot(date, d.cpu_index_narrow, lw=1)
ax.plot(date, d.cpu_index_narrow.rolling(12).mean(), lw=2)
end("index")
ax = plot(
    "Industry returns and policy uncertainty",
    "Excess return in percentage points per SD of monthly log change   /   95% pointwise HAC intervals",
    12,
)
ax.errorbar(m.beta, m.industry, xerr=1.96 * m.se, fmt="o", ms=4, ecolor="#90bfbd")
ax.axvline(0, c=N)
end("forest")
ax = plot(
    "Do estimates change with the specification?",
    "Each dot is an industry   /   percentage points per standard deviation",
)
wide = a.pivot(index="industry", columns="spec", values="beta")
ax.scatter(wide.main, wide.broad)
ax.axline((0, 0), slope=1, c=G)
ax.set(xlabel="Narrow index", ylabel="Broad index")
end("robustness")
ax = plot(
    "Monthly changes in uncertainty",
    "Standard deviations of log changes   /   teal indicates a decline, red an increase",
    7,
)
im = ax.imshow(Z.values.reshape(-1, 12), cmap="BrBG_r", vmin=-3, vmax=3, aspect="auto")
ax.set(
    xticks=range(12),
    xticklabels="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(),
    yticks=range(0, 26, 2),
    yticklabels=range(2000, 2026, 2),
)
ax.grid(False)
plt.colorbar(im)
end("heat")
cols = m.industry.iloc[[0, -1]]
roll = pd.DataFrame(
    [
        [
            date[k - 1],
            *[
                fit(F.assign(cpu=Z).iloc[k - 60 : k], Y[col].iloc[k - 60 : k].values)[0]
                for col in cols
            ],
        ]
        for k in range(60, len(d) + 1)
    ],
    columns=["date", *cols],
)
save(roll, "rolling")
ax = plot(
    "How stable are the two extreme estimates?",
    "Trailing 60-month coefficients   /   industries selected by full-period estimates",
)
for col in cols:
    ax.plot(roll.date, roll[col], label=col)
ax.legend()
ax.axhline(0, color=N, lw=0.8)
end("rolling")
ax = plot(
    "Unadjusted returns in the two selected industries",
    "Growth of $1 including distributions   /   descriptive comparison, log scale",
)
for col in cols:
    ax.plot(date, (1 + d[col] / 100).cumprod(), label=col)
ax.set_yscale("log")
ax.legend()
end("wealth")
