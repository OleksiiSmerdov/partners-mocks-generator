import os
import json
import shutil
import random
from faker import Faker
from collections import defaultdict

faker = Faker("de_DE")
random.seed(42)

# Constants
OUTPUT_DIR = "dist"
DEFAULT_NUM_PARTNERS = 50
PARTITION_SIZES = [15, 30, 50]
ROLES = ['BU', 'WHS_PARTNER', 'COOPERATION', 'AUCTION_HOUSE', 'SUBMITTER']

# Clean and recreate dist/
if os.path.exists(OUTPUT_DIR):
    shutil.rmtree(OUTPUT_DIR)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Helpers
def generate_unique_id(existing_ids):
    while True:
        id_ = random.randint(10**9, 10**10 - 1)
        if id_ not in existing_ids:
            existing_ids.add(id_)
            return id_

def assign_roles():
    base_roles = ['WHS_PARTNER', 'COOPERATION', 'AUCTION_HOUSE']
    r = random.random()
    if r < 0.2:
        return ['BU']
    elif r < 0.5:
        role = random.choice(base_roles)
        return [role, 'SUBMITTER']
    else:
        role = random.choice(base_roles)
        return [role]



def generate_legal_name_and_city():
    city = faker.city()
    name = f"{faker.company()} {city}"
    return name, city

def save_json(data, filename):
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# Main generation
def generate_partners(n=DEFAULT_NUM_PARTNERS):
    partner_ids = set()
    partners = []
    borrower_units = {}
    borrower_unit_participants = defaultdict(list)

    for _ in range(n):
        partner_id = generate_unique_id(partner_ids)
        roles = assign_roles()
        legal_name, city = generate_legal_name_and_city()

        partner = {
            "partnerId": partner_id,
            "legalName": legal_name,
            "streetName": faker.street_name(),
            "streetBuildingIdentification": faker.building_number(),
            "zipCode": faker.postcode(),
            "city": city,
            "roles": roles
        }

        if 'BU' in roles:
            borrower_units[partner_id] = {
                "borrowerUnitId": partner_id,
                "name": legal_name,
                "currentLimit": random.randint(100000, 1000000),
                "totalLimit": random.randint(100000, 1000000),
                "pcl": random.randint(100000, 1000000)
            }

        if 'WHS_PARTNER' in roles and borrower_units:
            borrower_unit_id = random.choice(list(borrower_units.keys()))
            partner["borrowerUnitId"] = borrower_unit_id
            borrower_unit_participants[borrower_unit_id].append(dict(partner))

        partners.append(partner)

    return partners, borrower_units, borrower_unit_participants

def main():
    partners, borrower_units, borrower_unit_participants = generate_partners()

    # Sort partners
    partners_sorted = sorted(partners, key=lambda x: x["partnerId"], reverse=True)

    # Partition and save by size
    for size in PARTITION_SIZES:
        if size <= len(partners_sorted):
            for i in range(0, len(partners_sorted), size):
                part = partners_sorted[i:i+size]
                filename = f"partners-size-{size}-page-{i//size}.json"
                save_json(part, filename)

    # Filter by role
    for role in ROLES:
        filtered = [p for p in partners_sorted if role in p['roles']]
        save_json(filtered, f"partners-role-{role}.json")

    # Save participant files for all borrower units (even empty)
    for bu_id in borrower_units:
        participants = borrower_unit_participants.get(bu_id, [])
        cleaned = []
        for p in participants:
            cleaned_p = dict(p)
            cleaned_p.pop("borrowerUnitId", None)
            cleaned.append(cleaned_p)
        save_json(cleaned, f"borrower-unit-{bu_id}-participants.json")

    # Partner headers
    for p in partners_sorted:
        header = {
            "partnerId": p["partnerId"],
            "name": p["legalName"],
            "insolvency": {},
            "paymentDisruption": {},
            "rating": {},
            "contacts": [],
            "roles": p["roles"]
        }
        if "borrowerUnitId" in p:
            header["borrowerUnitId"] = p["borrowerUnitId"]
        save_json(header, f"partner-{p['partnerId']}-header.json")

    # Borrower units
    for bu in borrower_units.values():
        save_json(bu, f"borrower-unit-{bu['borrowerUnitId']}.json")

if __name__ == "__main__":
    main()
