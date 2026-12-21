"""Shoreline change / managed retreat impact model for Ventura.

Real data:  python src/shoreline_model.py --shorelines ts.csv --zones zones.csv [--drivers drivers.csv]
Demo:       python src/shoreline_model.py --demo        (SIMULATED data, code verification only)

ts.csv      : 'dates' column + one column per transect (cross-shore metres, positive seaward, tide corrected)
zones.csv   : transect,zone   with zones surfers_p1, surfers_p2, pierpont
drivers.csv : date,wave_energy,river_q  (monthly)
"""
import argparse, numpy as np, pandas as pd
from scipy import stats
from sklearn.ensemble import GradientBoostingRegressor

def tide_correct(x, tide_m, slope=0.083, ref_m=0.0):
    """Shift waterline positions to a common datum. ref_m must use the same datum as tide_m."""
    return x + (tide_m - ref_m) / slope

def monthly_zones(ts, zones):
    ts = ts.copy(); ts["dates"] = pd.to_datetime(ts["dates"], utc=True).dt.tz_localize(None)
    m = ts.set_index("dates").resample("MS").median()
    # remove each transect's mean so that dropouts do not shift the zone average
    anom = m - m.mean()
    return pd.DataFrame({z: anom[[t for t in g.transect if t in anom]].median(axis=1)
                         for z, g in zones.groupby("zone")})

def trend(s, start=None, end=None):
    s = s.loc[start:end].dropna()
    t = s.index.year + (s.index.month - 1) / 12
    slope, _, lo, hi = stats.theilslopes(s.values, t)
    return slope, lo, hi

def winter_recovery(s, min_drop=3.0):
    """Recovery = (spring - winter trough) / (autumn - winter trough)."""
    out = []
    for y in range(s.index.year.min(), s.index.year.max()):
        pre = s.loc[f"{y}-08":f"{y}-10"].median()
        low = s.loc[f"{y}-12":f"{y+1}-03"].min()
        spr = s.loc[f"{y+1}-04":f"{y+1}-06"].median()
        if np.isfinite([pre, low, spr]).all() and pre - low >= min_drop:
            out.append((y + 1, pre - low, (spr - low) / (pre - low)))
    return pd.DataFrame(out, columns=["water_year", "drawdown_m", "recovery"])

def baci(treated, control, built=("2010-07", "2012-12"), end="2024-09"):
    """Before-After-Control-Impact on water-year means; construction months excluded."""
    d = (treated - control).loc[:end].dropna()
    wy = d.index.year + (d.index.month >= 10)
    a = d.groupby(wy).mean()
    before = a[a.index <= pd.Timestamp(built[0]).year]
    after = a[a.index > pd.Timestamp(built[1]).year]
    test = stats.ttest_ind(after, before, equal_var=False)
    ci = test.confidence_interval()
    return dict(effect_m=after.mean() - before.mean(), lo=ci.low, hi=ci.high, p=test.pvalue,
                n_before=len(before), n_after=len(after))

def forecast_skill(s, drivers, train_frac=0.7):
    """Predict month-on-month change; chronological split; baseline = training monthly climatology."""
    X = drivers.reindex(s.index).copy()
    for c in ["wave_energy", "river_q"]:
        for k in (1, 3, 6):
            X[f"{c}_{k}"] = X[c].rolling(k).sum()
    X["prev_pos"] = s.shift(1)
    X["sin"] = np.sin(2*np.pi*s.index.month/12); X["cos"] = np.cos(2*np.pi*s.index.month/12)
    df = X.assign(y=s.diff()).dropna()
    n = int(len(df)*train_frac); tr, te = df.iloc[:n], df.iloc[n:]
    model = GradientBoostingRegressor(n_estimators=250, max_depth=2, learning_rate=0.03,
                                      subsample=0.8, random_state=0)
    pred = model.fit(tr.drop(columns="y"), tr.y).predict(te.drop(columns="y"))
    base = tr.y.groupby(tr.index.month).mean().reindex(te.index.month).values
    rmse = lambda e: float(np.sqrt(np.mean(np.square(e))))
    return dict(rmse_model=rmse(te.y - pred), rmse_climatology=rmse(te.y - base),
                test_months=len(te), series=pd.DataFrame({"obs": te.y, "pred": pred}, index=te.index))

