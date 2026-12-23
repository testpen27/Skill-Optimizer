#!/usr/bin/env python3
"""Run a confirmed analysis plan on SPSS (or CSV/Excel/Stata) data.

    python3 analyze.py inspect DATA                 # list variables, labels, missing
    python3 analyze.py screen PLAN.json|DATA        # screening report, changes nothing
    python3 analyze.py run PLAN.json --out results.json

The plan is JSON (see references/plan-format.md). The output is a report
spec: a list of blocks (heading, table, paragraph) that build_report.py turns
into .docx / .xlsx / .md / .html. Every number in a table comes from this
script, formatted to APA 7 conventions (two decimals, no leading zero for
statistics bounded by 1, exact p to three decimals, "< .001" below that).

Italic statistics are marked <i>M</i>; the renderers turn that into real
italics.
"""
import argparse
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

# ----------------------------------------------------------------- formatting


def f(x, d=2):
    """Number with d decimals; em dash for missing."""
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return "—"
    s = f"{x:.{d}f}"
    if float(s) == 0:
        s = s.lstrip("-")
    return s.replace("-", "−")


def nl(x, d=2):
    """No leading zero: for r, p, alpha, beta, R2 and other values bounded by 1."""
    s = f(x, d)
    if s.startswith("0."):
        return s[1:]
    if s.startswith("−0."):
        return "−" + s[2:]
    return s


def pf(p):
    """p value for a table cell."""
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return "—"
    return "< .001" if p < 0.001 else nl(p, 3)


def pt(p):
    """p value for running text."""
    return "<i>p</i> < .001" if p < 0.001 else f"<i>p</i> = {nl(p, 3)}"


def stars(p):
    return "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else ""


STAR_NOTE = "*<i>p</i> < .05. **<i>p</i> < .01. ***<i>p</i> < .001."


def sig(p, alpha=0.05):
    return "statistically significant" if p < alpha else "not statistically significant"


def num(x):
    """JSON-safe float."""
    if x is None:
        return None
    x = float(x)
    return None if math.isnan(x) or math.isinf(x) else x


# ----------------------------------------------------------------- data


class Data:
    def __init__(self, path, plan=None):
        plan = plan or {}
        self.path = str(path)
        self.labels, self.value_labels, self.measure = {}, {}, {}
        ext = Path(path).suffix.lower()
        if ext in (".sav", ".zsav", ".por"):
            try:
                import pyreadstat
            except ImportError:
                sys.exit("pyreadstat is missing. Run: pip install pyreadstat  "
                         "(if that fails, ask the user to save the data as .csv or .xlsx)")
            reader = pyreadstat.read_por if ext == ".por" else pyreadstat.read_sav
            df, meta = reader(path, apply_value_formats=False, user_missing=False)
            self.labels = {k: v for k, v in (meta.column_names_to_labels or {}).items() if v}
            self.value_labels = {k: dict(v) for k, v in (meta.variable_value_labels or {}).items()}
            self.measure = dict(getattr(meta, "variable_measure", {}) or {})
        elif ext == ".csv":
            df = pd.read_csv(path)
        elif ext in (".xlsx", ".xls"):
            df = pd.read_excel(path, sheet_name=plan.get("sheet", 0))
        elif ext == ".dta":
            df = pd.read_stata(path, convert_categoricals=False)
        else:
            sys.exit(f"Unsupported data file: {ext}. Use .sav, .zsav, .por, .csv, .xlsx or .dta")
        self.df = df
        self.labels.update(plan.get("labels", {}))
        for var, mapping in plan.get("value_labels", {}).items():
            self.value_labels.setdefault(var, {}).update(mapping)
        for var, codes in plan.get("missing_values", {}).items():
            self.df[var] = self.df[var].where(~self.df[var].isin(codes))
        self.constructs = {}
        self.score_notes = []
        for name, c in plan.get("constructs", {}).items():
            self.add_construct(name, c)

    def add_construct(self, name, c):
        items = c["items"]
        missing = [i for i in items if i not in self.df.columns]
        if missing:
            sys.exit(f"Construct {name}: variables not in the data: {missing}")
        d = self.df[items].apply(pd.to_numeric, errors="coerce").copy()
        rev = c.get("reverse", [])
        if rev:
            lo, hi = c.get("scale") or [np.nanmin(d.values), np.nanmax(d.values)]
            for i in rev:
                d[i] = lo + hi - d[i]
        self.constructs[name] = {**c, "items": items, "coded": d}
        if c.get("label"):
            self.labels[name] = c["label"]
        k = len(items)
        min_valid = c.get("min_valid", math.ceil(k / 2))
        valid = d.notna().sum(axis=1)
        if c.get("method", "mean") == "sum":
            score = d.sum(axis=1, min_count=k)
            how = "sum of items; cases with any missing item excluded"
        else:
            score = d.mean(axis=1).where(valid >= min_valid)
            how = f"mean of items; at least {min_valid} of {k} items answered"
        self.df[name] = score
        self.score_notes.append(f"{name} = {how}"
                                + (f"; reverse-coded: {', '.join(rev)}" if rev else ""))

    def lab(self, v):
        return self.labels.get(v) or v

    def vlab(self, var, code):
        m = self.value_labels.get(var, {})
        for key in (code, _as_num(code), str(code)):
            if key in m:
                return str(m[key])
        if isinstance(code, float) and code.is_integer():
            return str(int(code))
        return str(code)

    def numeric(self, cols):
        missing = [c for c in cols if c not in self.df.columns]
        if missing:
            sys.exit(f"Variables not in the data: {missing}")
        return self.df[cols].apply(pd.to_numeric, errors="coerce")

    def groups(self, var, keep=None):
        """Sorted group codes for a grouping variable."""
        if var not in self.df.columns:
            sys.exit(f"Variable not in the data: {var}")
        codes = sorted(self.df[var].dropna().unique(), key=lambda x: (str(type(x)), x))
        if keep is not None:
            codes = [c for c in codes if c in keep or _as_num(c) in keep]
        return codes


def _as_num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def table(title, columns, rows, general=None, specific=None, probability=None, spanners=None):
    notes = {}
    if general:
        notes["general"] = general
    if specific:
        notes["specific"] = specific
    if probability:
        notes["probability"] = probability
    t = {"type": "table", "title": title, "columns": columns, "rows": rows, "notes": notes}
    if spanners:
        t["spanners"] = spanners
    return t


def result(a, heading, tables, text, warnings=None, stats_=None):
    blocks = [{"type": "heading", "text": a.get("heading", heading)}]
    for t in tables:
        blocks.append(t)
    blocks.append({"type": "paragraph", "text": text, "draft": True})
    if a.get("title") and tables:
        tables[0]["title"] = a["title"]
    return {"blocks": blocks, "warnings": warnings or [], "stats": stats_ or {},
            "analysis": a.get("type"), "answers": a.get("answers")}


# ----------------------------------------------------------------- statistics


def cronbach(d):
    d = d.dropna()
    k = d.shape[1]
    if k < 2 or len(d) < 2:
        return float("nan")
    tot = d.sum(axis=1).var(ddof=1)
    if tot == 0:
        return float("nan")
    return k / (k - 1) * (1 - d.var(ddof=1).sum() / tot)


def cohen_d(x, y):
    nx, ny = len(x), len(y)
    sp = math.sqrt(((nx - 1) * x.var(ddof=1) + (ny - 1) * y.var(ddof=1)) / (nx + ny - 2))
    return (x.mean() - y.mean()) / sp if sp else float("nan")


def ols(y, X, names):
    """OLS with intercept. X: 2-D array without the constant."""
    n, k = X.shape
    A = np.column_stack([np.ones(n), X])
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ beta
    df_res = n - k - 1
    sse = float(resid @ resid)
    sst = float(((y - y.mean()) ** 2).sum())
    mse = sse / df_res
    cov = mse * np.linalg.inv(A.T @ A)
    se = np.sqrt(np.diag(cov))
    t = beta / se
    p = 2 * stats.t.sf(np.abs(t), df_res)
    crit = stats.t.ppf(0.975, df_res)
    r2 = 1 - sse / sst
    F = ((sst - sse) / k) / mse
    sdx = X.std(axis=0, ddof=1)
    std_beta = np.concatenate([[np.nan], beta[1:] * sdx / y.std(ddof=1)])
    vif = [np.nan]
    for j in range(k):
        if k == 1:
            vif.append(1.0)
            continue
        others = np.column_stack([np.ones(n), np.delete(X, j, axis=1)])
        b, *_ = np.linalg.lstsq(others, X[:, j], rcond=None)
        r = X[:, j] - others @ b
        r2j = 1 - (r @ r) / ((X[:, j] - X[:, j].mean()) ** 2).sum()
        vif.append(1 / (1 - r2j) if r2j < 1 else float("inf"))
    dw = float((np.diff(resid) ** 2).sum() / sse) if sse else float("nan")
    return {"names": ["(Constant)"] + names, "b": beta, "se": se, "t": t, "p": p,
            "lo": beta - crit * se, "hi": beta + crit * se, "beta": std_beta, "vif": vif,
            "r2": r2, "adj_r2": 1 - (1 - r2) * (n - 1) / df_res, "F": F, "df1": k,
            "df2": df_res, "pF": float(stats.f.sf(F, k, df_res)), "n": n, "sse": sse,
            "dw": dw, "resid": resid}


