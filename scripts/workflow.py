"""Prepare comment-pair prompts and check saved JSON responses (Python 3.9+)."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

PROMPT_FILE = Path(__file__).with_name("prompt.md")
STANCES = {"agree", "rebut", "nuanced", "no_stance", "unclear"}
TRANSITIONS = {"emergence", "continuation", "transformation",
               "no_clear_transition", "attenuation"}
TRANSITIONS_BY_CD = {
    (True, True): {"no_clear_transition"},
    (True, False): {"emergence"},
    (False, True): {"attenuation"},
    (False, False): {"continuation", "transformation", "no_clear_transition"},
}
JUDGMENT_FIELDS = ("parent_cd", "reply_cd", "stance", "cd_relation")
CD_CODES = {f"CD{number:02d}" for number in range(1, 11)}
COLUMNS = ["id", "parent", "reply", "parent_cd", "reply_cd",
           "stance", "cd_relation", "status", "note"]


def read_pairs(path):
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = {"id", "parent", "reply"} - set(reader.fieldnames or [])
        if missing:
            raise ValueError("Missing input columns: " + ", ".join(sorted(missing)))
        for line, row in enumerate(reader, 2):
            key = (row["id"] or "").strip()
            if not key or key in seen:
                raise ValueError(f"Empty or duplicate id at record {line}: {key!r}")
            seen.add(key)
            row["id"] = key
            yield row


def number_units(text, prefix):
    # Keep the original wording inside every unit, including punctuation.
    parts = re.split(r"\[linebreak\]|\r?\n|(?<=[.!?;])\s+|(?<=[\u3002\uff01\uff1f\uff1b])",
                     text or "")
    units = (p.strip() for p in parts if p.strip())
    return {f"{prefix}{i}": value for i, value in enumerate(units, 1)}


def validate_evidence(items, units):
    if not isinstance(items, list):
        raise ValueError("Evidence must be a list.")
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Each evidence item must contain unit_id and quote.")
        unit_id, quote = item.get("unit_id"), item.get("quote")
        if not isinstance(unit_id, str) or unit_id not in units:
            raise ValueError(f"Unknown evidence unit: {unit_id!r}")
        if not isinstance(quote, str) or not quote.strip() or quote not in units[unit_id]:
            raise ValueError(f"Quote not found in {unit_id}.")


def validate_cd(value, field):
    if isinstance(value, str):
        if value == "NONE":
            return value
        codes = value.split("|")
        if codes == sorted(set(codes)) and set(codes) <= CD_CODES:
            return value
    raise ValueError(f"Invalid {field}: {value!r}")


def check_response(path, sample):
    key = sample["id"]
    parent, reply = sample["parent_units"], sample["reply_units"]
    row = dict(parent_cd="", reply_cd="", stance="", cd_relation="", status="pending", note="")
    if not parent or not reply:
        row.update(status="needs_review", note="Empty parent or reply.")
    else:
        try:
            if not path.is_file():
                return row
            out = json.loads(path.read_text(encoding="utf-8-sig"))
            if not isinstance(out, dict) or out.get("id") != key:
                raise ValueError("Response id does not match input.")
            parent_cd = validate_cd(out["parent_cd"], "parent_cd")
            reply_cd = validate_cd(out["reply_cd"], "reply_cd")
            stance, relation = out["stance"], out["cd_relation"]
            if stance not in STANCES or relation not in TRANSITIONS:
                raise ValueError("Unknown stance or cd_relation.")
            allowed = TRANSITIONS_BY_CD[parent_cd == "NONE", reply_cd == "NONE"]
            if relation not in allowed:
                raise ValueError("cd_relation conflicts with parent_cd or reply_cd.")
            for field, units in (("parent_evidence", parent), ("reply_evidence", reply)):
                validate_evidence(out[field], units)
            reason = out["reason"]
            if not isinstance(reason, str) or not reason.strip():
                raise ValueError("Missing reason.")
            # Older verified answers do not include review_notes.
            review_notes = out.get("review_notes", {})
            if not isinstance(review_notes, dict) or any(
                field not in JUDGMENT_FIELDS or not isinstance(detail, str) or not detail.strip()
                for field, detail in review_notes.items()
            ):
                raise ValueError("review_notes must map judgment fields to nonempty explanations.")
            note = "\n".join([reason] + [
                f"{field}: {review_notes[field]}" for field in JUDGMENT_FIELDS if field in review_notes
            ])
            review = (bool(review_notes) or stance == "unclear"
                      or not out["parent_evidence"] or not out["reply_evidence"])
            row.update(parent_cd=parent_cd, reply_cd=reply_cd,
                       stance=stance, cd_relation=relation, note=note,
                       status="needs_review" if review else "quotes_verified")
        except (KeyError, OSError, ValueError, TypeError) as exc:
            row.update(status="validation_failed", note=str(exc))
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["prepare", "check"])
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("folder", nargs="?", type=Path, default=Path("cad_run"))
    args = parser.parse_args()
    pairs = list(read_pairs(args.input_csv))
    template = PROMPT_FILE.read_text(encoding="utf-8-sig")
    args.folder.mkdir(parents=True, exist_ok=True)
    results = []
    for pair in pairs:
        sample = {"id": pair["id"], "parent_units": number_units(pair["parent"], "P"),
                  "reply_units": number_units(pair["reply"], "C")}
        prompt = template + "\n" + json.dumps(sample, indent=2, ensure_ascii=False)
        token = hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:16]
        response = args.folder / (token + ".json")
        if args.mode == "prepare":
            (args.folder / (token + ".prompt.md")).write_text(prompt, encoding="utf-8")
            print(f"{sample['id']} -> {response.name}")
        else:
            results.append(dict(id=pair["id"], parent=pair["parent"], reply=pair["reply"],
                                **check_response(response, sample)))
    if args.mode == "prepare":
        print(f"Prepared {len(pairs)} prompts in {args.folder}")
    else:
        target = args.folder / "result.csv"
        with target.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows(results)
        print(f"Checked {len(results)} records. Results: {target}")


if __name__ == "__main__":
    main()
