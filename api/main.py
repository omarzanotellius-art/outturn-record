"""Larkmoor Solar mock monitoring API: SMA-compatible format (Build 1.48), read-only.

NOT SMA's API. The plant, its owner and buyer, and all data are fictional and
simulated (Outturn pilot, OnToken). The format follows SMA's published Monitoring
API specification, Build 1.48 (Apache 2.0).

Decisions (Outturn chat 3; changelog):
  MA-2   Four endpoints: list plants, plant data, plant location, plant measurement
         set EnergyBalance for Day / Month / Year / Total. Everything else answers
         400/404 with an SMA-style ApiError ("not implemented in this mock").
         Location: country and state only (no coordinates, street or ZIP).
         No sign-in: public and read-only; an Authorization header is ignored.
  MA-2b  Plant timezone "UTC": every timestamp is UTC (= local plant time here),
         so API months equal the published I7 months.
  B4-5b  Values are as recorded by the revenue meter (I7 grid_feed_in).
  Units  Day: power in W (hourly average). Month / Year / Total: energy in Wh.
         Year and Total use the published monthly record (I7) exactly; Day and
         Month are built from the hourly files that I7 fingerprints.
  Data   data/delivered/ in this repository; each hourly file is checked against
         its SHA-256 in I7 at start-up, and the service refuses to start otherwise.
"""

from __future__ import annotations

import calendar
import csv
import hashlib
from datetime import date
from pathlib import Path

from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

DATA = Path(__file__).resolve().parent.parent / "data" / "delivered"
PLANT_ID = "larkmoor-solar"
PLANT = {
    "plantId": PLANT_ID,
    "name": "Larkmoor Solar",
    "description": ("Fictional 5,232 kW AC single-axis tracking plant, Bibb County, Georgia. "
                    "Simulated data in SMA-compatible format (Build 1.48); not SMA's API. "
                    "Timestamps are UTC."),
    "timezone": "UTC",
}
FIELDS = {"pvGeneration": "pv_generation_mwh", "gridFeedIn": "grid_feed_in_mwh",
          "gridConsumption": "grid_consumption_mwh"}
SET_TYPES = {"EnergyBalance", "GridSettings", "Sensor", "EnergyAndPowerPv"}      # Build 1.48 enum
PERIODS = {"Recent", "Day", "Week", "Month", "Year", "Total"}                       # Build 1.48 enum


class StartupError(RuntimeError):
    pass


def load() -> tuple[list[dict], dict[str, list[dict]]]:
    i7 = list(csv.DictReader((DATA / "delivered_monthly.csv").open()))
    hourly = {}
    for r in i7:
        f = DATA / "hourly" / f"delivered_{r['month']}.csv"
        if hashlib.sha256(f.read_bytes()).hexdigest() != r["source_sha256"]:
            raise StartupError(f"{f.name} does not match its source_sha256 in delivered_monthly.csv")
        hourly[r["month"]] = list(csv.DictReader(f.open()))
    return i7, hourly


I7, HOURLY = load()
MONTHS = [r["month"] for r in I7]
YEARS = sorted({m[:4] for m in MONTHS})

app = FastAPI(
    title="Larkmoor Solar mock monitoring API (SMA-compatible format, Build 1.48)",
    description=("Read-only mock serving simulated data for the fictional Larkmoor Solar plant "
                 "(Outturn pilot, OnToken). Follows SMA's published Monitoring API specification, "
                 "Build 1.48; this is not SMA's API. No sign-in. Timestamps are UTC. "
                 "On the free hosting tier the first request after 15 idle minutes can take up to a minute."),
    version="1.0",
)


def api_error(status: int, message: str, code: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"message": message, "code": code})


@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return api_error(404, "Not implemented in this mock, or unknown resource. Implemented: "
                              "/v1/plants, /v1/plants/{plantId}, /v1/plants/{plantId}/location, "
                              "/v1/plants/{plantId}/measurements/sets/EnergyBalance/{Day|Month|Year|Total}",
                         "NotFound")
    return api_error(exc.status_code, str(exc.detail), "Error")


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    return api_error(400, "Bad request: " + "; ".join(e.get("msg", "") for e in exc.errors()), "BadRequest")


def check_plant(plant_id: str) -> JSONResponse | None:
    if plant_id != PLANT_ID:
        return api_error(404, f"Unknown plantId {plant_id!r}; this mock serves {PLANT_ID!r}", "NotFound")
    return None


def installation() -> dict:
    # acNominalPower = Contract Capacity 5,232 kW (PPA; O64); calcAcNominalPower and
    # dcPowerInputMax = I1 ac_capacity_kw 5,232.314 and dc_capacity_kw 6,832.65
    return {"acNominalPower": 5232000.0, "calcAcNominalPower": 5232314.0, "dcPowerInputMax": 6832650.0,
            "startUpUtc": "2025-01-01T00:00:00",
            "orientation": {"trackingH": True, "trackingV": False, "azimuth": None, "collectorSlope": None}}


def location() -> dict:
    return {"currencyCode3": "USD",
            "address": {"country": "US", "federalState": "Georgia", "city": None, "zipCode": None,
                        "street": None, "streetNo": None, "longitude": None, "latitude": None, "elevation": None}}