def levels_for(scale):
    lo, hi = scale
    step = (hi - lo) / 3
    return [(lo, lo + step, "Low"), (lo + step, lo + 2 * step, "Moderate"), (lo + 2 * step, hi, "High")]


def level_of(m, scale):
    cuts = levels_for(scale)
    if m <= round(cuts[0][1], 2):
        return "Low"
    if m <= round(cuts[1][1], 2):
        return "Moderate"
    return "High"


# ----------------------------------------------------------------- analyses


def a_frequencies(D, a):
    df = D.df
    N = len(df)
    rows = []
    for v in a["vars"]:
        if v not in df.columns:
            sys.exit(f"Variable not in the data: {v}")
        rows.append({"section": D.lab(v)})
        counts = df[v].value_counts(dropna=True)
        for code in D.groups(v):
            n = int(counts[code])
            rows.append([D.vlab(v, code), str(n), f(100 * n / N, 1)])
        miss = int(df[v].isna().sum())
        if miss:
            rows.append(["Missing", str(miss), f(100 * miss / N, 1)])
    t = table(f"Demographic Profile of the Respondents (<i>N</i> = {N})",
              [{"label": "Characteristic", "align": "left"}, {"label": "<i>n</i>"}, {"label": "%"}],
              rows, general="Percentages are based on the total sample and may not sum to 100 because of rounding.")
    return result(a, "Respondent profile", [t],
                  f"Table {{T1}} presents the profile of the {N} respondents. "
                  "[Describe the largest category of each characteristic with its <i>n</i> and %.]")


def a_descriptives(D, a):
    vars_ = a["vars"]
    d = D.numeric(vars_)
    want_levels = a.get("levels")
    rows, st = [], {}
    for v in vars_:
        x = d[v].dropna()
        row = [D.lab(v), str(len(x)), f(x.mean()), f(x.std(ddof=1)), f(x.min()), f(x.max()),
               f(x.skew()), f(x.kurt())]
        if want_levels:
            scale = (want_levels if isinstance(want_levels, list)
                     else D.constructs.get(v, {}).get("scale"))
            row.append(level_of(round(x.mean(), 2), scale) if scale else "—")
        rows.append(row)
        st[v] = {"n": len(x), "mean": num(x.mean()), "sd": num(x.std(ddof=1)),
                 "skew": num(x.skew()), "kurtosis": num(x.kurt())}
    cols = [{"label": "Variable", "align": "left"}, {"label": "<i>N</i>"}, {"label": "<i>M</i>"},
            {"label": "<i>SD</i>"}, {"label": "Min"}, {"label": "Max"}, {"label": "Skewness"},
            {"label": "Kurtosis"}]
    general = None
    if want_levels:
        cols.append({"label": "Level"})
        scale = want_levels if isinstance(want_levels, list) else next(
            (D.constructs[v]["scale"] for v in vars_ if D.constructs.get(v, {}).get("scale")), None)
        if scale:
            c = levels_for(scale)
            general = ("Mean score interpretation: "
                       f"{f(c[0][0])}–{f(c[0][1])} = low, {f(c[1][0] + .01)}–{f(c[1][1])} = moderate, "
                       f"{f(c[2][0] + .01)}–{f(c[2][1])} = high.")
    if not a.get("shape", True):
        cols = [c for c in cols if c["label"] not in ("Skewness", "Kurtosis")]
        rows = [r[:6] + r[8:] for r in rows]
    t = table("Descriptive Statistics of the Study Variables", cols, rows, general=general)
    top = max(st, key=lambda v: st[v]["mean"])
    low = min(st, key=lambda v: st[v]["mean"])
    text = (f"Table {{T1}} shows the descriptive statistics. {D.lab(top)} recorded the highest mean "
            f"(<i>M</i> = {f(st[top]['mean'])}, <i>SD</i> = {f(st[top]['sd'])})")
    if top != low:
        text += (f", and {D.lab(low)} the lowest (<i>M</i> = {f(st[low]['mean'])}, "
                 f"<i>SD</i> = {f(st[low]['sd'])})")
    return result(a, "Descriptive statistics", [t], text + ".", stats_=st)


def a_reliability(D, a):
    names = a.get("constructs") or list(D.constructs)
    rows, tables, warn, st = [], [], [], {}
    for name in names:
        c = D.constructs[name]
        d = c["coded"].dropna()
        k, n = d.shape[1], len(d)
        al = cronbach(d)
        rows.append([D.lab(name), str(k), str(n), nl(al)])
        st[name] = {"alpha": num(al), "k": k, "n": n, "items": {}}
        if al < .70:
            warn.append(f"{name}: alpha {nl(al)} is below .70 (conventional minimum).")
        if al > .95:
            warn.append(f"{name}: alpha {nl(al)} is above .95; items may be redundant.")
        if n < 30:
            warn.append(f"{name}: n = {n}; alpha is unstable below about 30 cases.")
        if a.get("item_stats", True):
            irows = []
            for i in d.columns:
                rest = d.drop(columns=i)
                r_it = d[i].corr(rest.sum(axis=1))
                aid = cronbach(rest) if k > 2 else float("nan")
                irows.append([D.lab(i) if a.get("item_labels") else i, f(d[i].mean()),
                              f(d[i].std(ddof=1)), nl(r_it), nl(aid)])
                st[name]["items"][i] = {"item_total_r": num(r_it), "alpha_if_deleted": num(aid)}
                if r_it < 0:
                    warn.append(f"{name}/{i}: negative item-total r ({nl(r_it)}); check reverse coding.")
                elif r_it < .30:
                    warn.append(f"{name}/{i}: corrected item-total r {nl(r_it)} is below .30.")
                if k > 2 and aid - al > .02:
                    warn.append(f"{name}/{i}: alpha rises from {nl(al)} to {nl(aid)} if deleted.")
            tables.append(table(
                f"Item-Total Statistics for {D.lab(name)}",
                [{"label": "Item", "align": "left"}, {"label": "<i>M</i>"}, {"label": "<i>SD</i>"},
                 {"label": "Corrected item–total <i>r</i>"}, {"label": "Cronbach's α if item deleted"}],
                irows, general=f"<i>n</i> = {n}. Cronbach's α = {nl(al)}."
                + (" Reverse-coded: " + ", ".join(c.get("reverse", [])) + "." if c.get("reverse") else "")))
    summary = table("Reliability of the Instrument",
                    [{"label": "Construct", "align": "left"}, {"label": "No. of items"},
                     {"label": "<i>n</i>"}, {"label": "Cronbach's α"}], rows)
    alphas = [st[n_]["alpha"] for n_ in names if st[n_]["alpha"] is not None]
    text = (f"Table {{T1}} reports the internal consistency of the {len(names)} construct(s). "
            f"Cronbach's alpha ranged from {nl(min(alphas))} to {nl(max(alphas))}."
            if len(alphas) > 1 else
            f"Table {{T1}} reports the internal consistency. Cronbach's alpha was {nl(alphas[0])}.")
    return result(a, "Reliability analysis", [summary] + tables, text, warn, st)


def a_normality(D, a):
    d = D.numeric(a["vars"])
    rows, warn, st = [], [], {}
    for v in a["vars"]:
        x = d[v].dropna()
        n = len(x)
        W, p = stats.shapiro(x) if 3 <= n <= 5000 else (float("nan"), float("nan"))
        sk, ku = x.skew(), x.kurt()
        rows.append([D.lab(v), str(n), f(sk), f(ku), nl(W, 3), pf(p)])
        st[v] = {"n": n, "skew": num(sk), "kurtosis": num(ku), "W": num(W), "p": num(p)}
        if abs(sk) > 2 or abs(ku) > 7:
            warn.append(f"{v}: skewness {f(sk)} / kurtosis {f(ku)} outside ±2 / ±7; "
                        "consider a non-parametric test.")
    t = table("Tests of Normality",
              [{"label": "Variable", "align": "left"}, {"label": "<i>n</i>"}, {"label": "Skewness"},
               {"label": "Kurtosis"}, {"label": "Shapiro–Wilk <i>W</i>"}, {"label": "<i>p</i>"}], rows,
              general="Skewness and kurtosis within ±2 are commonly taken as acceptable for parametric tests.")
    return result(a, "Normality", [t],
                  "Table {T1} shows the normality checks. [State whether skewness and kurtosis fall "
                  "within the accepted range and what that means for the choice of test.]", warn, st)


def _two_groups(D, a):
    codes = D.groups(a["group"], a.get("groups"))
    if len(codes) != 2:
        sys.exit(f"{a['group']} has {len(codes)} groups {codes}; a two-group test needs exactly 2. "
                 "Pass \"groups\": [a, b] or use anova / kruskal.")
    return codes