def passive_retreat_m(slr_ft, slope=0.083):
    """Passive inundation only: horizontal shift = rise / beach slope."""
    return slr_ft * 0.3048 / slope

def power(effect, n_after, n_before=11, sd=4.0, rho=0.3, sims=3000, seed=1):
    """Chance of detecting a step of `effect` m in the annual treated-minus-control series."""
    rng = np.random.default_rng(seed); n = n_before + n_after
    if n_after < 2: return np.nan
    e = rng.normal(0, sd, (sims, n))
    for i in range(1, n):
        e[:, i] = rho*e[:, i-1] + np.sqrt(1-rho**2)*e[:, i]
    e[:, n_before:] += effect
    p = stats.ttest_ind(e[:, n_before:], e[:, :n_before], axis=1, equal_var=False).pvalue
    return float((p < 0.05).mean())

def demo(effect=8.0, seed=7):
    """SIMULATED monthly data with a known injected Phase 1 effect. Not observations of Ventura."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range("1999-01-01", "2024-09-01", freq="MS"); n = len(idx)
    winter = np.isin(idx.month, [12, 1, 2, 3])
    wave = rng.gamma(4, 1, n) * np.where(winter, 2.0, 1.0)
    river = rng.lognormal(0, 1.4, n) * np.where(winter, 6, 0.3)
    common = np.zeros(n)
    for i in range(1, n):
        common[i] = 0.55*common[i-1] - 0.9*(wave[i]-wave.mean()) + 0.08*min(river[i-1], 60) + rng.normal(0, 2)
    ctrl = common + rng.normal(0, 3, n) - 0.3*(idx.year + idx.month/12 - 1999)
    ramp = np.clip((idx - pd.Timestamp("2011-01-01")).days / 365, 0, 1)
    p1 = common + rng.normal(0, 3, n) - 0.3*(idx.year + idx.month/12 - 1999) + effect*np.asarray(ramp)
    z = pd.DataFrame({"surfers_p1": p1, "surfers_p2": ctrl}, index=idx)
    return z, pd.DataFrame({"wave_energy": wave, "river_q": river}, index=idx), effect

def report(z, drivers=None):
    for name in z:
        s, lo, hi = trend(z[name]); r = winter_recovery(z[name])
        print(f"{name:12s} trend {s:+.2f} m/yr [{lo:+.2f},{hi:+.2f}]  median drawdown "
              f"{r.drawdown_m.median():.1f} m  median recovery {r.recovery.median():.2f}  (n={len(r)})")
    if {"surfers_p1", "surfers_p2"} <= set(z):
        b = baci(z.surfers_p1, z.surfers_p2)
        print("BACI Phase 1: " + ", ".join(f"{k}={v:.3g}" for k, v in b.items()))
    if drivers is not None:
        for name in z:
            f = forecast_skill(z[name], drivers)
            print(f"{name:12s} forecast RMSE model {f['rmse_model']:.2f} m vs climatology {f['rmse_climatology']:.2f} m")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--demo", action="store_true")
    ap.add_argument("--shorelines"); ap.add_argument("--zones"); ap.add_argument("--drivers")
    a = ap.parse_args()
    if a.demo:
        z, d, eff = demo(); print(f"*** SIMULATED DATA, injected effect = {eff} m ***"); report(z, d)
    elif a.shorelines and a.zones:
        z = monthly_zones(pd.read_csv(a.shorelines), pd.read_csv(a.zones))
        d = pd.read_csv(a.drivers, parse_dates=["date"]).set_index("date") if a.drivers else None
        report(z, d)
    else:
        ap.error("use --demo, or --shorelines and --zones")
