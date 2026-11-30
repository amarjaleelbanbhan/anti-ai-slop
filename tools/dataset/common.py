"""Shared helpers for the dataset tools. Standard library only."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "data" / "schema" / "record.schema.json"
TAXONOMY_PATH = ROOT / "data" / "schema" / "taxonomy.json"


@dataclass
class Issue:
    level: str  # "critical" | "warning"
    code: str
    message: str
    record_id: str | None = None
    line: int | None = None

    def as_dict(self) -> dict[str, Any]:
        return {"level": self.level, "code": self.code, "message": self.message,
                "record_id": self.record_id, "line": self.line}

    def __str__(self) -> str:
        where = f" [{self.record_id}]" if self.record_id else ""
        line = f" (line {self.line})" if self.line else ""
        return f"{self.level.upper()} {self.code}{where}{line}: {self.message}"


@dataclass
class LoadedFile:
    path: Path
    records: list[dict[str, Any]] = field(default_factory=list)
    lines: list[int] = field(default_factory=list)
    issues: list[Issue] = field(default_factory=list)


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def load_jsonl(path: Path) -> LoadedFile:
    """Parse a JSONL file; malformed lines become critical issues, not exceptions."""
    out = LoadedFile(path=path)
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        out.issues.append(Issue("critical", "file_missing", f"{path} does not exist"))
        return out
    except UnicodeDecodeError as exc:
        out.issues.append(Issue("critical", "bad_encoding", f"{path} is not valid UTF-8: {exc}"))
        return out
    for n, raw in enumerate(text.splitlines(), start=1):
        if not raw.strip():
            out.issues.append(Issue("warning", "blank_line", "blank line ignored", line=n))
            continue
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError as exc:
            out.issues.append(Issue("critical", "json_parse", f"invalid JSON: {exc.msg} at col {exc.colno}", line=n))
            continue
        if not isinstance(obj, dict):
            out.issues.append(Issue("critical", "not_object", "line is not a JSON object", line=n))
            continue
        out.records.append(obj)
        out.lines.append(n)
    return out


def write_jsonl(path: Path, records: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False, sort_keys=False) + "\n")


def normalise_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def content_hash(text: str) -> str:
    """Hash of whitespace/case-normalised content. Used for exact-duplicate detection."""
    return hashlib.sha256(normalise_text(text).encode("utf-8")).hexdigest()


def shingles(text: str, n: int = 5) -> set[str]:
    words = re.findall(r"\w+", text.lower())
    if len(words) < n:
        return {" ".join(words)} if words else set()
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def near_duplicate_pairs(records: list[dict[str, Any]], threshold: float = 0.6) -> list[tuple[str, str, float]]:
    """O(n^2) pairwise word-5-gram Jaccard. Fine for the pilot size; revisit above ~5k records."""
    sh = [(r.get("id", f"#{i}"), shingles(str(r.get("content", "")))) for i, r in enumerate(records)]
    pairs = []
    for i in range(len(sh)):
        for j in range(i + 1, len(sh)):
            score = jaccard(sh[i][1], sh[j][1])
            if score >= threshold:
                pairs.append((sh[i][0], sh[j][0], round(score, 3)))
    return pairs


# --- minimal JSON Schema checker (subset used by record.schema.json) -------------------
def _type_ok(value: Any, tname: str) -> bool:
    if tname == "string":
        return isinstance(value, str)
    if tname == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if tname == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if tname == "boolean":
        return isinstance(value, bool)
    if tname == "object":
        return isinstance(value, dict)
    if tname == "array":
        return isinstance(value, list)
    if tname == "null":
        return value is None
    return False


def _enum_has(enum: list[Any], value: Any) -> bool:
    # bool is a subclass of int in Python; keep True != 1 for enum purposes.
    return any(value == e and type(value) is type(e) for e in enum)


def check_schema(value: Any, schema: dict[str, Any], path: str = "$") -> list[str]:
    """Return a list of error strings. Supports: type, enum, const, required, properties,
    patternProperties, additionalProperties(false), pattern, minLength, maxLength, minimum,
    uniqueItems, items. Anything else in the schema is ignored on purpose (documented)."""
    errs: list[str] = []
    if "const" in schema and not (value == schema["const"] and type(value) is type(schema["const"])):
        errs.append(f"{path}: must equal {schema['const']!r}")
    if "enum" in schema and not _enum_has(schema["enum"], value):
        errs.append(f"{path}: {value!r} not in allowed values {schema['enum']}")
    if "type" in schema:
        types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_type_ok(value, t) for t in types):
            errs.append(f"{path}: expected {'/'.join(types)}, got {type(value).__name__}")
            return errs
    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errs.append(f"{path}: shorter than minLength {schema['minLength']}")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            errs.append(f"{path}: longer than maxLength {schema['maxLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errs.append(f"{path}: {value!r} does not match pattern {schema['pattern']}")
    if isinstance(value, int) and not isinstance(value, bool) and "minimum" in schema and value < schema["minimum"]:
        errs.append(f"{path}: below minimum {schema['minimum']}")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        pat_props = schema.get("patternProperties", {})
        for req in schema.get("required", []):
            if req not in value:
                errs.append(f"{path}: missing required field '{req}'")
        for key, sub in value.items():
            matched = False
            if key in props:
                matched = True
                errs += check_schema(sub, props[key], f"{path}.{key}")
            for pat, psub in pat_props.items():
                if re.search(pat, key):
                    matched = True
                    errs += check_schema(sub, psub, f"{path}.{key}")
            if not matched and schema.get("additionalProperties") is False:
                errs.append(f"{path}: unexpected field '{key}'")
    if isinstance(value, list):
        if schema.get("uniqueItems"):
            seen: list[Any] = []
            for item in value:
                if item in seen:
                    errs.append(f"{path}: duplicate item {item!r}")
                seen.append(item)
        if "items" in schema:
            for i, item in enumerate(value):
                errs += check_schema(item, schema["items"], f"{path}[{i}]")
    return errs