def a_ttest_ind(D, a):
    g = a["group"]
    c1, c2 = _two_groups(D, a)
    l1, l2 = D.vlab(g, c1), D.vlab(g, c2)
    d = D.numeric(a["dv"])
    rows, warn, st, sent = [], [], {}, []
    welch_used = []
    n1 = n2 = 0
    for v in a["dv"]:
        x = d[v][D.df[g] == c1].dropna()
        y = d[v][D.df[g] == c2].dropna()
        n1, n2 = len(x), len(y)
        lev_F, lev_p = stats.levene(x, y, center="mean")
        equal = lev_p >= .05
        res = stats.ttest_ind(x, y, equal_var=equal)
        dfree = float(res.df)
        dd = cohen_d(x, y)
        mark = "" if equal else "<sup>a</sup>"
        if not equal:
            welch_used.append(v)
        rows.append([D.lab(v), f(x.mean()), f(x.std(ddof=1)), f(y.mean()), f(y.std(ddof=1)),
                     f(res.statistic) + mark, f(dfree, 0 if equal else 2), pf(res.pvalue), f(dd)])
        st[v] = {"t": num(res.statistic), "df": num(dfree), "p": num(res.pvalue), "d": num(dd),
                 "levene_p": num(lev_p), "equal_variances": bool(equal),
                 "means": {l1: num(x.mean()), l2: num(y.mean())}, "n": {l1: n1, l2: n2}}
        sent.append(f"For {D.lab(v)}, the difference between {l1} (<i>M</i> = {f(x.mean())}, "
                    f"<i>SD</i> = {f(x.std(ddof=1))}) and {l2} (<i>M</i> = {f(y.mean())}, "
                    f"<i>SD</i> = {f(y.std(ddof=1))}) was {sig(res.pvalue)}, "
                    f"<i>t</i>({f(dfree, 0 if equal else 2)}) = {f(res.statistic)}, {pt(res.pvalue)}, "
                    f"<i>d</i> = {f(dd)}.")
        if min(n1, n2) < 15:
            warn.append(f"{v}: smallest group has {min(n1, n2)} cases; consider Mann-Whitney U.")
    cols = [{"label": "Variable", "align": "left"}, {"label": "<i>M</i>"}, {"label": "<i>SD</i>"},
            {"label": "<i>M</i>"}, {"label": "<i>SD</i>"}, {"label": "<i>t</i>"},
            {"label": "<i>df</i>"}, {"label": "<i>p</i>"}, {"label": "Cohen's <i>d</i>"}]
    sp = [{"label": f"{l1} (<i>n</i> = {n1})" if len(a["dv"]) == 1 else l1, "from": 1, "to": 2},
          {"label": f"{l2} (<i>n</i> = {n2})" if len(a["dv"]) == 1 else l2, "from": 3, "to": 4}]
    specific = (["<sup>a</sup> Equal variances not assumed (Levene's test <i>p</i> < .05); "
                 "Welch's <i>t</i> test reported."] if welch_used else None)
    t = table(f"Independent-Samples <i>t</i> Test by {D.lab(g)}", cols, rows, spanners=sp,
              specific=specific)
    return result(a, f"Differences by {D.lab(g)}", [t],
                  "An independent-samples <i>t</i> test was conducted (Table {T1}). " + " ".join(sent),
                  warn, st)


def a_ttest_paired(D, a):
    rows, st, sent = [], {}, []
    for pre, post in a["pairs"]:
        d = D.numeric([pre, post]).dropna()
        x, y = d[pre], d[post]
        res = stats.ttest_rel(x, y)
        diff = x - y
        dz = diff.mean() / diff.std(ddof=1)
        n = len(d)
        rows.append([f"{D.lab(pre)} – {D.lab(post)}", f(x.mean()), f(x.std(ddof=1)), f(y.mean()),
                     f(y.std(ddof=1)), f(res.statistic), str(n - 1), pf(res.pvalue), f(dz)])
        st[f"{pre}|{post}"] = {"t": num(res.statistic), "df": n - 1, "p": num(res.pvalue), "d": num(dz)}
        sent.append(f"The change from {D.lab(pre)} (<i>M</i> = {f(x.mean())}, <i>SD</i> = "
                    f"{f(x.std(ddof=1))}) to {D.lab(post)} (<i>M</i> = {f(y.mean())}, <i>SD</i> = "
                    f"{f(y.std(ddof=1))}) was {sig(res.pvalue)}, <i>t</i>({n - 1}) = "
                    f"{f(res.statistic)}, {pt(res.pvalue)}, <i>d</i> = {f(dz)}.")
    cols = [{"label": "Pair", "align": "left"}, {"label": "<i>M</i>"}, {"label": "<i>SD</i>"},
            {"label": "<i>M</i>"}, {"label": "<i>SD</i>"}, {"label": "<i>t</i>"},
            {"label": "<i>df</i>"}, {"label": "<i>p</i>"}, {"label": "Cohen's <i>d</i>"}]
    t = table("Paired-Samples <i>t</i> Test", cols, rows,
              spanners=[{"label": "First", "from": 1, "to": 2}, {"label": "Second", "from": 3, "to": 4}])
    return result(a, "Paired comparison", [t],
                  "A paired-samples <i>t</i> test was conducted (Table {T1}). " + " ".join(sent), [], st)


def a_ttest_one(D, a):
    mu = a["test_value"]
    d = D.numeric(a["vars"])
    rows, st, sent = [], {}, []
    for v in a["vars"]:
        x = d[v].dropna()
        res = stats.ttest_1samp(x, mu)
        dd = (x.mean() - mu) / x.std(ddof=1)
        rows.append([D.lab(v), str(len(x)), f(x.mean()), f(x.std(ddof=1)), f(res.statistic),
                     str(len(x) - 1), pf(res.pvalue), f(dd)])
        st[v] = {"t": num(res.statistic), "df": len(x) - 1, "p": num(res.pvalue), "d": num(dd)}
        sent.append(f"{D.lab(v)} (<i>M</i> = {f(x.mean())}, <i>SD</i> = {f(x.std(ddof=1))}) was "
                    f"{'significantly different from' if res.pvalue < .05 else 'not significantly different from'} "
                    f"{mu}, <i>t</i>({len(x) - 1}) = {f(res.statistic)}, {pt(res.pvalue)}, <i>d</i> = {f(dd)}.")
    t = table(f"One-Sample <i>t</i> Test (Test Value = {mu})",
              [{"label": "Variable", "align": "left"}, {"label": "<i>n</i>"}, {"label": "<i>M</i>"},
               {"label": "<i>SD</i>"}, {"label": "<i>t</i>"}, {"label": "<i>df</i>"},
               {"label": "<i>p</i>"}, {"label": "Cohen's <i>d</i>"}], rows)
    return result(a, "One-sample test", [t], "Table {T1} shows the one-sample <i>t</i> test. " + " ".join(sent), [], st)


def _welch_anova(groups):
    k = len(groups)
    n = np.array([len(g) for g in groups])
    m = np.array([g.mean() for g in groups])
    v = np.array([g.var(ddof=1) for g in groups])
    w = n / v
    mw = (w * m).sum() / w.sum()
    A = (w * (m - mw) ** 2).sum() / (k - 1)
    lam = (((1 - w / w.sum()) ** 2) / (n - 1)).sum()
    B = 1 + 2 * (k - 2) / (k ** 2 - 1) * lam
    F = A / B
    df2 = (k ** 2 - 1) / (3 * lam)
    return F, k - 1, df2, float(stats.f.sf(F, k - 1, df2))


def _games_howell(x, y, k):
    vx, vy = x.var(ddof=1) / len(x), y.var(ddof=1) / len(y)
    diff, se = x.mean() - y.mean(), math.sqrt(vx + vy)
    df_ = (vx + vy) ** 2 / (vx ** 2 / (len(x) - 1) + vy ** 2 / (len(y) - 1))
    p = float(stats.studentized_range.sf(abs(diff) / se * math.sqrt(2), k, df_))
    half = float(stats.studentized_range.ppf(.95, k, df_)) / math.sqrt(2) * se
    return float(diff), p, float(diff - half), float(diff + half)


