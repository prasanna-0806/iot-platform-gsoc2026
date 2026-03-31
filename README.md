# Minimal IoT Cloud Platform — Telemetry Ingestion Engine

> **GSoC 2026 micro-prototype** for the [Catrobat](https://catrobat.org) *Minimal Open-Source IoT Cloud Platform* project.

This prototype implements the **core ingestion engine** of a minimal IoT cloud platform. It demonstrates:

- Secure per-device **API key authentication** via a custom HTTP header.
- Strict **Pydantic payload validation** for a realistic, complex sensor schema.
- **Persistent storage** of telemetry data in SQLite with a normalised schema.
- Clean separation of concerns across `main.py`, `models.py`, and `database.py`.

---

## Project Structure

```
iot-platform/
├── main.py          # FastAPI app, routes, and auth logic
├── models.py        # Pydantic schemas (request + response)
├── database.py      # SQLite setup, queries, and seed data
├── requirements.txt
└── README.md
```

---

## Setup & Installation

### 1. Prerequisites

- Python 3.10 or higher
- `pip`

### 2. Create and activate a virtual environment

```bash
# Create the environment
python3 -m venv venv

# Activate (Linux / macOS)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Server

```bash
uvicorn main:app --reload
```

On first launch the server will:
1. Create `telemetry.db` in the project root.
2. Create the `devices` and `telemetry` tables.
3. Seed a test device with a known API key (printed to the console).

The API is now live at **http://127.0.0.1:8000**.  
Interactive Swagger docs are available at **http://127.0.0.1:8000/docs**.

---

## Testing with cURL

### Test 1 — `401 Unauthorized` (missing API key)

```bash
curl -s -o /dev/null -w "%{http_code}" \
  -X POST http://127.0.0.1:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"node_id":"node-42"}'
```

**Expected response:** `401`

---

### Test 2 — `401 Unauthorized` (wrong API key)

```bash
curl -s -X POST http://127.0.0.1:8000/ingest \
  -H "Content-Type: application/json" \
  -H "x-api-key: wrong-key" \
  -d '{"node_id":"node-42"}'
```

**Expected response:**
```json
{"detail": "Invalid API key."}
```

---

### Test 3 — `201 Created` (valid key + full marine payload)

```bash
curl -s -X POST http://127.0.0.1:8000/ingest \
  -H "Content-Type: application/json" \
  -H "x-api-key: test-api-key-marine-2026" \
  -d '{
    "node_id": "OSEN-BAY-007",
    "coordinates": {
      "lat": 19.076,
      "lng": 72.877,
      "depth": 42.5
    },
    "polygon_network_status": [
      "OSEN-BAY-005",
      "OSEN-BAY-008",
      "OSEN-BAY-012"
    ],
    "fluid_metrics": {
      "oil_layer_thickness_mm": 3.7,
      "chemical_layer_thickness_mm": 1.2,
      "density_kg_m3": 1025.4,
      "flow_velocity_ms": 0.35
    },
    "recorded_at": "2026-06-15T08:30:00Z"
  }'
```

**Expected response:**
```json
{
  "status": "success",
  "message": "Telemetry record #1 stored for device 'Oceanic Sensor Node Alpha'.",
  "record_id": 1,
  "device_id": "device-ocean-node-001",
  "ingested_at": "2026-06-15T08:30:00Z"
}
```

---

## Architecture Notes

| Concern | Approach |
|---|---|
| Authentication | Per-device API key stored in `devices` table; validated on every request via `x-api-key` header before any DB write occurs. |
| Payload validation | Pydantic v2 schemas enforce types, ranges, and nested structure at the boundary — invalid payloads never reach the database layer. |
| Storage | Normalised two-table SQLite schema. Payload stored as a JSON string, preserving full fidelity for future querying. |
| Extensibility | Swapping SQLite for PostgreSQL requires only changes to `database.py`; the API and schema layers are storage-agnostic. |

---

## Relevance to GSoC 2026

This prototype directly addresses the core requirements stated in the Catrobat GSoC project:

> *"secure device authentication, telemetry ingestion, persistent storage"*

It proves architectural readiness to build the full platform by shipping a working, testable implementation of those exact three pillars.
