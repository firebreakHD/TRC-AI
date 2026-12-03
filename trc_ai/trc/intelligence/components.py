"""Wire types for deterministic, persisted chat components."""
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, FiniteFloat, TypeAdapter, field_validator
from urllib.parse import urlsplit

Short = Annotated[str, Field(min_length=1, max_length=180)]
Period = Literal["1w", "1m", "3m", "1y", "max"]


class Block(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Notice(Block):
    type: Literal["notice"] = "notice"
    text: Annotated[str, Field(min_length=1, max_length=420)]
    level: Literal["info", "warning"] = "info"


class Metric(Block):
    type: Literal["metric"] = "metric"
    title: Short
    value: FiniteFloat
    unit: Annotated[str, Field(max_length=32)] = ""


class Markdown(Block):
    type: Literal["markdown"] = "markdown"
    text: Annotated[str, Field(min_length=1, max_length=12000)]


class Table(Block):
    type: Literal["table"] = "table"
    title: Short
    columns: Annotated[list[Short], Field(min_length=1, max_length=8)]
    rows: Annotated[list[list[str | FiniteFloat | None]], Field(max_length=30)]

    @field_validator("rows")
    @classmethod
    def shape(cls, rows, info):
        if any(len(row) != len(info.data.get("columns", [])) or
               any(isinstance(cell, str) and len(cell) > 300 for cell in row) for row in rows):
            raise ValueError("invalid table row")
        return rows


class State(Block):
    type: Literal["status"] = "status"
    title: Short
    entity: Short
    state: Short
    value: FiniteFloat | None = None
    unit: Annotated[str, Field(max_length=32)] = ""
    observed_at: AwareDatetime | None = None
    tone: Literal["positive", "neutral", "warning"] = "neutral"


class Point(Block):
    value: FiniteFloat
    time: AwareDatetime | None = None
    label: Annotated[str, Field(max_length=72)] = ""


class Chart(Block):
    type: Literal["chart"] = "chart"
    title: Short
    variant: Literal["line", "bar"]
    unit: Annotated[str, Field(max_length=32)] = ""
    points: Annotated[list[Point], Field(min_length=1, max_length=240)]


class Story(Block):
    type: Literal["news"] = "news"
    title: Short
    source: Short
    summary: Annotated[str, Field(max_length=1500)] = ""
    published_at: AwareDatetime | None = None
    observed_at: AwareDatetime
    url: str = Field(default="", max_length=2048)

    @field_validator("url")
    @classmethod
    def valid_url(cls, value):
        return safe_link(value)


class AgendaItem(Block):
    title: Short
    date: Annotated[str, Field(max_length=40)] = ""
    status: Annotated[str, Field(max_length=40)] = ""


class Agenda(Block):
    type: Literal["agenda"] = "agenda"
    title: Short
    variant: Literal["calendar", "tasks"]
    items: Annotated[list[AgendaItem], Field(min_length=1, max_length=12)]


class Series(Block):
    symbol: Annotated[str, Field(pattern=r"^[A-Z0-9._-]{1,24}$")]
    source: Short
    currency: Annotated[str, Field(pattern=r"^[A-Z]{3}$")]
    unit: Annotated[str, Field(min_length=1, max_length=32)]
    quality: Annotated[str, Field(min_length=1, max_length=40)]


class Change(Block):
    absolute: FiniteFloat
    percent: FiniteFloat
    since: AwareDatetime


class Market(Block):
    type: Literal["market"] = "market"
    title: Short
    quote: Series
    price: FiniteFloat
    observed_at: AwareDatetime
    stale: bool
    attribution: Annotated[str, Field(max_length=300)] = ""
    change: Change | None = None
    history: Series | None = None
    period: Period | None = None
    period_partial: bool = False


class History(Block):
    period: Period
    points: Annotated[list[Point], Field(max_length=240)]
    change: Change | None = None
    partial: bool = False
    sampled: bool = False


Component = Annotated[Notice | Metric | Markdown | Table | State | Chart | Story | Agenda | Market,
                      Field(discriminator="type")]
COMPONENTS = TypeAdapter(Annotated[list[Component], Field(max_length=16)])


def safe_link(value):
    if not isinstance(value, str) or any(char.isspace() or ord(char) < 32 for char in value):
        return ""
    try:
        url = urlsplit(value)
        if url.scheme in {"http", "https"} and url.hostname and not url.username and not url.password:
            return value
    except ValueError:
        pass
    return ""