def a_anova(D, a):
    g = a["factor"]
    codes = D.groups(g, a.get("groups"))
    if len(codes) < 3:
        sys.exit(f"{g} has {len(codes)} groups; one-way ANOVA is for 3 or more (use ttest_ind for 2).")
    d = D.numeric(a["dv"])
    tables, warn, st, sent = [], [], {}, []
    drows = []
    for v in a["dv"]:
        grp = [d[v][D.df[g] == c].dropna() for c in codes]
        if len(a["dv"]) > 1:
            drows.append({"section": D.lab(v)})
        for c, x in zip(codes, grp):
            drows.append([D.vlab(g, c), str(len(x)), f(x.mean()), f(x.std(ddof=1))])
        allx = pd.concat(grp)
        N, k = len(allx), len(grp)
        ssb = sum(len(x) * (x.mean() - allx.mean()) ** 2 for x in grp)
        ssw = sum(((x - x.mean()) ** 2).sum() for x in grp)
        F = (ssb / (k - 1)) / (ssw / (N - k))
        p = float(stats.f.sf(F, k - 1, N - k))
        eta = ssb / (ssb + ssw)
        lev_p = stats.levene(*grp, center="mean").pvalue
        notes = [f"η² = {nl(eta)}."]
        st[v] = {"F": num(F), "df1": k - 1, "df2": N - k, "p": num(p), "eta2": num(eta),
                 "levene_p": num(lev_p)}
        report_F, report_df, report_p = F, f"{k - 1}, {N - k}", p
        if lev_p < .05:
            wF, wd1, wd2, wp = _welch_anova(grp)
            notes.append("Levene's test indicated unequal variances "
                         f"({pt(lev_p)}); Welch's <i>F</i>({wd1}, {f(wd2)}) = {f(wF)}, {pt(wp)}.")
            st[v]["welch"] = {"F": num(wF), "df2": num(wd2), "p": num(wp)}
            warn.append(f"{v}: variances unequal (Levene p {'= ' if lev_p >= .001 else ''}{pf(lev_p)}); "
                        "Welch's F and Games-Howell are reported in place of the classic F and Tukey.")
            report_F, report_df, report_p = wF, f"{wd1}, {f(wd2)}", wp
        tables.append(table(
            f"One-Way ANOVA of {D.lab(v)} by {D.lab(g)}",
            [{"label": "Source", "align": "left"}, {"label": "<i>SS</i>"}, {"label": "<i>df</i>"},
             {"label": "<i>MS</i>"}, {"label": "<i>F</i>"}, {"label": "<i>p</i>"}],
            [["Between groups", f(ssb), str(k - 1), f(ssb / (k - 1)), f(F), pf(p)],
             ["Within groups", f(ssw), str(N - k), f(ssw / (N - k)), "", ""],
             ["Total", f(ssb + ssw), str(N - 1), "", "", ""]], general=" ".join(notes)))
        s = (f"For {D.lab(v)}, the difference across {D.lab(g)} groups was {sig(report_p)}, "
             f"{'Welch ' if lev_p < .05 else ''}<i>F</i>({report_df}) = {f(report_F)}, {pt(report_p)}, η² = {nl(eta)}.")
        if a.get("posthoc", True) and report_p < .05:
            prow, sigpairs = [], []
            gh = lev_p < .05
            if not gh:
                th = stats.tukey_hsd(*grp)
                ci = th.confidence_interval()
            for i, j in itertools.combinations(range(k), 2):
                if gh:
                    diff, pv, lo, hi = _games_howell(grp[i], grp[j], k)
                else:
                    diff, pv = float(th.statistic[i, j]), float(th.pvalue[i, j])
                    lo, hi = float(ci.low[i, j]), float(ci.high[i, j])
                prow.append([f"{D.vlab(g, codes[i])} – {D.vlab(g, codes[j])}", f(diff), pf(pv),
                             f"[{f(lo)}, {f(hi)}]"])
                if pv < .05:
                    sigpairs.append(f"{D.vlab(g, codes[i])} and {D.vlab(g, codes[j])} ({pt(pv)})")
            ph = "Games–Howell" if gh else "Tukey HSD"
            st[v]["posthoc"] = ph
            tables.append(table(
                f"{ph} Post Hoc Comparisons for {D.lab(v)}",
                [{"label": "Comparison", "align": "left"}, {"label": "Mean difference"},
                 {"label": "<i>p</i>"}, {"label": "95% CI"}], prow,
                general="CI = confidence interval."
                + (" Games–Howell is used because the group variances were unequal." if gh else "")))
            s += (f" {ph} post hoc tests showed significant differences between "
                  + "; ".join(sigpairs) + "." if sigpairs else
                  f" No pairwise comparison reached significance in the {ph} post hoc test.")
        sent.append(s)
        if min(len(x) for x in grp) < 10:
            warn.append(f"{v}: a group has fewer than 10 cases; consider Kruskal-Wallis or merging groups.")
    desc = table(f"Descriptive Statistics by {D.lab(g)}",
                 [{"label": D.lab(g), "align": "left"}, {"label": "<i>n</i>"}, {"label": "<i>M</i>"},
                  {"label": "<i>SD</i>"}], drows)
    return result(a, f"Differences by {D.lab(g)}", [desc] + tables,
                  "A one-way ANOVA was conducted (Tables {T1}–{TN}). " + " ".join(sent), warn, st)


def a_correlation(D, a):
    vars_ = a["vars"]
    method = a.get("method", "pearson")
    d = D.numeric(vars_)
    k = len(vars_)
    rows, st, ns = [], {}, []
    for i, v in enumerate(vars_):
        row = [f"{i + 1}. {D.lab(v)}", f(d[v].mean()), f(d[v].std(ddof=1))]
        for j, w in enumerate(vars_):
            if j > i:
                row.append("")
            elif j == i:
                row.append("—")
            else:
                pair = d[[v, w]].dropna()
                fn = stats.pearsonr if method == "pearson" else stats.spearmanr
                r, p = fn(pair[v], pair[w])
                ns.append(len(pair))
                row.append(nl(r) + stars(p))
                st[f"{v}|{w}"] = {"r": num(r), "p": num(p), "n": len(pair)}
        rows.append(row)
    cols = [{"label": "Variable", "align": "left"}, {"label": "<i>M</i>"}, {"label": "<i>SD</i>"}] + \
           [{"label": str(i + 1)} for i in range(k)]
    nnote = f"<i>N</i> = {ns[0]}." if len(set(ns)) == 1 else f"<i>N</i> ranges from {min(ns)} to {max(ns)} (pairwise deletion)."
    name = "Pearson" if method == "pearson" else "Spearman"
    t = table(f"Means, Standard Deviations, and {name} Correlations Among the Study Variables",
              cols, rows, general=nnote + ("" if method == "pearson" else " Spearman's rho reported."),
              probability=STAR_NOTE)
    sym = "<i>r</i>" if method == "pearson" else "<i>r</i><sub>s</sub>"
    sent = []
    for key, s in st.items():
        v, w = key.split("|")
        size = abs(s["r"])
        strength = "weak" if size < .30 else "moderate" if size < .50 else "strong"
        direction = "positive" if s["r"] > 0 else "negative"
        sent.append(f"{D.lab(v)} and {D.lab(w)} had a {strength} {direction} relationship that was "
                    f"{sig(s['p'])}, {sym}({s['n'] - 2}) = {nl(s['r'])}, {pt(s['p'])}.")
    return result(a, "Correlation analysis", [t],
                  f"Table {{T1}} shows the {name} correlations. " + " ".join(sent), [], st)


def a_chi_square(D, a):
    r, c = a["row"], a["col"]
    d = D.df[[r, c]].dropna()
    ct = pd.crosstab(d[r], d[c])
    chi2, p, dof, exp = stats.chi2_contingency(ct, correction=False)
    N = int(ct.values.sum())
    V = math.sqrt(chi2 / (N * (min(ct.shape) - 1)))
    low = int((exp < 5).sum())
    warn, notes = [], []
    st = {"chi2": num(chi2), "df": int(dof), "p": num(p), "cramers_v": num(V), "n": N,
          "cells_expected_below_5": low}
    stat_txt = f"χ²({dof}, <i>N</i> = {N}) = {f(chi2)}, {pt(p)}, Cramér's <i>V</i> = {nl(V)}"
    if low:
        share = 100 * low / exp.size
        notes.append(f"{low} cell(s) ({f(share, 1)}%) had an expected count below 5.")
        if ct.shape == (2, 2):
            fp = stats.fisher_exact(ct)[1]
            st["fisher_p"] = num(fp)
            notes.append(f"Fisher's exact test {pt(fp)}.")
            warn.append("2x2 table with small expected counts: report Fisher's exact test.")
        elif share > 20:
            warn.append("More than 20% of cells have expected counts below 5; merge categories "
                        "or treat the chi-square result as unreliable.")
    rows = []
    for rc in ct.index:
        tot = ct.loc[rc].sum()
        row = [D.vlab(r, rc)]
        for cc in ct.columns:
            row += [str(int(ct.loc[rc, cc])), f(100 * ct.loc[rc, cc] / tot, 1)]
        rows.append(row + [str(int(tot))])
    cols = [{"label": D.lab(r), "align": "left"}]
    sp = []
    for i, cc in enumerate(ct.columns):
        cols += [{"label": "<i>n</i>"}, {"label": "%"}]
        sp.append({"label": D.vlab(c, cc), "from": 1 + 2 * i, "to": 2 + 2 * i})
    cols.append({"label": "Total"})
    t = table(f"Cross-Tabulation of {D.lab(r)} and {D.lab(c)}", cols, rows, spanners=sp,
              general=" ".join(["Percentages are row percentages.", stat_txt + "."] + notes))
    text = (f"A chi-square test of independence examined the association between {D.lab(r)} and "
            f"{D.lab(c)} (Table {{T1}}). The association was {sig(st.get('fisher_p', p))}, {stat_txt}.")
    return result(a, f"Association between {D.lab(r)} and {D.lab(c)}", [t], text, warn, st)


