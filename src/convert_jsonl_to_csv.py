import json
import csv
from pathlib import Path

def convert():
    input_path = Path("output/data.jsonl")
    output_path = Path("output/data.csv")

    if not input_path.exists():
        print(f"Error: {input_path} not found.")
        return

    print(f"Reading from {input_path}...")

    data = []
    with open(input_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    data.append(json.loads(line))
                except json.JSONDecodeError as e:
                    print(f"Skipping invalid line: {e}")

    if not data:
        print("No valid data found in jsonl file.")
        return

    # Use keys from the first record as headers
    headers = list(data[0].keys())

    # Ensure specific order if desired, matching ContentRecord
    preferred_order = ["username", "publish_time", "interactions", "reply_count", "type", "url", "content"]
    # Sort headers based on preferred order, keeping others at the end
    headers.sort(key=lambda x: preferred_order.index(x) if x in preferred_order else 999)

    print(f"Writing {len(data)} records to {output_path}...")

    # utf-8-sig for Excel compatibility
    with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(data)

    print("Conversion complete.")

if __name__ == "__main__":
    convert()

