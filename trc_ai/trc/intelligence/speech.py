"""Speech presentation of validated facts and safe sentence-sized prefixes."""
from datetime import datetime
from decimal import Decimal, DivisionByZero, InvalidOperation
import operator
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .components import Market, State

URL = re.compile(r"(?:https?://|www\.)[^\s<>]+", re.I)
SENTENCE = re.compile(r"(?<![\d.])(?:[!?]|\.)(?=\s+\S)")
ENTITY = re.compile(r"\b(?:sensor|binary_sensor|light|switch|person|device_tracker|climate|cover|lock|alarm_control_panel)\.[\w]+\b")
UNITS = {"EUR":"Euro","USD":"US-Dollar","CHF":"Schweizer Franken","GBP":"Britische Pfund",
         "°C":"Grad Celsius","%":"Prozent","kWh":"Kilowattstunden","W":"Watt","g":"Gramm",
         "oz":"Feinunze","troy-ounce":"Feinunze","share":"Aktie","unit":"Einheit"}
WEEKDAYS = ("Montag","Dienstag","Mittwoch","Donnerstag","Freitag","Samstag","Sonntag")
MONTHS = ("Januar","Februar","März","April","Mai","Juni","Juli","August","September","Oktober","November","Dezember")
OPERATIONS = {"+":operator.add, "-":operator.sub, "minus":operator.sub, "plus":operator.add,
              "mal":operator.mul, "*":operator.mul, "×":operator.mul, "/":operator.truediv,
              "geteilt durch":operator.truediv}


def zone(value):
    try:
        return ZoneInfo(value)
    except (ValueError, ZoneInfoNotFoundError):
        return ZoneInfo("Europe/Berlin")


def number(value):
    return f"{value:,.8f}".rstrip("0").rstrip(".").translate(str.maketrans(".,", ",."))


def fast_answer(question, timezone):
    text = " ".join(question.casefold().strip(" .!?").split())
    if text in {"wie spät ist es", "wie viel uhr ist es", "wieviel uhr ist es", "uhrzeit"}:
        now = datetime.now(zone(timezone))
        return f"Es ist {now:%H:%M} Uhr."
    if text in {"welches datum haben wir", "welches datum ist heute", "welcher tag ist heute", "datum", "was ist das datum"}:
        today = datetime.now(zone(timezone))
        return f"Heute ist {WEEKDAYS[today.weekday()]}, der {today.day}. {MONTHS[today.month-1]} {today.year}."
    match = re.fullmatch(r"(?:was ist |wie viel ist |wieviel ist |berechne )?(-?\d{1,9}(?:[,.]\d{1,8})?)\s*(plus|minus|mal|geteilt durch|[+*/×-])\s*(-?\d{1,9}(?:[,.]\d{1,8})?)", text)
    if match:
        left, operation, right = match.groups()
        try:
            value = OPERATIONS[operation](Decimal(left.replace(",", ".")), Decimal(right.replace(",", ".")))
        except (DivisionByZero, InvalidOperation):
            return "Eine Division durch null ist nicht definiert."
        return f"Das Ergebnis ist {number(value)}."


def clean(text):
    text = re.sub(r"<think\b[^>]*>[\s\S]*?(?:</think>|$)", "", text, flags=re.I)
    text = re.sub(r"```[\s\S]*?(?:```|$)", "", text)
    text = re.sub(r"\[([^\]\n]+)\]\([^\n)]*\)", r"\1", text)
    text = re.sub(r"(?m)^\s*\|.*$", "", text)
    text = URL.sub("", text)
    text = ENTITY.sub("", text)
    text = re.sub(r"\[\d+(?:\s*[,;–-]\s*\d+)*\]|<[^>]*>", "", text)
    text = re.sub(r"(?m)^\s*(?:[-+>]\s+|\d+\.\s+)", "", text)
    text = re.sub(r"\s+([.!?,;:])", r"\1", text)
    return " ".join(re.sub(r'[*_`#|~„“]', "", text).split())


def bounded(text, maximum):
    if len(text) <= maximum:
        return text
    prefix = text[:maximum-1]
    return prefix.rsplit(" ", 1)[0].rstrip(",;:") + "…"


def prefix(raw, previous, maximum):
    # Work on raw sentence boundaries, so a chunk ending in a decimal, abbreviation
    # or unfinished Markdown link never escapes before there is more context.
    safe = clean(raw)
    if not safe.startswith(previous):
        return previous
    ends = [match.end() for match in SENTENCE.finditer(safe) if match.end() <= maximum
            and not re.search(r"(?i)\b(?:z\. b|bzw|ca|nr|dr|usw|u\. a|ggf)\.$", safe[:match.end()])]
    return safe[:ends[-1]] if ends and ends[-1] > len(previous) else previous


def facts(body, blocks, question, route):
    items = []
    states = [item for item in blocks if isinstance(item, State)]
    if route == "home" and re.search(r"\b(?:jemand|wer)\b.*\b(?:zu hause|anwesend)\b", question, re.I):
        people = [item for item in states if item.entity.split(".", 1)[0] in {"person","device_tracker"}]
        if any(item.state == "Zu Hause" for item in people):
            return "Ja, es ist jemand zu Hause."
        if people and all(item.state == "Abwesend" for item in people) and len(people) == len(states):
            return "Es ist niemand von den freigegebenen Personen zu Hause."
    if route == "combined":
        internal = body.partition("**Abgerufene Daten**")[0].replace("**Internes Wissen**", "")
        items.append(clean(internal.split("\n\n", 2)[-1]))
    for item in blocks:
        if isinstance(item, Market) and item.price is not None:
            unit = UNITS.get(item.quote.unit, item.quote.unit)
            amount = f"{number(item.price)} {UNITS.get(item.quote.currency, item.quote.currency)}"
            if unit and item.quote.unit != item.quote.currency:
                amount += f" pro {unit}"
            if item.stale:
                note = "Der gespeicherte Wert ist veraltet."
            elif item.quote.quality == "unknown":
                note = "Die Aktualität des Werts ist unbekannt."
            else:
                note = ""
            if item.period:
                if item.change:
                    percent = item.change.percent
                    direction = "gestiegen" if percent > 0 else "gefallen"
                    change = (f"Im verfügbaren Zeitraum ist der Kurs um {number(abs(percent))} Prozent {direction}."
                              if percent else "Im verfügbaren Zeitraum blieb der Kurs gleich.")
                    if item.period_partial:
                        change += " Der Zeitraum ist nur teilweise abgedeckt."
                else:
                    change = "Für den angefragten Zeitraum fehlen vergleichbare Kursdaten."
                items.append(change)
            items.append(f"{clean(item.title)} liegt beim zuletzt gespeicherten Kurs bei {amount}. {note}".strip())
        elif isinstance(item, State):
            title = clean(item.title) or "Das freigegebene Gerät"
            reading = f"{number(item.value)} {UNITS.get(item.unit, item.unit)}".rstrip() if item.value is not None else item.state.lower()
            items.append(f"{title}: {reading}.")
    if items:
        return " ".join(items)
    if route == "knowledge" and body.startswith("Passende Aussagen"):
        return clean(body.partition("\n\n")[2])
    return clean(body)
