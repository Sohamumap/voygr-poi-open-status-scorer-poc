import json
from poi import norm, same_place, dedupe, open_probability, label

def test_norm():
    assert norm("The Blue Door Café") == norm("Blue Door Cafe") == "blue door"

def test_same_place_needs_distance():
    a = {"name": "Kito Ramen", "loc": [37.7655, -122.424]}
    assert same_place(a, dict(a, loc=[37.76552, -122.42405]))
    assert not same_place(a, dict(a, loc=[37.80, -122.424]))

def test_dedupe_counts():
    assert len(dedupe(json.load(open("data/records.json")))) == 3

def test_recent_closure_beats_old_listing():
    c = [{"source": "directory", "signals": [{"kind": "open", "age_days": 400}]},
         {"source": "reviews", "signals": [{"kind": "closed_permanently", "age_days": 10}]}]
    assert label(open_probability(c)[0]) == "likely closed"

def test_fresh_owner_signal_is_open():
    assert label(open_probability([{"source": "owner_site", "signals": [{"kind": "open", "age_days": 1}]}])[0]) == "operating"