def _design(D, a, ivs):
    """Numeric design frame with dummy coding and centred interaction terms."""
    cols = list(dict.fromkeys(ivs))
    dummies = a.get("dummies", [])
    inter = a.get("interactions", [])
    base_needed = [a["dv"]] + [c for c in cols if "×" not in c]
    for x, m in inter:
        base_needed += [x, m]
    base_needed = list(dict.fromkeys(base_needed))
    raw = D.df[base_needed].copy()
    for c in base_needed:
        if c not in dummies:
            raw[c] = pd.to_numeric(raw[c], errors="coerce")
    raw = raw.dropna()
    X = pd.DataFrame(index=raw.index)
    names = {}
    for c in cols:
        if "×" in c:
            continue
        if c in dummies:
            codes = sorted(raw[c].unique())
            ref = a.get("reference", {}).get(c, codes[0])
            for code in codes:
                if code == ref:
                    continue
                key = f"{c}={code}"
                X[key] = (raw[c] == code).astype(float)
                names[key] = f"{D.lab(c)}: {D.vlab(c, code)} (ref. {D.vlab(c, ref)})"
        else:
            X[c] = raw[c]
            names[c] = D.lab(c)
    for x, m in inter:
        key = f"{x}×{m}"
        X[x] = raw[x] - raw[x].mean()
        X[m] = raw[m] - raw[m].mean()
        X[key] = X[x] * X[m]
        names[x], names[m] = D.lab(x) + " (centred)", D.lab(m) + " (centred)"
        names[key] = f"{D.lab(x)} × {D.lab(m)}"
    return raw[a["dv"]].astype(float), X, names


def _block_cols(X, block):
    out = []
    for c in block:
        out += [k for k in X.columns if k == c or k.startswith(c + "=")]
    return out


def a_regression(D, a):
    dv = a["dv"]
    blocks = a.get("blocks") or [a["ivs"]]
    blocks = [list(b) for b in blocks]
    inter_keys = [f"{x}×{m}" for x, m in a.get("interactions", [])]
    if inter_keys:
        blocks.append(inter_keys)
    all_ivs = [v for b in blocks for v in b]
    y, X, names = _design(D, a, all_ivs)
    warn, st, models = [], {}, []
    used = []
    for b in blocks:
        used += _block_cols(X, b)
        m = ols(y.values, X[used].values, used)
        models.append((list(used), m))
    final_cols, m = models[-1]
    n = m["n"]
    if n < 50 + 8 * len(final_cols):
        warn.append(f"N = {n} is below the 50 + 8k guideline ({50 + 8 * len(final_cols)}) for "
                    f"{len(final_cols)} predictors.")
    for name, v in zip(m["names"][1:], m["vif"][1:]):
        if v > 5 and "×" not in name:
            warn.append(f"{name}: VIF = {f(v)} suggests multicollinearity (above 5).")
    if not 1.5 <= m["dw"] <= 2.5:
        warn.append(f"Durbin-Watson = {f(m['dw'])}, outside 1.5-2.5; check independence of errors.")
    sw = stats.shapiro(m["resid"]) if 3 <= n <= 5000 else None
    if sw is not None and sw.pvalue < .05 and abs(stats.skew(m["resid"])) > 1:
        warn.append("Residuals are clearly non-normal; check the residual plots (histogram and normal P-P plot in SPSS) and outliers.")
    rows = []
    for mi, (cols_, mm) in enumerate(models):
        if len(models) > 1:
            rows.append({"section": f"Step {mi + 1}"})
        for i, nm in enumerate(mm["names"]):
            rows.append([names.get(nm, nm), f(mm["b"][i]), f(mm["se"][i]),
                         "" if i == 0 else nl(mm["beta"][i]), f(mm["t"][i]), pf(mm["p"][i]),
                         f"[{f(mm['lo'][i])}, {f(mm['hi'][i])}]"]
                        + ([] if len(models) > 1 else ["" if i == 0 else f(mm["vif"][i])]))
    cols = [{"label": "Predictor", "align": "left"}, {"label": "<i>B</i>"}, {"label": "<i>SE</i>"},
            {"label": "β"}, {"label": "<i>t</i>"}, {"label": "<i>p</i>"}, {"label": "95% CI"}]
    if len(models) == 1:
        cols.append({"label": "VIF"})
    fit = (f"<i>R</i>² = {nl(m['r2'])}, adjusted <i>R</i>² = {nl(m['adj_r2'])}, "
           f"<i>F</i>({m['df1']}, {m['df2']}) = {f(m['F'])}, {pt(m['pF'])}")
    kind = ("Hierarchical" if len(models) > 1 else "Multiple" if len(final_cols) > 1 else "Simple")
    tables = [table(f"{kind} Linear Regression Predicting {D.lab(dv)}", cols, rows,
                    general=f"<i>N</i> = {n}. {fit}. CI = confidence interval for <i>B</i>."
                    + (f" Durbin–Watson = {f(m['dw'])}." if len(models) == 1 else ""))]
    st["final"] = {"r2": num(m["r2"]), "adj_r2": num(m["adj_r2"]), "F": num(m["F"]),
                   "df1": m["df1"], "df2": m["df2"], "p": num(m["pF"]), "n": n, "dw": num(m["dw"]),
                   "coefficients": {nm: {"b": num(m["b"][i]), "se": num(m["se"][i]),
                                         "beta": num(m["beta"][i]), "t": num(m["t"][i]),
                                         "p": num(m["p"][i]), "vif": num(m["vif"][i])}
                                    for i, nm in enumerate(m["names"])}}
    if len(models) > 1:
        srows, prev = [], None
        st["steps"] = []
        for mi, (cols_, mm) in enumerate(models):
            if prev is None:
                dr2, dF, d1, dp = mm["r2"], mm["F"], mm["df1"], mm["pF"]
            else:
                d1 = mm["df1"] - prev["df1"]
                dr2 = mm["r2"] - prev["r2"]
                dF = (dr2 / d1) / ((1 - mm["r2"]) / mm["df2"])
                dp = float(stats.f.sf(dF, d1, mm["df2"]))
            srows.append([f"Step {mi + 1}", nl(math.sqrt(max(mm["r2"], 0))), nl(mm["r2"]),
                          nl(mm["adj_r2"]), nl(dr2), f(dF), f"{d1}, {mm['df2']}", pf(dp)])
            st["steps"].append({"r2": num(mm["r2"]), "delta_r2": num(dr2), "delta_F": num(dF), "p": num(dp)})
            prev = mm
        tables.insert(0, table(
            f"Model Summary of the Hierarchical Regression Predicting {D.lab(dv)}",
            [{"label": "Model", "align": "left"}, {"label": "<i>R</i>"}, {"label": "<i>R</i>²"},
             {"label": "Adjusted <i>R</i>²"}, {"label": "Δ<i>R</i>²"}, {"label": "Δ<i>F</i>"},
             {"label": "<i>df</i>"}, {"label": "<i>p</i>"}], srows))
    sigp = [names.get(nm, nm) + f" (β = {nl(m['beta'][i])}, {pt(m['p'][i])})"
            for i, nm in enumerate(m["names"]) if i and m["p"][i] < .05]
    nsp = [names.get(nm, nm) for i, nm in enumerate(m["names"]) if i and m["p"][i] >= .05]
    text = (f"A {kind.lower()} linear regression was run with {D.lab(dv)} as the dependent variable "
            f"(Table {{TN}}). The model was {sig(m['pF'])}, <i>F</i>({m['df1']}, {m['df2']}) = "
            f"{f(m['F'])}, {pt(m['pF'])}, and explained {f(100 * m['r2'], 1)}% of the variance "
            f"(<i>R</i>² = {nl(m['r2'])}, adjusted <i>R</i>² = {nl(m['adj_r2'])}).")
    if sigp:
        text += " Significant predictors: " + "; ".join(sigp) + "."
    if nsp:
        text += " Not significant: " + ", ".join(nsp) + "."
    return result(a, f"Regression analysis: {D.lab(dv)}", tables, text, warn, st)


