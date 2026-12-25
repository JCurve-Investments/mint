"""Point-in-time store: write, load and as_of. See SCHEMA.md."""
import hashlib
import pandas as pd

CUT = pd.Timestamp("2025-07-01", tz="UTC")
COLS = ["series_id", "event_time", "release_time_utc", "available_time_utc", "value", "unit", "vintage",
        "kind", "source", "source_url", "stamp_quality", "retrieved_at", "sha256"]
TIMES = ["event_time", "release_time_utc", "available_time_utc", "retrieved_at"]
KINDS = {"actual", "forecast", "text", "flow", "quote"}
STAMPS = {"exact", "scheduled", "day_only", "inferred"}
KEY = ["series_id", "event_time", "vintage", "release_time_utc"]


class LateRow(ValueError):
    pass


def ts(x):
    t = pd.Timestamp(x)
    return t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()


def ny(dates, hhmm):
    """Local New York date(s) plus 'HH:MM' to UTC, daylight saving handled."""
    d = pd.to_datetime(pd.Series(dates).reset_index(drop=True))
    return (d.dt.normalize() + pd.Timedelta(hhmm + ":00")).dt.tz_localize("America/New_York").dt.tz_convert("UTC")


def check(df, cut=CUT):
    """Raise on any breach of the schema."""
    miss = [c for c in COLS if c not in df]
    if miss:
        raise ValueError(f"missing columns {miss}")
    for c in TIMES:
        if not isinstance(df[c].dtype, pd.DatetimeTZDtype) or str(df[c].dt.tz) != "UTC":
            raise ValueError(f"{c} must be UTC time")
        if df[c].isna().any():
            raise ValueError(f"{c} has empty times")
    if (df.available_time_utc < df.release_time_utc).any():
        raise ValueError("available before release")
    if not set(df.kind.unique()) <= KINDS or not set(df.stamp_quality.unique()) <= STAMPS:
        raise ValueError("unknown kind or stamp_quality")
    if df.duplicated(KEY).any():
        raise ValueError("duplicate key")
    if cut is not None and (df[["release_time_utc", "available_time_utc"]] >= cut).any(axis=None):
        raise LateRow(f"rows released from {cut.date()}")
    return df


def make(df, **const):
    """Fill constant columns, set types and column order. available defaults to release."""
    df = df.assign(**const)
    if "available_time_utc" not in df:
        df["available_time_utc"] = df["release_time_utc"]
    if "retrieved_at" not in df:
        df["retrieved_at"] = pd.Timestamp.now(tz="UTC").floor("s")
    for c in TIMES:
        df[c] = pd.to_datetime(df[c], utc=True).astype("datetime64[us, UTC]")
    df["value"] = df["value"].astype(float)
    return df[COLS + [c for c in df if c not in COLS]]


def _split(df, cut, late):
    if late not in ("raise", "drop"):
        raise ValueError("late must be raise or drop")
    if late == "drop" and cut is not None:
        df = df[(df.release_time_utc < cut) & (df.available_time_utc < cut)]
    return check(df, cut)


def write(df, path, cut=CUT, late="raise"):
    df = _split(df, cut, late).sort_values(["series_id", "available_time_utc", "event_time"])
    df.to_parquet(path, index=False)
    return df


def load(path, cut=CUT, late="raise"):
    return _split(pd.read_parquet(path), cut, late).reset_index(drop=True)


def as_of(df, t, series=None, latest_only=True, cut=CUT):
    """Rows known at time t (available_time_utc <= t); newest version of each value unless latest_only=False."""
    t = ts(t)
    if cut is not None and t >= cut:
        raise LateRow(f"as_of asked for {t}, cut is {cut.date()}")
    d = df[df.available_time_utc <= t]
    if series is not None:
        d = d[d.series_id.isin([series] if isinstance(series, str) else series)]
    if latest_only:
        d = (d.sort_values(["available_time_utc", "release_time_utc", "vintage"], kind="stable")
              .drop_duplicates(["series_id", "event_time"], keep="last"))
    if (d.available_time_utc > t).any():
        raise LateRow("late row leaked")
    return d.sort_values(["series_id", "event_time"]).reset_index(drop=True)
