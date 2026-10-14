from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import csv
import json

ROOT = Path(__file__).resolve().parent.parent
SOURCE_FILE = ROOT / "image_dataset" / "metadata.csv"
OUTPUT_FILE = ROOT / "dashboard" / "data" / "indicators.json"

with SOURCE_FILE.open(encoding="utf-8-sig", newline="") as handle:
    reader = csv.DictReader(handle)
    required = {"image_id", "nutrient", "origin", "validated"}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError("Missing columns in image_dataset/metadata.csv")
    images = list(reader)

identifiers = [row["image_id"].strip() for row in images]
if not all(identifiers) or len(set(identifiers)) != len(identifiers):
    raise ValueError("Missing or repeated image_id")

for row in images:
    row["nutrient"] = row["nutrient"].strip().upper()
    row["origin"] = row["origin"].strip().lower()
    row["validated"] = row["validated"].strip().lower()
    if row["nutrient"] not in {"N", "P", "K", "B"}:
        raise ValueError(f"Invalid nutrient for {row['image_id']}")
    if row["origin"] not in {"real", "synthetic"}:
        raise ValueError(f"Invalid origin for {row['image_id']}")
    if row["validated"] not in {"true", "false"}:
        raise ValueError(f"Invalid validated flag for {row['image_id']}")

by_nutrient = Counter(row["nutrient"] for row in images)
by_origin = Counter(row["origin"] for row in images)

indicators = {
    "updated_at": datetime.now(timezone.utc).isoformat(),
    "image_dataset": {
        "total_images": len(images),
        "real_images": by_origin["real"],
        "synthetic_images": by_origin["synthetic"],
        "validated_images": sum(row["validated"] == "true" for row in images),
        "by_nutrient": {n: by_nutrient[n] for n in ("N", "P", "K", "B")},
    },
}
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
OUTPUT_FILE.write_text(json.dumps(indicators, indent=2), encoding="utf-8")
print("Dashboard indicators generated successfully.")
