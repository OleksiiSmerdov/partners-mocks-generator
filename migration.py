import os
import json
import csv
import re

DIST_DIR = "dist"
FINAL_CSV = "partner-management.migration.csv"

CSV_COLUMNS = [
    "id", "method", "path", "request_body", "request_headers",
    "status_code", "response_body", "response_headers",
    "match_request_body", "mock_order", "delay", "last_accessed_at"
]


def read_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_csv(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def generate_row(row_data):
    base = {
        "request_headers": "",
        "last_accessed_at": "",
        "mock_order": 0,
        "delay": 0
    }
    base.update(row_data)
    return base


def process_files():
    all_rows = []
    for filename in os.listdir(DIST_DIR):
        if not filename.endswith(".json"):
            continue

        json_path = os.path.join(DIST_DIR, filename)
        csv_path = os.path.join(DIST_DIR, filename.replace(".json", ".csv"))
        data = read_json(json_path)

        row = None

        # Match file types
        if m := re.match(r"partners-size-(\d+)-page-(\d+)\.json", filename):
            size, page = map(int, m.groups())
            row = generate_row({
                "id": f"partners-size-{size}-page-{page}",
                "method": "POST",
                "path": "/partner_management/third_parties/search",
                "request_body": json.dumps({
                    "page": page,
                    "size": size,
                    "sort": "partnerId,desc"
                }),
                "status_code": 200,
                "response_body": json.dumps(data, ensure_ascii=False),
                "response_headers": json.dumps({"x-total-count": size}),
                "match_request_body": 'true'
            })

        elif m := re.match(r"partners-role-([A-Z_]+)\.json", filename):
            role = m.group(1)
            count = len(data)
            row = generate_row({
                "id": f"partners-role-{role}",
                "method": "POST",
                "path": "/partner_management/third_parties/search",
                "request_body": json.dumps({
                    "roles": [role],
                    "page": 0,
                    "size": 50,
                    "sort": "partnerId,desc"
                }),
                "status_code": 200,
                "response_body": json.dumps(data, ensure_ascii=False),
                "response_headers": json.dumps({"x-total-count": count}),
                "match_request_body": 'true'
            })

        elif m := re.match(r"partner-(\d+)-header\.json", filename):
            partner_id = m.group(1)
            row = generate_row({
                "id": f"partner-{partner_id}-header",
                "method": "GET",
                "path": f"/partner_management/third_parties/{partner_id}/header",
                "request_body": "",
                "status_code": 200,
                "response_body": json.dumps(data, ensure_ascii=False),
                "response_headers": "",
                "match_request_body": 'false'
            })

        elif m := re.match(r"borrower-unit-(\d+)\.json", filename):
            bu_id = m.group(1)
            row = generate_row({
                "id": f"borrower-unit-{bu_id}",
                "method": "GET",
                "path": f"/partner_management/borrower_units/{bu_id}",
                "request_body": "",
                "status_code": 200,
                "response_body": json.dumps(data, ensure_ascii=False),
                "response_headers": "",
                "match_request_body": 'false'
            })

        elif m := re.match(r"borrower-unit-(\d+)-participants\.json", filename):
            bu_id = m.group(1)
            row = generate_row({
                "id": f"borrower-unit-{bu_id}-participants",
                "method": "GET",
                "path": f"/partner_management/borrower_units/{bu_id}/participants",
                "request_body": "",
                "status_code": 200,
                "response_body": json.dumps(data, ensure_ascii=False),
                "response_headers": "",
                "match_request_body": 'false'
            })

        # Write individual CSV if matched
        if row:
            write_csv(csv_path, [row])
            all_rows.append(row)

    # Write combined migration file
    write_csv(FINAL_CSV, all_rows)


if __name__ == "__main__":
    process_files()