def a_logistic(D, a):
    try:
        import statsmodels.api as sm
    except ImportError:
        sys.exit("Logistic regression needs statsmodels: pip install statsmodels")
    y, X, names = _design(D, a, a["ivs"])
    codes = sorted(y.unique())
    if len(codes) != 2:
        sys.exit(f"{a['dv']} must have exactly 2 categories for binary logistic regression; found {codes}")
    yb = (y == codes[1]).astype(float)
    fit = sm.Logit(yb, sm.add_constant(X)).fit(disp=0)
    n = int(fit.nobs)
    ll0, ll1 = fit.llnull, fit.llf
    cox = 1 - math.exp(2 * (ll0 - ll1) / n)
    nag = cox / (1 - math.exp(2 * ll0 / n))
    ci = fit.conf_int()
    rows = []
    order = list(X.columns) + ["const"]
    st = {"n": n, "nagelkerke_r2": num(nag), "model_chi2": num(fit.llr), "p": num(fit.llr_pvalue),
          "coefficients": {}}
    for k in order:
        b, se, p = fit.params[k], fit.bse[k], fit.pvalues[k]
        rows.append([names.get(k, "Constant"), f(b), f(se), f((b / se) ** 2), pf(p), f(math.exp(b)),
                     "" if k == "const" else f"[{f(math.exp(ci.loc[k, 0]))}, {f(math.exp(ci.loc[k, 1]))}]"])
        st["coefficients"][k] = {"b": num(b), "se": num(se), "p": num(p), "or": num(math.exp(b))}
    pred = (fit.predict() >= .5).astype(float)
    acc = float((pred == yb.values).mean())
    t = table(f"Binary Logistic Regression Predicting {D.lab(a['dv'])}",
              [{"label": "Predictor", "align": "left"}, {"label": "<i>B</i>"}, {"label": "<i>SE</i>"},
               {"label": "Wald"}, {"label": "<i>p</i>"}, {"label": "<i>OR</i>"},
               {"label": "95% CI for <i>OR</i>"}], rows,
              general=(f"<i>N</i> = {n}. Outcome coded 1 = {D.vlab(a['dv'], codes[1])}. "
                       f"Model χ²({int(fit.df_model)}) = {f(fit.llr)}, {pt(fit.llr_pvalue)}; "
                       f"−2 log likelihood = {f(-2 * ll1)}; Nagelkerke <i>R</i>² = {nl(nag)}; "
                       f"{f(100 * acc, 1)}% of cases correctly classified. <i>OR</i> = odds ratio."))
    text = (f"A binary logistic regression predicted {D.lab(a['dv'])} (Table {{T1}}). The model was "
            f"{sig(fit.llr_pvalue)}, χ²({int(fit.df_model)}) = {f(fit.llr)}, {pt(fit.llr_pvalue)}, "
            f"Nagelkerke <i>R</i>² = {nl(nag)}. [Interpret each significant odds ratio.]")
    return result(a, f"Logistic regression: {D.lab(a['dv'])}", [t], text, [], st)


def a_mannwhitney(D, a):
    g = a["group"]
    c1, c2 = _two_groups(D, a)
    l1, l2 = D.vlab(g, c1), D.vlab(g, c2)
    d = D.numeric(a["dv"])
    rows, st, sent = [], {}, []
    for v in a["dv"]:
        x = d[v][D.df[g] == c1].dropna()
        y = d[v][D.df[g] == c2].dropna()
        n1, n2 = len(x), len(y)
        res = stats.mannwhitneyu(x, y, alternative="two-sided", method="asymptotic", use_continuity=False)
        U = min(res.statistic, n1 * n2 - res.statistic)
        z = stats.norm.isf(res.pvalue / 2) * (-1)
        r = abs(z) / math.sqrt(n1 + n2)
        ranks = stats.rankdata(np.concatenate([x, y]))
        mr1, mr2 = ranks[:n1].mean(), ranks[n1:].mean()
        rows.append([D.lab(v), f(x.median()), f(mr1), f(y.median()), f(mr2), f(U), f(z),
                     pf(res.pvalue), nl(r)])
        st[v] = {"U": num(U), "z": num(z), "p": num(res.pvalue), "r": num(r)}
        sent.append(f"For {D.lab(v)}, {l1} (<i>Mdn</i> = {f(x.median())}) and {l2} (<i>Mdn</i> = "
                    f"{f(y.median())}) {'differed' if res.pvalue < .05 else 'did not differ'} "
                    f"significantly, <i>U</i> = {f(U)}, <i>z</i> = {f(z)}, {pt(res.pvalue)}, <i>r</i> = {nl(r)}.")
    cols = [{"label": "Variable", "align": "left"}, {"label": "<i>Mdn</i>"}, {"label": "Mean rank"},
            {"label": "<i>Mdn</i>"}, {"label": "Mean rank"}, {"label": "<i>U</i>"},
            {"label": "<i>z</i>"}, {"label": "<i>p</i>"}, {"label": "<i>r</i>"}]
    t = table(f"Mann–Whitney <i>U</i> Test by {D.lab(g)}", cols, rows,
              spanners=[{"label": l1, "from": 1, "to": 2}, {"label": l2, "from": 3, "to": 4}],
              general="<i>r</i> = <i>z</i>/√<i>N</i> (effect size).")
    return result(a, f"Differences by {D.lab(g)}", [t],
                  "A Mann–Whitney <i>U</i> test was conducted (Table {T1}). " + " ".join(sent), [], st)


def a_kruskal(D, a):
    g = a["factor"]
    codes = D.groups(g, a.get("groups"))
    d = D.numeric(a["dv"])
    rows, st, sent = [], {}, []
    for v in a["dv"]:
        grp = [d[v][D.df[g] == c].dropna() for c in codes]
        H, p = stats.kruskal(*grp)
        N = sum(len(x) for x in grp)
        eps = H / (N - 1)
        ranks = stats.rankdata(np.concatenate(grp))
        pos = 0
        rows.append({"section": f"{D.lab(v)}: <i>H</i>({len(grp) - 1}) = {f(H)}, {pt(p)}, ε² = {nl(eps)}"})
        for c, x in zip(codes, grp):
            rows.append([D.vlab(g, c), str(len(x)), f(x.median()), f(ranks[pos:pos + len(x)].mean())])
            pos += len(x)
        st[v] = {"H": num(H), "df": len(grp) - 1, "p": num(p), "epsilon2": num(eps)}
        sent.append(f"For {D.lab(v)}, the difference across groups was {sig(p)}, "
                    f"<i>H</i>({len(grp) - 1}) = {f(H)}, {pt(p)}, ε² = {nl(eps)}.")
    t = table(f"Kruskal–Wallis Test by {D.lab(g)}",
              [{"label": D.lab(g), "align": "left"}, {"label": "<i>n</i>"}, {"label": "<i>Mdn</i>"},
               {"label": "Mean rank"}], rows)
    return result(a, f"Differences by {D.lab(g)}", [t],
                  "A Kruskal–Wallis test was conducted (Table {T1}). " + " ".join(sent)
                  + " [If significant, follow up with pairwise Mann–Whitney tests with a Bonferroni correction.]",
                  [], st)


def a_wilcoxon(D, a):
    rows, st, sent = [], {}, []
    for pre, post in a["pairs"]:
        d = D.numeric([pre, post]).dropna()
        res = stats.wilcoxon(d[pre], d[post], method="approx", correction=False)
        z = -abs(stats.norm.isf(res.pvalue / 2))
        r = abs(z) / math.sqrt(len(d))
        rows.append([f"{D.lab(pre)} – {D.lab(post)}", str(len(d)), f(d[pre].median()),
                     f(d[post].median()), f(z), pf(res.pvalue), nl(r)])
        st[f"{pre}|{post}"] = {"z": num(z), "p": num(res.pvalue), "r": num(r)}
        sent.append(f"The change from {D.lab(pre)} (<i>Mdn</i> = {f(d[pre].median())}) to {D.lab(post)} "
                    f"(<i>Mdn</i> = {f(d[post].median())}) was {sig(res.pvalue)}, <i>z</i> = {f(z)}, "
                    f"{pt(res.pvalue)}, <i>r</i> = {nl(r)}.")
    t = table("Wilcoxon Signed-Rank Test",
              [{"label": "Pair", "align": "left"}, {"label": "<i>n</i>"}, {"label": "<i>Mdn</i> (first)"},
               {"label": "<i>Mdn</i> (second)"}, {"label": "<i>z</i>"}, {"label": "<i>p</i>"},
               {"label": "<i>r</i>"}], rows, general="<i>r</i> = <i>z</i>/√<i>N</i> (effect size).")
    return result(a, "Paired comparison", [t],
                  "A Wilcoxon signed-rank test was conducted (Table {T1}). " + " ".join(sent), [], st)


def _varimax(L, iters=100, tol=1e-6):
    p, k = L.shape
    R = np.eye(k)
    h = np.sqrt((L ** 2).sum(axis=1))
    h[h == 0] = 1
    Ln = L / h[:, None]
    last = 0
    for _ in range(iters):
        LR = Ln @ R
        u, s, vt = np.linalg.svd(Ln.T @ (LR ** 3 - LR @ np.diag((LR ** 2).sum(axis=0)) / p))
        R = u @ vt
        if s.sum() < last * (1 + tol):
            break
        last = s.sum()
    return (Ln @ R) * h[:, None]


