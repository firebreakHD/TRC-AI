"""Read comparable market observations and compute changes from stored facts."""
from calendar import monthrange
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from psycopg.rows import dict_row

from .. import storage
from .components import Change, History, Market, Notice, Point, Series, Table

ASSETS = {
    "XAU": ("Gold", "xau"), "XAG": ("Silber", "xag"),
    "BTC": ("Bitcoin", "btc"), "ETH": ("Ethereum", "eth"), "SOL": ("Solana", "sol"),
    "NVDA": ("NVIDIA", "nvda"), "AMD": ("AMD",), "MSFT": ("Microsoft", "msft"),
    "GOOGL": ("Alphabet", "googl"), "IONQ": ("IonQ",), "RGTI": ("RGTI",), "QBTS": ("QBTS",),
    "USD": ("US-Dollar", "dollar", "usd"), "AAPL": ("Apple", "aapl"), "TSLA": ("Tesla", "tsla"),
}
ALIASES = {alias.casefold(): ticker for ticker, labels in ASSETS.items() for alias in (ticker, *labels)}
ALIASES["wechselkurs"] = "USD"
PERIODS = {"1m": 1, "3m": 3, "1y": 12}
PRICE = "(CASE WHEN jsonb_typeof(payload->'price') = 'number' THEN (payload->>'price')::numeric END)"
BASE = f"""area = 'market-prices' AND upper(payload->>'symbol') = %s
  AND {PRICE} BETWEEN 0.000000000001 AND 1000000000000000
  AND (payload->>'currency') ~ '^[A-Z]{{3}}$'
  AND length(payload->>'unit') BETWEEN 1 AND 32
  AND length(payload->>'quality') BETWEEN 1 AND 40"""
SERIES = "source = %s AND payload->>'currency' = %s AND payload->>'unit' = %s AND payload->>'quality' = %s"


def series_args(series):
    return (series.symbol, series.source, series.currency, series.unit, series.quality)


def change(latest, older, older_time):
    delta = latest - older
    return Change(absolute=float(delta), percent=float(delta / older * 100), since=older_time)


def cutoff(anchor, period):
    if period == "max":
        return datetime.min.replace(tzinfo=UTC)
    if period == "1w":
        return anchor - timedelta(days=7)
    year, month = divmod(anchor.year * 12 + anchor.month - 1 - PERIODS[period], 12)
    return anchor.replace(year=year, month=month+1, day=min(anchor.day,monthrange(year,month+1)[1]))


def read_history(series, anchor, period):
    start = cutoff(anchor, period)
    with storage.connect(row_factory=dict_row) as conn:
        earliest = conn.execute(f"""
            SELECT observed_at FROM workflow_records WHERE {BASE} AND {SERIES} AND observed_at <= %s
            ORDER BY observed_at LIMIT 1
        """, (*series_args(series), anchor)).fetchone()
        rows = conn.execute(f"""
            WITH unique_points AS (
                SELECT DISTINCT ON (observed_at) observed_at, {PRICE} AS price
                FROM workflow_records WHERE {BASE} AND {SERIES} AND observed_at BETWEEN %s AND %s
                ORDER BY observed_at, external_id
            ), ranked AS (
                SELECT *, row_number() OVER(ORDER BY observed_at) AS position, count(*) OVER() AS total
                FROM unique_points
            )
            SELECT observed_at, price, total FROM ranked
            WHERE total <= 240 OR position IN (1,total) OR position %% ((total + 237) / 238) = 0
            ORDER BY observed_at LIMIT 240
        """, (*series_args(series), start, anchor)).fetchall()
    delta = change(rows[-1]["price"],rows[0]["price"],rows[0]["observed_at"]) if len(rows) > 1 else None
    return History(period=period, points=[Point(time=row["observed_at"],value=float(row["price"])) for row in rows],
                   change=delta, partial=period != "max" and bool(earliest and earliest["observed_at"] > start),
                   sampled=bool(rows and rows[0]["total"] > len(rows)))


