"""Is this place still open? Merge POI signals from many sources and score them.

1. Deduplicate records that are the same place across sources (fuzzy name + distance).
2. Score "open" from each signal (a recent review, a website check, a closed-permanently flag,
   an old listing) weighted by source reliability and decayed by age.
3. Return a probability the place is operating, with the evidence behind it."""
import math, re, unicodedata
from difflib import SequenceMatcher

STOP = {"the", "cafe", "café", "restaurant", "inc", "llc", "&", "and", "co"}


def norm(name):
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return " ".join(w for w in re.findall(r"[a-z0-9']+", plain) if w not in STOP)


def meters(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h))


def same_place(a, b, max_m=80, min_sim=0.8):
    return meters(a["loc"], b["loc"]) <= max_m and SequenceMatcher(None, norm(a["name"]), norm(b["name"])).ratio() >= min_sim


def dedupe(records):
    clusters = []
    for r in records:
        for c in clusters:
            if any(same_place(r, x) for x in c):
                c.append(r)
                break
        else:
            clusters.append([r])
    return clusters


RELIABILITY = {"owner_site": 0.9, "reviews": 0.7, "gov_license": 0.8, "directory": 0.4, "social": 0.5}
SIGNAL = {"open": 1.0, "closed_permanently": -1.5, "no_activity": -0.3}
HALF_LIFE_DAYS = 120


def open_probability(cluster):
    """Log-odds sum of signals, each weighted by reliability and halved every HALF_LIFE_DAYS."""
    logit, evidence = 0.5, []  # mild prior that listed places exist
    for r in cluster:
        for s in r["signals"]:
            w = RELIABILITY.get(r["source"], 0.3) * 0.5 ** (s["age_days"] / HALF_LIFE_DAYS)
            contrib = 2.5 * SIGNAL[s["kind"]] * w
            logit += contrib
            evidence.append((round(contrib, 2), r["source"], s["kind"], s["age_days"]))
    p = 1 / (1 + math.exp(-logit))
    return p, sorted(evidence, key=lambda e: -abs(e[0]))


def label(p):
    return "operating" if p >= 0.75 else "likely closed" if p <= 0.3 else "uncertain: verify"