def a_efa(D, a):
    if a.get("items"):
        items = a["items"]
        d = D.numeric(items).dropna()
    else:  # constructs: use the reverse-coded items so loadings share one direction
        names = a.get("constructs") or list(D.constructs)
        d = pd.concat([D.constructs[c]["coded"] for c in names], axis=1).dropna()
        items = list(d.columns)
    n, p = d.shape
    R = np.corrcoef(d.values, rowvar=False)
    inv = np.linalg.inv(R)
    partial = -inv / np.sqrt(np.outer(np.diag(inv), np.diag(inv)))
    off = ~np.eye(p, dtype=bool)
    kmo = (R[off] ** 2).sum() / ((R[off] ** 2).sum() + (partial[off] ** 2).sum())
    chi2 = -(n - 1 - (2 * p + 5) / 6) * math.log(np.linalg.det(R))
    dfb = p * (p - 1) // 2
    pb = float(stats.chi2.sf(chi2, dfb))
    vals, vecs = np.linalg.eigh(R)
    order = np.argsort(vals)[::-1]
    vals, vecs = vals[order], vecs[:, order]
    k = a.get("n_factors") or int((vals > 1).sum())
    L = vecs[:, :k] * np.sqrt(vals[:k])
    if k > 1 and a.get("rotation", "varimax") == "varimax":
        L = _varimax(L)
    ss = (L ** 2).sum(axis=0)
    order_f = np.argsort(ss)[::-1]
    L, ss = L[:, order_f], ss[order_f]
    L = L * np.where(L.sum(axis=0) < 0, -1, 1)
    cut = a.get("suppress", .40)
    primary = np.abs(L).argmax(axis=1)
    idx = sorted(range(p), key=lambda i: (primary[i], -abs(L[i, primary[i]])))
    rows, warn = [], []
    for i in idx:
        h2 = (L[i] ** 2).sum()
        rows.append([items[i]] + [nl(x) if abs(x) >= cut else "" for x in L[i]] + [nl(h2)])
        if (np.abs(L[i]) >= cut).sum() > 1:
            warn.append(f"{items[i]} cross-loads on more than one component at {nl(cut)} or above.")
        if np.abs(L[i]).max() < cut:
            warn.append(f"{items[i]} does not load {nl(cut)} or above on any component.")
    rows.append(["Eigenvalue (rotated)"] + [f(x) for x in ss] + [""])
    rows.append(["% of variance"] + [f(100 * x / p) for x in ss] + [""])
    rows.append(["Cumulative %"] + [f(x) for x in np.cumsum(100 * ss / p)] + [""])
    if kmo < .60:
        warn.append(f"KMO = {nl(kmo)} is below .60; the data are not well suited to factor analysis.")
    if n < 100 or n < 5 * p:
        warn.append(f"n = {n} for {p} items; factor analysis usually needs at least 100 cases and 5 per item.")
    rot = "varimax rotation" if k > 1 and a.get("rotation", "varimax") == "varimax" else "no rotation"
    t = table("Rotated Component Matrix of the Exploratory Factor Analysis" if k > 1 else
              "Component Matrix of the Exploratory Factor Analysis",
              [{"label": "Item", "align": "left"}] + [{"label": str(i + 1)} for i in range(k)]
              + [{"label": "Communality"}], rows,
              general=(f"<i>N</i> = {n}. Extraction: principal component analysis with {rot}. "
                       f"Loadings below {nl(cut)} are not shown. KMO = {nl(kmo)}; Bartlett's test of "
                       f"sphericity χ²({dfb}) = {f(chi2)}, {pt(pb)}."))
    st = {"kmo": num(kmo), "bartlett_chi2": num(chi2), "bartlett_df": dfb, "bartlett_p": num(pb),
          "n_factors": int(k), "eigenvalues": [num(x) for x in vals],
          "variance_explained": num(100 * ss.sum() / p)}
    text = (f"An exploratory factor analysis (principal component analysis, {rot}) was run on {p} "
            f"items (Table {{T1}}). Sampling adequacy was {'acceptable' if kmo >= .60 else 'poor'} "
            f"(KMO = {nl(kmo)}), and Bartlett's test of sphericity was {sig(pb)}, χ²({dfb}) = {f(chi2)}, "
            f"{pt(pb)}. {k} component(s) with eigenvalues above 1 explained "
            f"{f(100 * ss.sum() / p, 1)}% of the variance.")
    return result(a, "Exploratory factor analysis", [t], text, warn, st)


def a_mediation(D, a):
    x, m, y = a["x"], a["m"], a["y"]
    cov = a.get("covariates", [])
    d = D.numeric([x, m, y] + cov).dropna()
    n = len(d)
    C = d[cov].values if cov else np.empty((n, 0))

    def paths(dd, CC):
        ma = ols(dd[m].values, np.column_stack([dd[x].values, CC]), [x] + cov)
        mb = ols(dd[y].values, np.column_stack([dd[x].values, dd[m].values, CC]), [x, m] + cov)
        mc = ols(dd[y].values, np.column_stack([dd[x].values, CC]), [x] + cov)
        return ma, mb, mc

    ma, mb, mc = paths(d, C)
    ind = ma["b"][1] * mb["b"][2]
    rng = np.random.default_rng(a.get("seed", 12345))
    B = a.get("bootstrap", 5000)
    arr = d[[x, m, y] + cov].values
    boots = np.empty(B)
    for i in range(B):
        s = arr[rng.integers(0, n, n)]
        Xa = np.column_stack([np.ones(n), s[:, 0], s[:, 3:]])
        a_ = np.linalg.lstsq(Xa, s[:, 1], rcond=None)[0][1]
        Xb = np.column_stack([np.ones(n), s[:, 0], s[:, 1], s[:, 3:]])
        b_ = np.linalg.lstsq(Xb, s[:, 2], rcond=None)[0][2]
        boots[i] = a_ * b_
    lo, hi = np.percentile(boots, [2.5, 97.5])

    def row(label, mod, i):
        return [label, f(mod["b"][i]), f(mod["se"][i]), f(mod["t"][i]), pf(mod["p"][i]),
                f"[{f(mod['lo'][i])}, {f(mod['hi'][i])}]"]

    rows = [row(f"a: {D.lab(x)} → {D.lab(m)}", ma, 1),
            row(f"b: {D.lab(m)} → {D.lab(y)}", mb, 2),
            row(f"c (total): {D.lab(x)} → {D.lab(y)}", mc, 1),
            row(f"c′ (direct): {D.lab(x)} → {D.lab(y)}", mb, 1),
            [f"Indirect effect (a × b)", f(ind), f(boots.std(ddof=1)), "", "", f"[{f(lo)}, {f(hi)}]"]]
    medi = not (lo <= 0 <= hi)
    kind = ("no mediation" if not medi else "full mediation" if mb["p"][1] >= .05 else "partial mediation")
    t = table(f"Mediation of {D.lab(m)} in the Relationship Between {D.lab(x)} and {D.lab(y)}",
              [{"label": "Path", "align": "left"}, {"label": "<i>B</i>"}, {"label": "<i>SE</i>"},
               {"label": "<i>t</i>"}, {"label": "<i>p</i>"}, {"label": "95% CI"}], rows,
              general=(f"<i>N</i> = {n}. Unstandardised coefficients. The indirect effect uses a "
                       f"percentile bootstrap confidence interval with {B:,} resamples; the interval "
                       "excludes zero when mediation is supported."))
    st = {"a": num(ma["b"][1]), "b": num(mb["b"][2]), "c": num(mc["b"][1]), "c_prime": num(mb["b"][1]),
          "indirect": num(ind), "ci": [num(lo), num(hi)], "conclusion": kind, "n": n}
    text = (f"A mediation analysis with {B:,} bootstrap resamples tested whether {D.lab(m)} mediates "
            f"the effect of {D.lab(x)} on {D.lab(y)} (Table {{T1}}). The indirect effect was "
            f"<i>B</i> = {f(ind)}, 95% CI [{f(lo)}, {f(hi)}], which "
            f"{'excludes' if medi else 'includes'} zero, indicating {kind}. The direct effect was "
            f"<i>B</i> = {f(mb['b'][1])}, {pt(mb['p'][1])}.")
    return result(a, "Mediation analysis", [t], text,
                  ["Mediation on cross-sectional data shows a pattern consistent with mediation, not causation."], st)


def a_twoway(D, a):
    try:
        import statsmodels.formula.api as smf
        from statsmodels.stats.anova import anova_lm
    except ImportError:
        sys.exit("Two-way ANOVA needs statsmodels: pip install statsmodels")
    dv, (f1, f2) = a["dv"], a["factors"]
    d = D.df[[dv, f1, f2]].copy()
    d[dv] = pd.to_numeric(d[dv], errors="coerce")
    d = d.dropna().rename(columns={dv: "y", f1: "A", f2: "B"})
    fit = smf.ols("y ~ C(A, Sum) * C(B, Sum)", data=d).fit()
    tab = anova_lm(fit, typ=3)
    sse, dfe = tab.loc["Residual", "sum_sq"], tab.loc["Residual", "df"]
    lab = {"C(A, Sum)": D.lab(f1), "C(B, Sum)": D.lab(f2),
           "C(A, Sum):C(B, Sum)": f"{D.lab(f1)} × {D.lab(f2)}"}
    rows, st, sent = [], {}, []
    for k, name in lab.items():
        ss, df_, F, p = tab.loc[k, ["sum_sq", "df", "F", "PR(>F)"]]
        pe = ss / (ss + sse)
        rows.append([name, f(ss), f(df_, 0), f(ss / df_), f(F), pf(p), nl(pe)])
        st[name] = {"F": num(F), "df": num(df_), "p": num(p), "partial_eta2": num(pe)}
        sent.append(f"{name}: <i>F</i>({f(df_, 0)}, {f(dfe, 0)}) = {f(F)}, {pt(p)}, partial η² = {nl(pe)}")
    rows.append(["Error", f(sse), f(dfe, 0), f(sse / dfe), "", "", ""])
    cells = d.groupby(["A", "B"])["y"].agg(["count", "mean", "std"])
    crow = [[f"{D.vlab(f1, i)} / {D.vlab(f2, j)}", str(int(r["count"])), f(r["mean"]), f(r["std"])]
            for (i, j), r in cells.iterrows()]
    t0 = table(f"Descriptive Statistics of {D.lab(dv)} by {D.lab(f1)} and {D.lab(f2)}",
               [{"label": "Group", "align": "left"}, {"label": "<i>n</i>"}, {"label": "<i>M</i>"},
                {"label": "<i>SD</i>"}], crow)
    t1 = table(f"Two-Way ANOVA of {D.lab(dv)} by {D.lab(f1)} and {D.lab(f2)}",
               [{"label": "Source", "align": "left"}, {"label": "<i>SS</i>"}, {"label": "<i>df</i>"},
                {"label": "<i>MS</i>"}, {"label": "<i>F</i>"}, {"label": "<i>p</i>"},
                {"label": "Partial η²"}], rows, general=f"<i>N</i> = {len(d)}. Type III sums of squares.")
    return result(a, "Two-way ANOVA", [t0, t1],
                  "A two-way ANOVA was conducted (Tables {T1}–{TN}). " + "; ".join(sent)
                  + ". [Interpret the interaction first; if significant, describe simple effects.]", [], st)


