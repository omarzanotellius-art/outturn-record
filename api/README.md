# Larkmoor Solar mock monitoring API

**SMA-compatible format, not SMA's API.** This read-only service follows SMA's published
Monitoring API specification, Build 1.48 (Apache 2.0), and is not affiliated with SMA. The plant
(Larkmoor Solar), its owner, its buyer and all data are **fictional and simulated** (Outturn, a
working demonstration by OnToken, LLC). Not investment, legal or financial information.

**Address:** https://outturn-mock-api.onrender.com

- **No sign-in.** Public and read-only; an `Authorization` header is accepted and ignored.
- **Timestamps are UTC.** The plant's `timezone` is `UTC`; a real Georgia plant would report Eastern time.
- **Values are as recorded by the revenue meter.** Meter corrections and contract figures are in the published record (`data/`), not in this API.
- **Units:** `Day` gives average power per hour in W; `Month`, `Year`, `Total` give energy in Wh.
  `Year` and `Total` are the published monthly record exactly; `Day` and `Month` are built from the hourly files in `data/delivered/hourly/`, which are anchored with the record.
- **Free hosting tier:** after 15 idle minutes the first request can take up to a minute.

## Implemented (4 of 37)

| Endpoint | Notes |
|---|---|
| `GET /v1/plants` | One plant. `WithStatus` gives `Unknown` (no live status); `WithInstallation`, `WithLocation` supported |
| `GET /v1/plants/{plantId}` | `plantId` = `larkmoor-solar` |
| `GET /v1/plants/{plantId}/location` | Country and state only; no coordinates, street or ZIP |
| `GET /v1/plants/{plantId}/measurements/sets/EnergyBalance/{period}` | `period` = `Day` (`Date=YYYY-MM-DD`), `Month` (`YYYY-MM`), `Year` (`YYYY`), `Total`; `WithTotal` supported. Fields: `pvGeneration`, `gridFeedIn`, `gridConsumption`. Other set types and `Recent`/`Week` answer 400 `NotImplemented` |

## Not implemented (33)

Descriptions of these endpoints are in SMA's own published specification (Build 1.48); they are not repeated here.

| Endpoint (method and path) |
|---|
| GET `/v1/devices/{deviceId}` (marked obsolete in Build 1.48) |
| GET `/v1/devices/{deviceId}/lean` |
| GET `/v1/devices/{deviceId}/relation` |
| GET `/v1/devices/{deviceId}/status` |
| GET `/v1/devices/{deviceId}/measurements/sets` |
| GET `/v1/devices/{deviceId}/measurements/sets/{setType}/{period}` |
| GET `/v1/devices/{deviceId}/logs` |
| GET `/v1/plantGroups` |
| GET `/v1/plantGroups/{plantGroupId}/plants` |
| GET `/v1/plantGroups/{plantGroupId}` |
| GET `/v1/plantGroups/{plantGroupId}/status` |
| GET `/v1/plantGroups/{plantGroupId}/logs` |
| GET `/v1/plants/serviceSearch` |
| GET `/v1/plants/{plantId}/subPlants` |
| GET `/v1/plants/{plantId}/devices` (marked obsolete in Build 1.48) |
| GET `/v1/plants/{plantId}/devices/lean` |
| GET `/v1/plants/{plantId}/status` |
| GET `/v1/plants/{plantId}/installation` |
| GET `/v1/plants/{plantId}/stakeholders` |
| GET `/v1/plants/{plantId}/stakeholders/derived/{userId}` |
| GET `/v1/plants/{plantId}/configuration` |
| GET `/v1/plants/{plantId}/images` |
| GET `/v1/plants/{plantId}/images/{imageId}` |
| GET `/v1/plants/{plantId}/capabilities` |
| POST `/v1/plants/gridControlCheck` |
| GET `/v1/plants/{plantId}/logs` |
| GET `/v1/plants/{plantId}/communication` |
| GET `/v1/plants/{plantId}/batteryOperationState` |
| GET `/v1/plants/{plantId}/notifications` |
| GET `/v1/subPlants/{subPlantId}` |
| GET `/v1/subPlants/{subPlantId}/devices` |
| GET `/v1/subPlants/{subPlantId}/status` |
| GET `/v1/subPlants/{subPlantId}/logs` |