# -------------------------------------------------------------------- plants
@app.get("/v1/plants")
def get_plants(WithStatus: bool = False, WithInstallation: bool = False, WithLocation: bool = False,
               Filter: str | None = None):
    if Filter and Filter.lower() not in PLANT["name"].lower():
        return {"plants": []}
    p = dict(PLANT)
    if WithStatus:
        p["status"] = "Unknown"          # no live status: the record is monthly and historical
    if WithInstallation:
        p["installation"] = installation()
    if WithLocation:
        p["location"] = location()
    return {"plants": [p]}


@app.get("/v1/plants/{plantId}")
def get_plant(plantId: str):
    return check_plant(plantId) or PLANT


@app.get("/v1/plants/{plantId}/location")
def get_location(plantId: str):
    return check_plant(plantId) or {**PLANT, **location()}


# --------------------------------------------------------------- measurements
def row_values(r: dict, scale: float) -> dict:
    return {k: round(float(r[c]) * scale, 3) for k, c in FIELDS.items()}


def summed(rows: list[dict], scale: float) -> dict:
    return {k: round(sum(float(r[c]) for r in rows) * scale, 3) for k, c in FIELDS.items()}


@app.get("/v1/plants/{plantId}/measurements/sets/{setType}/{period}")
def get_measurements(plantId: str, setType: str, period: str,
                     Date: str | None = Query(default=None), WithTotal: bool = False):
    bad = check_plant(plantId)
    if bad:
        return bad
    if setType not in SET_TYPES or period not in PERIODS:
        return api_error(400, f"Unknown setType {setType!r} or period {period!r}", "BadRequest")
    if setType != "EnergyBalance" or period in ("Recent", "Week"):
        return api_error(400, f"{setType}/{period} is not implemented in this mock "
                              "(implemented: EnergyBalance/Day, Month, Year, Total)", "NotImplemented")
    s, total = [], None
    if period == "Day":
        try:
            d = date.fromisoformat(Date or "")
        except ValueError:
            return api_error(400, "Day needs Date=YYYY-MM-DD", "BadRequest")
        rows = [r for r in HOURLY.get(d.strftime("%Y-%m"), []) if r["time_utc"].startswith(d.isoformat())]
        if not rows:
            return api_error(404, f"No data for {d.isoformat()} (record covers {MONTHS[0]} to {MONTHS[-1]})", "NotFound")
        # hourly energy in MWh -> average power over the hour in W
        s = [{"time": r["time_utc"][:16] + ":00", **row_values(r, 1e6)} for r in rows]
        total = summed(rows, 1e6)                                   # Wh for the day
        resolution = "OneHour"
    elif period == "Month":
        if not Date or Date not in HOURLY:
            return api_error(400 if not Date else 404, f"Month needs Date=YYYY-MM within {MONTHS[0]}..{MONTHS[-1]}",
                             "BadRequest" if not Date else "NotFound")
        y, m = int(Date[:4]), int(Date[5:7])
        for day in range(1, calendar.monthrange(y, m)[1] + 1):
            key = f"{Date}-{day:02d}"
            rows = [r for r in HOURLY[Date] if r["time_utc"].startswith(key)]
            s.append({"time": f"{key}T00:00:00", **summed(rows, 1e6)})   # Wh per day
        mrow = next(r for r in I7 if r["month"] == Date)
        total = row_values(mrow, 1e6)                               # Wh, the published month (I7)
        resolution = "OneDay"
    elif period == "Year":
        if not Date or Date not in YEARS:
            return api_error(400 if not Date else 404, f"Year needs Date=YYYY within {YEARS[0]}..{YEARS[-1]}",
                             "BadRequest" if not Date else "NotFound")
        rows = [r for r in I7 if r["month"].startswith(Date)]
        s = [{"time": f"{r['month']}-01T00:00:00", **row_values(r, 1e6)} for r in rows]   # Wh per month (I7)
        total = summed(rows, 1e6)
        resolution = "OneMonth"
    else:  # Total
        for y in YEARS:
            rows = [r for r in I7 if r["month"].startswith(y)]
            s.append({"time": f"{y}-01-01T00:00:00", **summed(rows, 1e6)})          # Wh per year (I7)
        total = summed(I7, 1e6)
        resolution = "OneYear"
    out = {"plant": PLANT, "setType": "EnergyBalance", "resolution": resolution, "set": s}
    if WithTotal:
        out["total"] = total
    return out


# ------------------------------------------------------------ outside SMA's API
@app.get("/", include_in_schema=False)
def root():
    return {"service": app.title, "not_sma": "SMA-compatible format only; this is not SMA's API.",
            "fictional": "Plant, parties and data are fictional and simulated (Outturn pilot, OnToken).",
            "timestamps": "UTC (plant timezone UTC); a real Georgia plant would report Eastern time.",
            "values": "As recorded by the revenue meter; corrections are in the published record, not here.",
            "record": f"{MONTHS[0]} to {MONTHS[-1]}", "docs": "/docs",
            "implemented": ["GET /v1/plants", "GET /v1/plants/{plantId}", "GET /v1/plants/{plantId}/location",
                            "GET /v1/plants/{plantId}/measurements/sets/EnergyBalance/{Day|Month|Year|Total}"]}


@app.get("/health", include_in_schema=False)
def health():
    return {"ok": True, "months": len(MONTHS)}
