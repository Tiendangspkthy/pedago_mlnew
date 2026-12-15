"""Convert the APA reference strings of back.REFERENCES to the ACM Transactions style
required by JEDM, e.g.

    BAKER, R. S. AND YACEF, K. 2009. The state of educational data mining in 2009.
    Journal of Educational Data Mining 1, 1, 3-17.

Surnames and "and" are wrapped in <sc>...</sc> (small capitals); pdf and tex
renderers typeset the tag. Every reference must match one of the patterns below.
"""

import re

HEAD = re.compile(r"^(?P<names>.+?) (?:\((?P<ed>Eds?)\.\)\. )?\((?P<year>\d{4})\)\. ")
JOURNAL = re.compile(
    r"^(?P<title>.+?)\. <i>(?P<journal>.+), (?P<vol>\d+)</i>"
    r"(?:\((?P<issue>[^)]+)\))?, (?P<pages>[\d–]+)\.$"
)
CHAPTER = re.compile(
    r"^(?P<title>.+?)\. In (?P<eds>[^<]+?) \(Eds\.\), <i>(?P<book>.+?)</i> "
    r"\(pp\. (?P<pages>[\d–]+)\)\. (?P<pub>.+?)\.$"
)
PROC = re.compile(
    r"^(?P<title>.+?)\. In <i>(?P<venue>.+?)</i> \(pp\. (?P<pages>[\d–]+)\)\."
    r"(?: (?P<pub>.+?)\.)?$"
)
BOOK = re.compile(
    r"^<i>(?P<title>.+?)</i>(?: \((?P<edition>[^)]+)\))?\. (?P<pub>.+?)\.$"
)


def _join(items: list[str], conj: str) -> str:
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} {conj} {items[1]}"
    return ", ".join(items[:-1]) + f", {conj} {items[-1]}"


def authors(names: str) -> str:
    """'Chen, C.-M., Lee, H.-M., &amp; Chen, Y.-H.' -> CHEN, C.-M., LEE, H.-M., AND ..."""
    tokens = names.replace("&amp; ", "").split(", ")
    assert len(tokens) % 2 == 0, names
    people = [f"<sc>{sur}</sc>, {ini}" for sur, ini in zip(tokens[::2], tokens[1::2])]
    return _join(people, "<sc>and</sc>")


def editors(names: str) -> str:
    """'F. Ricci, L. Rokach, &amp; P. B. Kantor' -> F. Ricci, L. Rokach, and P. B. Kantor"""
    return _join(names.replace("&amp; ", "").split(", "), "and")


def acm(ref: str) -> str:
    head = HEAD.match(ref)
    assert head, ref
    who = authors(head["names"].rstrip())
    if head["ed"]:
        who += ", Ed." if head["ed"] == "Ed" else ", Eds."
    rest = ref[head.end() :]
    if m := JOURNAL.match(rest):
        issue = f", {m['issue']}" if m["issue"] else ""
        body = f"{m['title']}. <i>{m['journal']} {m['vol']}</i>{issue}, {m['pages']}."
    elif m := CHAPTER.match(rest):
        body = (
            f"{m['title']}. In <i>{m['book']}</i>, {editors(m['eds'])}, Eds. "
            f"{m['pub']}, {m['pages']}."
        )
    elif m := PROC.match(rest):
        pub = f"{m['pub']}, " if m["pub"] else ""
        body = f"{m['title']}. In <i>{m['venue']}</i>. {pub}{m['pages']}."
    elif m := BOOK.match(rest):
        edition = f", {m['edition'].rstrip('.')}" if m["edition"] else ""
        body = f"<i>{m['title']}</i>{edition}. {m['pub']}."
    else:
        raise AssertionError(f"unrecognised reference: {ref}")
    return f"{who} {head['year']}. {body}"
