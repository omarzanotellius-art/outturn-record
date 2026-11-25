# Larkmoor Solar mock monitoring API

**SMA-compatible format, not SMA's API.** This read-only service follows SMA's published
Monitoring API specification, Build 1.48 (Apache 2.0). The plant (Larkmoor Solar), its owner,
its buyer and all data are **fictional and simulated** (Outturn pilot, OnToken). Not investment,
legal or financial information.

- **No sign-in.** Public and read-only; an `Authorization` header is accepted and ignored.
- **Timestamps are UTC.** The plant's `timezone` is `UTC`; a real Georgia plant would report Eastern time.
- **Values are as recorded by the revenue meter.** Meter corrections and contract figures are in the published record (`data/`), not in this API.
- **Units:** `Day` gives average power per hour in W; `Month`, `Year`, `Total` give energy in Wh.
  `Year` and `Total` are the published monthly record exactly; `Day` and `Month` are built from the hourly files it fingerprints.
- **Free hosting tier:** after 15 idle minutes the first request can take up to a minute.

## Implemented (4 of 37)

| Endpoint | Notes |
|---|---|
| `GET /v1/plants` | One plant. `WithStatus` gives `Unknown` (no live status); `WithInstallation`, `WithLocation` supported |
| `GET /v1/plants/{plantId}` | `plantId` = `larkmoor-solar` |
| `GET /v1/plants/{plantId}/location` | Country and state only; no coordinates, street or ZIP |
| `GET /v1/plants/{plantId}/measurements/sets/EnergyBalance/{period}` | `period` = `Day` (`Date=YYYY-MM-DD`), `Month` (`YYYY-MM`), `Year` (`YYYY`), `Total`; `WithTotal` supported. Fields: `pvGeneration`, `gridFeedIn`, `gridConsumption`. Other set types and `Recent`/`Week` answer 400 `NotImplemented` |

## Not implemented (33)

| Method | Path | SMA summary |
|---|---|---|
| GET | `/v1/devices/{deviceId}` | Get device data. [Obsolete] |
| GET | `/v1/devices/{deviceId}/lean` | Get device data, without the plant model and timezone. Only supported for EnnexOS devices. |
| GET | `/v1/devices/{deviceId}/relation` | Get device relation data. Only supported for EnnexOS devices. |
| GET | `/v1/devices/{deviceId}/status` | Get device data and status. |
| GET | `/v1/devices/{deviceId}/measurements/sets` | Get supported measurement sets of a given device. |
| GET | `/v1/devices/{deviceId}/measurements/sets/{setType}/{period}` | Get measurements-set for device. |
| GET | `/v1/devices/{deviceId}/logs` | Get device event logs. |
| GET | `/v1/plantGroups` | Get plant-group list. |
| GET | `/v1/plantGroups/{plantGroupId}/plants` | Get plants of plant-group. |
| GET | `/v1/plantGroups/{plantGroupId}` | Get plant-group data. |
| GET | `/v1/plantGroups/{plantGroupId}/status` | Get plant-group status. |
| GET | `/v1/plantGroups/{plantGroupId}/logs` | Get plant-group logs. |
| GET | `/v1/plants/serviceSearch` | Searches and returns ennexOS plants using native pagination. |
| GET | `/v1/plants/{plantId}/subPlants` | Get the sub-plants for the requested plant. |
| GET | `/v1/plants/{plantId}/devices` | Get plant devices. [Obsolete] |
| GET | `/v1/plants/{plantId}/devices/lean` | Get plant devices, without the plant model and timezone. Only supported for EnnexOS devices. |
| GET | `/v1/plants/{plantId}/status` | Get plant status. |
| GET | `/v1/plants/{plantId}/installation` | Get plant installation. |
| GET | `/v1/plants/{plantId}/stakeholders` | Get plant stakeholders. |
| GET | `/v1/plants/{plantId}/stakeholders/derived/{userId}` | Get plant stakeholders. |
| GET | `/v1/plants/{plantId}/configuration` | Get plant configuration. |
| GET | `/v1/plants/{plantId}/images` | Get plant images. |
| GET | `/v1/plants/{plantId}/images/{imageId}` | Get plant image. |
| GET | `/v1/plants/{plantId}/capabilities` | Get plant capabilities. |
| POST | `/v1/plants/gridControlCheck` | Get the eligible commands for a given plant based on meter, plant or device identifier and chosen commands with additional error information. |
| GET | `/v1/plants/{plantId}/logs` | Get plant logs. |
| GET | `/v1/plants/{plantId}/communication` | Get plant communication times. |
| GET | `/v1/plants/{plantId}/batteryOperationState` | Get plant battery operation state. Currently only of EnnexOs. |
| GET | `/v1/plants/{plantId}/notifications` |  |
| GET | `/v1/subPlants/{subPlantId}` | Get sub-plant data. |
| GET | `/v1/subPlants/{subPlantId}/devices` | Get sub-plant devices. |
| GET | `/v1/subPlants/{subPlantId}/status` | (Restricted to ) gets sub plant status. |
| GET | `/v1/subPlants/{subPlantId}/logs` | Get sub-plant logs. |
