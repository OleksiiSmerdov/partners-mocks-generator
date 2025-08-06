# Instructions for Generating Convenient Mocks for Partner Management

## Definitions

### Partner Schema

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Partner",
  "type": "object",
  "properties": {
    "partnerId": {
      "type": "integer",
      "description": "10-digit unique identifier for the partner.",
      "minimum": 1000000000,
      "maximum": 9999999999
    },
    "legalName": {
      "type": "string",
      "description": "Legal name of a German car dealer. Contain a German city name."
    },
    "streetName": {
      "type": "string",
      "description": "Street name from a real address in Germany."
    },
    "streetBuildingIdentification": {
      "type": "string",
      "description": "Building number from a real address in Germany."
    },
    "zipCode": {
      "type": "string",
      "description": "German postal code."
    },
    "city": {
      "type": "string",
      "description": "City extracted from the legalName."
    },
    "roles": {
      "type": "array",
      "description": "List of roles assigned to the partner.",
      "items": {
        "type": "string",
        "enum": [
          "BU",
          "WHS_PARTNER",
          "COOPERATION",
          "AUCTION_HOUSE",
          "SUBMITTER"
        ]
      }
    },
    "borrowerUnitId": {
      "type": "integer",
      "description": "10-digit partnerId of a BU role partner. Present only if this partner is linked to a borrower unit.",
      "optional": true
    }
  },
  "required": [
    "partnerId",
    "legalName",
    "streetName",
    "streetBuildingIdentification",
    "zipCode",
    "city",
    "roles"
  ]
}
```

### Partner Header Schema

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Partner header",
  "type": "object",
  "properties": {
    "partnerId": {
      "type": "integer",
      "description": "10-digit unique identifier for the partner.",
      "minimum": 1000000000,
      "maximum": 9999999999
    },
    "name": {
      "type": "string",
      "description": "Legal name of a German car dealer. Contain a German city name."
    },
    "insolvency": {
      "type": "object",
      "description": "Empty object representing insolvency state."
    },
    "paymentDisruption": {
      "type": "object",
      "description": "Empty object representing payment disruption state."
    },
    "rating": {
      "type": "object",
      "description": "Empty object representing partner rating."
    },
    "contacts": {
      "type": "array",
      "description": "Empty array of partner contacts.",
      "items": {}
    },
    "roles": {
      "type": "array",
      "description": "List of roles assigned to the partner",
      "items": {
        "type": "string",
        "enum": [
          "BU",
          "WHS_PARTNER",
          "COOPERATION",
          "AUCTION_HOUSE",
          "SUBMITTER"
        ]
      }
    },
    "borrowerUnitId": {
      "type": "integer",
      "description": "10-digit partnerId of a BU role partner. Present only if this partner is linked to a borrower unit.",
      "optional": true
    }
  },
  "required": [
    "partnerId",
    "name",
    "insolvency",
    "paymentDisruption",
    "rating",
    "contacts",
    "roles"
  ]
}
```

