from typing import Literal

from pydantic import BaseModel, ConfigDict


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Claim(Strict):
    id: str
    text: str
    evidence: list[str]
    kind: Literal["fact", "interpretation"]
    certainty: Literal["confirmed", "likely", "unknown"]
    weight: Literal["core", "detail"]
    direction: Literal["caution", "positive", "neutral"]


class ClaimList(Strict):
    claims: list[Claim]


SectionKey = Literal["one_line", "numbers", "announcements", "calendar", "unknowns"]


class Sentence(Strict):
    text: str
    claims: list[str]


class Section(Strict):
    key: SectionKey
    sentences: list[Sentence]


class Text(Strict):
    sections: list[Section]


class PlainSection(Strict):
    key: SectionKey
    sentences: list[str]


class PlainText(Strict):
    sections: list[PlainSection]


Mark = Literal["pass", "fail"]


class Verdict(Strict):
    J1: Mark
    J2: Mark
    J3: Mark
    J4: Mark
    J5: Mark


ENUM_VALUES = {
    "kind": {"fact", "interpretation"},
    "certainty": {"confirmed", "likely", "unknown"},
    "weight": {"core", "detail"},
    "direction": {"caution", "positive", "neutral"},
    "key": {"one_line", "numbers", "announcements", "calendar", "unknowns"},
    "J1": {"pass", "fail"},
    "J2": {"pass", "fail"},
    "J3": {"pass", "fail"},
    "J4": {"pass", "fail"},
    "J5": {"pass", "fail"},
}


def plain_to_text(plain: PlainText) -> Text:
    return Text(sections=[
        Section(key=s.key, sentences=[Sentence(text=t, claims=[]) for t in s.sentences])
        for s in plain.sections
    ])
