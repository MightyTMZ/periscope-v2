import asyncio

import pytest
from fastapi.testclient import TestClient

from app import pipeline, store
from app.sources import FetchError, _require_public, is_first_party, normalize_url, parse_html, quote_in_text, source_key


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB_PATH", tmp_path / "t.db")
    monkeypatch.setattr(store, "_live", {})


PAGE = "Our plans start at $29 per month. We’re built for teams — not individuals. Contact sales today."


@pytest.mark.parametrize("quote,ok", [
    ("plans start at $29 per month", True),
    ("We're built for teams - not individuals", True),
    ("Our plans start ... Contact sales today", True),
    ("Contact sales today ... Our plans start", False),
    ("plans start at $39 per month", False),
    ("$29", False),
    ("", False),
])
def test_quotes(quote, ok):
    assert quote_in_text(quote, PAGE) is ok


def test_quote_spanning_tags():
    page = parse_html("https://a.com", "<p>Now <b>$29</b>/month, billed yearly</p><script>x</script>")
    assert quote_in_text("Now $29/month, billed yearly", page.text)
    assert "x" not in page.text.split()


@pytest.mark.parametrize("url", ["http://127.0.0.1/", "http://169.254.169.254/x", "http://[::1]/", "file:///etc/passwd", "http://10.0.0.1"])
def test_private_addresses_refused(url):
    with pytest.raises(FetchError):
        asyncio.run(_require_public(url))


def test_urls():
    assert normalize_url("example.com") == "https://example.com"
    for bad in ("", "nope", "javascript://x.y"):
        with pytest.raises(ValueError):
            normalize_url(bad)
    assert source_key("https://www.a.com/x/") == source_key("http://a.com/x#y")
    assert is_first_party("https://docs.a.com", "https://a.com") and not is_first_party("https://nota.com", "https://a.com")


def make_inv():
    inv = pipeline.new_investigation("t", "https://a.com", "", "", "quick")
    inv["plan"] = {"target_name": "A", "founder_profile": "", "founder_assumptions": [], "hypotheses": []}
    s1 = pipeline.add_source(inv, "https://a.com/x", "X", True)
    s2 = pipeline.add_source(inv, "https://b.com", "B", False)
    pipeline.add_observation(inv, s1["id"], "one", "quote one here", "Strong", "", False, True, "r")
    pipeline.add_observation(inv, s2["id"], "two", "", "Weak", "", False, False, "r")
    return inv


def test_evidence_rules(monkeypatch):
    inv = make_inv()

    def cand(ids):
        return dict(type="Discovery", headline="h", summary="s", basis="inferred", observation_ids=ids,
                    reasoning="", why_it_matters="", next_question="")

    def verdict(i, v):
        return dict(insight_id=i, verdict=v, headline="h2", summary="s", confidence="high", best_alternative="",
                    would_change_our_mind="", counter_observation_ids=["O99"])

    async def fake(client, inv, model, system, prompt, schema, **kw):
        if schema is pipeline.Candidates:
            # invented id only / unchecked only / valid / valid
            return schema(insights=[cand(["O99"]), cand(["O2"]), cand(["O1", "O99"]), cand(["O1", "O2"])])
        return schema(verdicts=[verdict("I1", "narrowed"), verdict("I2", "rejected")])

    monkeypatch.setattr(pipeline, "ask", fake)

    async def go():
        await pipeline.challenge(None, inv, await pipeline.connect(None, inv))
    asyncio.run(go())
    assert [i["observation_ids"] for i in inv["insights"]] == [["O1"]]
    assert inv["insights"][0]["confidence"] == "medium"  # single domain inference is capped
    assert inv["insights"][0]["counter_observation_ids"] == []
    assert len(inv["rejected"]) == 1


def test_api(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "x")

    async def fake_run(inv):
        inv["status"] = "done"
        store.save(inv)
    monkeypatch.setattr(pipeline, "run", fake_run)
    from app.server import app
    with TestClient(app, base_url="http://localhost") as c:
        assert c.get("/icon.svg").status_code == 200
        assert c.post("/api/investigations", json={"target": "nope"}).status_code == 400
        assert c.post("/api/investigations", json={"target": "a.com"}, headers={"origin": "https://evil.com"}).status_code == 403
        inv_id = c.post("/api/investigations", json={"target": "a.com"}).json()["id"]
        assert c.get(f"/api/investigations/{inv_id}").json()["target"] == "https://a.com"
        assert c.get("/api/investigations").json()[0]["name"] == "a.com"
        assert c.get("/api/investigations", headers={"host": "evil.com"}).status_code == 400
        assert c.get("/api/investigations/zzz").status_code == 404