def read_market(symbols, period=None):
    if not symbols:
        return "Für welches Symbol möchtest du den gespeicherten Kurs sehen?", [], []
    cards, missing, sources = [], [], []
    now = datetime.now(UTC)
    with storage.connect(row_factory=dict_row) as conn:
        for symbol in symbols[:4]:
            row = conn.execute(f"""
                SELECT source, observed_at, payload, {PRICE} AS price
                FROM workflow_records WHERE {BASE} AND observed_at <= %s
                ORDER BY observed_at DESC, source, external_id LIMIT 1
            """, (symbol, now)).fetchone()
            if not row:
                missing.append(Notice(text=f"Für {symbol} liegt kein verwertbarer importierter Kurs vor."))
                continue
            data, stamp = row["payload"], row["observed_at"]
            series = Series(symbol=symbol,source=row["source"],currency=data["currency"],
                            unit=data["unit"],quality=data["quality"])
            earlier = conn.execute(f"""
                SELECT observed_at, {PRICE} AS price FROM workflow_records
                WHERE {BASE} AND {SERIES} AND observed_at < %s
                ORDER BY observed_at DESC, external_id LIMIT 1
            """, (*series_args(series),stamp)).fetchone()
            history = series if earlier else None
            if not history:
                # Spot and daily data can come from different feeds. Show the latter separately.
                fallback = conn.execute(f"""
                    SELECT source, payload->>'quality' AS quality
                    FROM workflow_records WHERE {BASE} AND payload->>'currency' = %s
                        AND payload->>'unit' = %s AND payload->>'quality' IN ('daily-close','reference-fx')
                        AND observed_at <= %s
                    GROUP BY source, payload->>'quality'
                    HAVING count(DISTINCT observed_at) >= 2
                    ORDER BY max(observed_at) DESC, source, quality LIMIT 1
                """, (symbol,series.currency,series.unit,stamp)).fetchone()
                if fallback:
                    history = Series(symbol=symbol,currency=series.currency,unit=series.unit,**fallback)
            max_age = timedelta(days=4) if series.quality in {"daily-close","reference-fx"} else timedelta(hours=24)
            stale = data.get("status") == "stale" or now-stamp > max_age
            title = str(data.get("name") or ASSETS.get(symbol,(symbol,))[0])[:180]
            delta = change(row["price"],earlier["price"],earlier["observed_at"]) if earlier else None
            cards.append(Market(title=title,quote=series,price=float(row["price"]),observed_at=stamp,stale=stale,
                                attribution=str(data.get("attribution") or "")[:300],change=delta,history=history))
            sources.append({"title":series.source,"location":stamp.isoformat(),
                            "excerpt":f"{symbol} | {row['price']} {series.currency} | {series.unit} | {series.quality}"})
            if earlier:
                sources.append({"title":series.source,"location":earlier["observed_at"].isoformat(),
                                "excerpt":f"{symbol} | {earlier['price']} {series.currency} | Vergleichsbasis"})
    if period:
        selected = []
        for card in cards:
            facts = read_history(card.history, card.observed_at, period) if card.history else None
            selected.append(card.model_copy(update={"period":period, "change":facts.change if facts else None,
                                                     "period_partial":bool(facts and facts.partial)}))
        cards = selected
    blocks = [*cards,*missing]
    if len(cards) > 1:
        blocks.insert(0,Table(title="Anlagen im Vergleich",columns=["Anlage","Kurs","Währung","Einheit","Δ %","Vergleichsbasis"],
                             rows=[[card.quote.symbol,card.price,card.quote.currency,card.quote.unit,
                                    card.change.percent if card.change else None,
                                    card.change.since.isoformat() if card.change else None] for card in cards]))
    # Keep the existing plain-text contract for external clients and copying.
    text = []
    for card in cards:
        quote = card.quote
        freshness = "veraltet" if card.stale else "letzter verfügbarer Stand"
        summary = (f"{quote.symbol} · {card.price:.12g} {quote.currency} ({quote.unit})\n"
                   f"{card.observed_at.isoformat()} · {freshness} · {quote.source}")
        if card.period and not card.change:
            summary += "\nFür den abgefragten Zeitraum fehlen vergleichbare Kurspunkte."
        if card.period_partial and card.change:
            summary += "\nDer abgefragte Zeitraum ist nur teilweise abgedeckt."
        if card.change:
            summary += f"\nGegenüber {card.change.since.isoformat()}: {card.change.percent:+.2f} %."
        text.append(summary)
    return "\n\n".join(text) or "Für die angefragten Anlagen fehlen Kursdaten.", sources, blocks