ANALYSES = {
    "frequencies": a_frequencies, "descriptives": a_descriptives, "reliability": a_reliability,
    "normality": a_normality, "ttest_ind": a_ttest_ind, "ttest_paired": a_ttest_paired,
    "ttest_one": a_ttest_one, "anova": a_anova, "correlation": a_correlation,
    "chi_square": a_chi_square, "regression": a_regression, "logistic": a_logistic,
    "mannwhitney": a_mannwhitney, "kruskal": a_kruskal, "wilcoxon": a_wilcoxon, "efa": a_efa,
    "mediation": a_mediation, "twoway_anova": a_twoway,
}

# ----------------------------------------------------------------- commands


def inspect(path):
    D = Data(path)
    df = D.df
    print(f"File: {path}\nCases: {len(df)}   Variables: {df.shape[1]}")
    dup = int(df.duplicated().sum())
    if dup:
        print(f"Duplicate rows: {dup}")
    print(f"\n{'name':<16}{'measure':<9}{'valid':>6}{'miss':>6}{'uniq':>6}  {'min':>7} {'max':>7}  label / values")
    for c in df.columns:
        s = df[c]
        numeric = pd.api.types.is_numeric_dtype(s)
        lo = f"{s.min():.4g}" if numeric and s.notna().any() else ""
        hi = f"{s.max():.4g}" if numeric and s.notna().any() else ""
        extra = D.labels.get(c, "")
        vl = D.value_labels.get(c)
        if vl:
            shown = "; ".join(f"{k:g}={v}" if isinstance(k, float) else f"{k}={v}" for k, v in list(vl.items())[:8])
            extra += f"  {{{shown}{'; ...' if len(vl) > 8 else ''}}}"
            if numeric:
                stray = sorted(set(s.dropna().unique()) - {(_as_num(k)) for k in vl})
                if stray and len(vl) > 1:
                    extra += f"  !! values without a label: {stray[:6]}"
        print(f"{c:<16}{(D.measure.get(c) or '').replace('unknown', ''):<9}{s.notna().sum():>6}{s.isna().sum():>6}"
              f"{s.nunique():>6}  {lo:>7} {hi:>7}  {extra}")
    print("\nNext: map variables to the research objectives, draft the plan, and confirm it with "
          "the user before running anything.")


def screen(path):
    """Screening report. PATH is a data file, or a plan JSON (only data, constructs, labels are used)."""
    plan = {}
    if str(path).lower().endswith(".json"):
        plan = json.loads(Path(path).read_text(encoding="utf-8"))
        data_path = Path(plan["data"])
        if not data_path.is_absolute():
            data_path = Path(path).resolve().parent / data_path
    else:
        data_path = Path(path)
    D = Data(data_path, plan)
    df = D.df
    raw_cols = [c for c in df.columns if c not in D.constructs]
    print(f"Screening {data_path.name}: {len(df)} cases, {len(raw_cols)} variables")
    dup = int(df[raw_cols].duplicated().sum())
    print(f"Duplicate rows: {dup}" + ("  <- ask before removing" if dup else ""))
    miss = df[raw_cols].isna().sum()
    miss = miss[miss > 0]
    print("Missing values: " + ("none" if miss.empty else ", ".join(
        f"{c} {n} ({100 * n / len(df):.1f}%)" for c, n in miss.items())))
    item_cols = {i for c in D.constructs.values() for i in c["items"]}
    if not D.constructs:
        print("No constructs given: pass a plan JSON with \"constructs\" to check ranges, "
              "reverse coding, straight-lining and score outliers.")
    for name, c in D.constructs.items():
        d = c["coded"]
        k = d.shape[1]
        print(f"\n[{name}] {k} items" + (f", scale {c['scale'][0]}-{c['scale'][1]}" if c.get("scale") else ""))
        if c.get("scale"):
            lo, hi = c["scale"]
            rawd = D.numeric(c["items"])
            bad = {i: sorted(set(rawd[i].dropna()[(rawd[i].dropna() < lo) | (rawd[i].dropna() > hi)]))
                   for i in c["items"]}
            bad = {i: v for i, v in bad.items() if v}
            print("  out-of-range values: " + (str(bad) if bad else "none"))
        full = d.dropna()
        for i in d.columns:
            r = full[i].corr(full.drop(columns=i).sum(axis=1)) if k > 1 else float("nan")
            if r < 0:
                print(f"  {i}: item-rest r = {r:.2f} (negative) <- "
                      + ("check that it should be in \"reverse\"" if i in c.get("reverse", [])
                         else "looks negatively worded and not reversed; confirm, then add to \"reverse\""))
            elif r < .30:
                print(f"  {i}: item-rest r = {r:.2f} (below .30)")
        if k >= 4:
            rawd = D.numeric(c["items"]).dropna()
            sl = int((rawd.nunique(axis=1) == 1).sum())
            print(f"  straight-liners (same answer on all {k} items): {sl}"
                  + ("  <- suspicious only if the scale has reversed items or this recurs across scales" if sl else ""))
        x = df[name].dropna()
        z = (x - x.mean()) / x.std(ddof=1)
        out = int((z.abs() > 3.29).sum())
        print(f"  score: n = {len(x)}, M = {x.mean():.2f}, SD = {x.std(ddof=1):.2f}, skewness = {x.skew():.2f}, "
              f"kurtosis = {x.kurt():.2f}, outliers (|z| > 3.29) = {out}")
    cats = [c for c in raw_cols if c not in item_cols
            and (c in D.value_labels or df[c].nunique() <= 8)]
    if cats:
        print("\nGroup sizes (possible grouping variables):")
        for c in cats:
            counts = df[c].value_counts().sort_index()
            small = " <- group under 10" if (counts < 10).any() else ""
            print(f"  {c}: " + ", ".join(f"{D.vlab(c, k_)} = {int(n)}" for k_, n in counts.items()) + small)
    print("\nNothing has been changed. Put each proposed action on the confirmation card.")


def run(plan_path, out):
    plan = json.loads(Path(plan_path).read_text(encoding="utf-8"))
    data_path = Path(plan["data"])
    if not data_path.is_absolute():
        data_path = Path(plan_path).resolve().parent / data_path
    D = Data(data_path, plan)
    blocks, log = [], []
    if plan.get("title"):
        blocks.append({"type": "title", "text": plan["title"]})
    for i, a in enumerate(plan["analyses"], 1):
        kind = a.get("type")
        if kind not in ANALYSES:
            sys.exit(f"Analysis {i}: unknown type {kind!r}. Known: {', '.join(ANALYSES)}")
        try:
            r = ANALYSES[kind](D, a)
        except KeyError as e:
            sys.exit(f"Analysis {i} ({kind}): missing key or variable {e}")
        if a.get("answers"):
            r["blocks"][0]["answers"] = a["answers"]
        blocks += r["blocks"]
        log.append({"n": i, "type": kind, "answers": a.get("answers"), "warnings": r["warnings"],
                    "stats": r["stats"]})
    spec = {"title": plan.get("title"), "source": str(data_path.name), "n_cases": len(D.df),
            "score_notes": D.score_notes, "blocks": blocks, "log": log}
    Path(out).write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Wrote {out}: {sum(b['type'] == 'table' for b in blocks)} table(s) from {len(log)} analysis step(s).")
    for note in D.score_notes:
        print("  score:", note)
    for e in log:
        for w in e["warnings"]:
            print(f"  WARNING [{e['n']} {e['type']}]: {w}")
    print("Next: read the warnings, rewrite each draft paragraph against its research question, "
          "then run build_report.py.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("inspect")
    s.add_argument("data")
    s = sub.add_parser("screen")
    s.add_argument("data_or_plan")
    s = sub.add_parser("run")
    s.add_argument("plan")
    s.add_argument("--out", default="results.json")
    args = ap.parse_args()
    if args.cmd == "inspect":
        inspect(args.data)
    elif args.cmd == "screen":
        screen(args.data_or_plan)
    else:
        run(args.plan, args.out)


if __name__ == "__main__":
    main()
