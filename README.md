# Place open-status scoring from merged POI sources

**An independent proof of concept for Voygr, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Voygr. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Voygr provides fresh, verified place data (businesses and points of interest) for maps, AI agents and apps that need to know what exists and what's open.

## The problem I think you face

The same café shows up three times across a directory, a review site and its own website, with slightly different names and coordinates. One listing is three years old and says open, a review from last month says closed for good, and a licence record shows no activity. AI agents that recommend or book places need one answer per place, with how sure it is, not three conflicting records.

## What this proof of concept does

- Normalises names (drops words like 'the' and 'cafe', accents and punctuation) and merges records within 80 m whose names are at least 80% similar.
- Weighs each signal by source reliability, so an owner's website counts more than an old directory listing.
- Halves a signal's weight every 120 days, so fresh evidence wins over stale evidence.
- Returns a probability that the place is operating, a label (operating, uncertain, likely closed) and the evidence behind it.

## How it works

```mermaid
flowchart TD
    R[POI records from many sources] --> N[Normalise names]
    N --> D{Within 80 m and name similarity >= 0.8?}
    D -->|yes| M[Merge into one place]
    D -->|no| NP[New place]
    M --> S[For each signal: source reliability x age decay]
    NP --> S
    S --> L[Sum log-odds: open +, closed -, no activity -]
    L --> P[P open]
    P --> C{P >= 0.75?}
    C -->|yes| O[Operating]
    C -->|no| X{P <= 0.3?}
    X -->|yes| CL[Likely closed]
    X -->|no| V[Uncertain: send to verification]
```

## Architecture

```mermaid
flowchart LR
    SRC1[Directories] --> ING[Ingest]
    SRC2[Reviews] --> ING
    SRC3[Owner sites + licences] --> ING
    ING --> DED[poi.dedupe]
    DED --> SC[poi.open_probability]
    SC --> API[Place API for agents and apps]
    SC --> VQ[Verification queue]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (5 passed)
```

## Demo output

```text
8 records -> 3 places

Blue Door Café           3 sources  P(open) = 1.00  -> operating
      +2.22  owner_site: open, 2 days old
      +1.69  reviews: open, 6 days old
Marlow & Sons Hardware   3 sources  P(open) = 0.13  -> likely closed
      -2.02  reviews: closed_permanently, 45 days old
      -0.50  gov_license: no_activity, 30 days old
Kito Ramen               2 sources  P(open) = 0.61  -> uncertain: verify
      -0.12  social: no_activity, 200 days old
      +0.06  directory: open, 500 days old
```

## What's in the repo

| File | What it does |
|---|---|
| `poi.py` | Name normalising, geo-fuzzy dedupe and open-status scoring |
| `data/records.json` | Eight mock records for three places |
| `demo.py` | Merges and scores the places with their top evidence |
| `tests/` | Tests for matching, dedupe and scoring |

## What I inferred, and the limits

I inferred this from Voygr's public description of verified place data. I don't know your sources or their reliability; the weights and half-life are hand-set for the demo, and the pairwise merge would need spatial indexing at scale.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
