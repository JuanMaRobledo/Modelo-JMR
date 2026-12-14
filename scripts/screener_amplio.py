"""Amplía el S&P 1500 con un símbolo por emisor adicional de bolsas de EE. UU."""
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory


def expand(core, listing):
    rows = [dict(zip(listing["fields"], row)) for row in listing["data"]]
    symbols = {c["ticker"] for c in core}
    seen = {r["cik"] for r in rows if r["ticker"] in symbols}
    extra = []
    for r in rows:
        ticker = r["ticker"]
        if r["exchange"] not in {"NYSE", "Nasdaq", "NYSE American", "CBOE"}:
            continue
        if r["cik"] in seen or not re.fullmatch("[A-Z]{1,5}", ticker or ""):
            continue
        if re.search(r"\b(ETF|WARRANTS?|UNITS?|PREFERRED)\b", r["name"], re.I):
            continue
        seen.add(r["cik"])
        extra.append(dict(ticker=ticker, name=r["name"]))
    return extra


def main():
    import requests
    from jmr_valuation.screener.data import CachedSecEdgarClient, load_universe
    from jmr_valuation.screener.runner import run_screen, write_json
    from jmr_valuation.screener.scoring import TIERS

    client = CachedSecEdgarClient(max_age_days=3)
    core = load_universe("sp1500")
    response = requests.get("https://www.sec.gov/files/company_tickers_exchange.json",
                            headers={"User-Agent": client.user_agent}, timeout=45)
    response.raise_for_status()
    extra = expand(core, response.json())
    if len(core) < 1400 or not extra:
        raise RuntimeError("Listados incompletos")
    results = []
    # Acotar el espacio de companyfacts en el runner. Conservar solo la caché del índice.
    for start in range(0, len(extra), 250):
        with TemporaryDirectory() as tmp:
            batch = run_screen(extra[start:start+250], client=CachedSecEdgarClient(cache_dir=tmp))
            for row in batch:
                row.series = None
            results.extend(batch)
            print(f"{len(results)}/{len(extra)} adicionales", flush=True)
    base = run_screen(core, client=client)
    if sum(bool(r.valuation) for r in base) < len(core)*.5 or not any(r.valuation for r in results):
        raise RuntimeError("Cobertura insuficiente de precios o fundamentales")
    results.extend(base)
    order = {label:i for i, (_, label) in enumerate(TIERS)}
    results.sort(key=lambda r: (order.get(r.tier, 99), -(r.score or 0), r.ticker))
    path = Path("docs/screener/resultados.json")
    previous = json.loads(path.read_text())
    prior = sum(bool(r.get("valuation")) for r in previous["results"] if r.get("region") != "Europa")
    if sum(bool(r.valuation) for r in results) < .8 * prior:
        raise RuntimeError("La cobertura cayó más del 20 %")
    write_json(results, path, f"S&P 1500 + {len(extra)} emisores adicionales de bolsas de EE. UU.")


if __name__ == "__main__":
    main()
