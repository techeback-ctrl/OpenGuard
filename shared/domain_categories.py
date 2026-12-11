"""Synthetic six-category catalog; no real browsing history or external feed."""
import csv
from pathlib import Path

from shared.policy import valid_domain

CATEGORIES = frozenset(("education","entertainment","social","games","age_inappropriate","unclassified"))
DEFAULT_BLOCK = frozenset(("social","games","age_inappropriate"))
FIXTURE = Path(__file__).resolve().parents[1]/"fixtures"/"domain_categories.csv"


def normalize(name):
    if not isinstance(name,str) or not name or name!=name.strip():
        raise ValueError("invalid domain")
    if name.endswith("."):
        name = name[:-1]
    try:
        result = name.encode("idna").decode("ascii").lower()
    except UnicodeError as error:
        raise ValueError("invalid IDN") from error
    if not valid_domain(result):
        raise ValueError("invalid domain")
    return result


def matches(name,base,subdomains=True):
    return name==base or (subdomains and name.endswith("."+base))


def load_catalog(path=FIXTURE):
    result = {}
    with Path(path).open(encoding="utf-8",newline="") as stream:
        rows = csv.DictReader(stream)
        if rows.fieldnames!=["domain","category"]:
            raise ValueError("invalid catalog columns")
        for row in rows:
            name = normalize(row["domain"])
            if (set(row)!={"domain","category"} or not name.endswith(".test")
                    or row["category"] not in CATEGORIES or name in result):
                raise ValueError("invalid or duplicate synthetic category")
            result[name] = row["category"]
    if len(result)<200 or set(result.values())!=CATEGORIES:
        raise ValueError("incomplete six-category catalog")
    return result


def classify(name,catalog):
    labels = normalize(name).split(".")
    for index in range(len(labels)-1):
        category = catalog.get(".".join(labels[index:]))
        if category is not None:
            return category
    return "unclassified"