### Borrower Unit Schema

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "BorrowerUnit",
  "type": "object",
  "properties": {
    "borrowerUnitId": {
      "type": "integer",
      "description": "10-digit partnerId of a BU role partner.",
      "minimum": 1000000000,
      "maximum": 9999999999
    },
    "name": {
      "type": "string",
      "description": "Legal name of a German car dealer. Contain a German city name."
    },
    "currentLimit": {
      "type": "number",
      "description": "Current financial limit; value from 100000 to 1000000"
    },
    "totalLimit": {
      "type": "number",
      "description": "Total financial limit; value from 100000 to 1000000"
    },
    "pcl": {
      "type": "number",
      "description": "Pre classified limit (PCL); value from 100000 to 1000000"
    }
  },
  "required": [
    "borrowerUnitId",
    "name",
    "currentLimit",
    "totalLimit",
    "pcl"
  ]
}
```

## CSV file format

| Column Name        | Data Type    | Mandatory | Description                                        |
|--------------------|--------------|-----------|----------------------------------------------------|
| id                 | varchar(128) | true      | A unique identifier for each record.               |
| method             | varchar(8)   | true      | HTTP request method.                               |
| path               | varchar(256) | true      | The path as a part of request url.                 |
| request_body       | text         |           | Request body in JSON.                              |
| request_headers    | text         |           | Request headers in JSON.                           |
| status_code        | integer      | true      | HTTP response status code.                         |
| response_body      | text         |           | Response body in JSON.                             |
| response_headers   | text         |           | Response headers in JSON.                          |
| match_request_body | boolean      |           | Identifies how the request body must be processed. |
| mock_order         | integer      |           | The order of the mock.                             |
| delay              | integer      |           | The delay of the response.                         |
| last_accessed_at   | timestamp    |           | The last time the mock was accessed.               |

## Generation Rules

- Partners should have different roles:
    - The `BU` role cannot be combined with any other roles.
    - The `SUBMITTER` role cannot be assigned separately. It must always be combined with another role (`WHS_PARTNER`, `
      COOPERATION`, or `AUCTION_HOUSE`).
    - The `WHS_PARTNER`, `COOPERATION`, and `AUCTION_HOUSE` roles can be assigned separately or in combination with
      the `SUBMITTER` role.
- Partners with the `WHS_PARTNER` role could be in the borrower unit. Add the borrowerUnitId property to those partners.
- The `partnerId` and `borrowerUnitId` fields are 10-digit numbers.
- The `borrowerUnitId` is the `partnerId` of a partner with the `BU` role.
- The `legalName` field contains the name of a car dealer in Germany and must include a city.
- Address fields should resemble real addresses in Germany.
- The `city` field should use the city from the `legalName` field.
- The `insolvency`, `paymentDisruption` and `rating` fields are empty objects.
- The `contacts` field is an empty array.
- The `currentLimit`, `totalLimit` and `pcl` fields should contain numbers between 100,000 and 1,000,000.

## Purposes

Generate a Python script `generator.py` that will do the following:

- Generate a list of {N} partners. {N} should be 50 by default.
- Sort the list by `partnerId`, in descending order.
- Split the sorted list by size: [15, 30, 50], if the size less than or equal to {N}. Save each part as a separate file
  for each size. Name the files `partners-size-{size}-page-{partIndex}.json`.
- Filter the partners from the sorted list by `role` and save them separately into `partners-role-{role}.json`.
- Filter the partners from the sorted list by `borrowerUnitId` and save them separately into
  `borrower-unit-{borrowerUnitId}-participants.json`. Remove the `borrowerUnitId` field from the partner records. If
  borrower unit have no participants, the file with an empty array must be generated.
- For each partner from the sorted list, generate an appropriate PartnerHeader record and save it in the
  `partner-{partnerId}-header.json`.
- For each borrower unit from the sorted list, generate an appropriate BorrowerUnit record and save it in the
  `borrower-unit-{borrowerUnitId}.json`.
- All files should be generated in the `dist` directory and encoded in `UTF-8`.
- Each script execution should overwrite the `dist` directory.

Generate a Python script `migration.py` that will do the following:

- For each `*.json` file from `dist` directory generate a `*.csv` file with same name. Deliminator is a comma.
- The columns in `csv` files must be in the same format, described above.
- The rules for each column of `csv` records separated by files:
    - The `partners-size-{size}-page-{partIndex}.json` file:
        - `id`: partners-size-{size}-page-{pageIndex}
        - `method`: POST
        - `path`: /partner_management/third_parties/search
        - `request_body`: {"page":{pageIndex},"size":{size},"sort":"partnerId,desc"}
        - `status_code`: 200
        - `response_body`: JSON file content
        - `response_headers`: {"x-total-count":{size}}
        - `match_request_body`: true
        - `mock_order`: 0
        - `delay`: 0
    - The `partners-role-{role}.json` file:
        - `id`: partners-role-{role}
        - `method`: POST
        - `path`: /partner_management/third_parties/search
        - `request_body`: {"roles":[{role}],"page":0,"size":50,"sort":"partnerId,desc"}
        - `status_code`: 200
        - `response_body`: JSON file content
        - `response_headers`: {"x-total-count":{size}}
        - `match_request_body`: true
        - `mock_order`: 0
        - `delay`: 0
    - The `partner-{partnerId}-header.json` file:
        - `id`: partner-{partnerId}-header
        - `method`: GET
        - `path`: /partner_management/third_parties/{partnerId}/header
        - `status_code`: 200
        - `response_body`: JSON file content
        - `match_request_body`: false
        - `mock_order`: 0
        - `delay`: 0
    - The `borrower-unit-{borrowerUnitId}.json` file:
        - `id`: borrower-unit-{borrowerUnitId}
        - `method`: GET
        - `path`: /partner_management/borrower_units/{borrowerUnitId}
        - `status_code`: 200
        - `response_body`: JSON file content
        - `match_request_body`: false
        - `mock_order`: 0
        - `delay`: 0
    - The `borrower-unit-{borrowerUnitId}-participants.json` file:
        - `id`: borrower-unit-{borrowerUnitId}-participants
        - `method`: GET
        - `path`: /partner_management/borrower_units/{borrowerUnitId}/participants
        - `status_code`: 200
        - `response_body`: JSON file content
        - `match_request_body`: false
        - `mock_order`: 0
        - `delay`: 0
- Concatenate all generated `csv` files into one `partner-management.migration.csv`
