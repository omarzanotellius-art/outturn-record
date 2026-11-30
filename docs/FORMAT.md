# Outturn record: file formats

This page explains every file in the `outturn-record` repository: what it contains, its columns or fields, and their units. It is meant to let anyone read the record without our help.

Larkmoor Solar, its PPA and its data are fictional; the delivered data are simulated. See the [README](../README.md) for what the demonstration is and how to verify the record.

## Conventions

| Topic | Convention |
|---|---|
| Time | UTC everywhere. Months and years are UTC calendar months and years. A period runs from its start (included) to its end (excluded). |
| Energy | MWh. Monthly and annual values have 3 decimals (to the nearest kWh); hourly values have 6. |
| Money | US dollars, 2 decimals. Monthly payments are rounded to the cent line by line; annual payments are sums of the monthly lines. |
| Text files | UTF-8, line ends `\n`. CSV files have one header row, comma-separated, no quoting. |
| Fingerprints | SHA-256, written as 64 lowercase hex characters. |
| Page assumptions | Where the contract leaves a method open, the record uses a stated method and labels it a page assumption, not the contract's. The files refer to them by code: **R2a** (estimating excused curtailment), **R2b** (the meter correction period), **C-2** (comparing a year in progress with an annual test). |

## Repository layout

| Path | What it is | Anchored |
|---|---|---|
| `ppa/ppa.pdf` | The contract (14 pages, illustrative) | yes, as a file |
| `ppa/ppa_meta.json` | Facts about the PDF and how it was made | yes, as a file |
| `extraction_record.json` | The 24 contract terms read from the PDF, as reviewed | yes, per field |
| `runs/<time>_<model>.json` | The extraction run: the model's original output | yes, as a file |
| `review/review_<time>_<model>.json` | The person's review of that run | yes, as a file |
| `data/baseline/plant_config.json` | The plant's public design description | yes, as a file |
| `data/baseline/baseline.json` | Long-term P50 and P90 energy estimates | yes, as a file |
| `data/baseline/contract_schedule.csv` | The contract energy schedule (Exhibit B), one row per contract year | yes, as a file |
| `data/delivered/event_script.json` | The scripted events (outages, curtailment, meter error, shortfall), written before the data | yes, as a file |
| `data/delivered/hourly/delivered_YYYY-MM.csv` | Hourly delivered data, one file per month | yes, as a file |
| `data/delivered/delivered_monthly.csv` | Monthly delivered data | yes, per row |
| `data/results/results_monthly.csv` | Monthly contract arithmetic: energy and payments | yes, per row |
| `data/results/results_annual.csv` | Annual contract arithmetic: the 85% delivery test | yes, per row |
| `data/weather/nasa_power_versions.csv` | NASA POWER version and retrieval date for each month | **no** (citation information; no result depends on it) |
| `anchors/NNNN_<name>.json` | Anchor manifest: the fingerprints combined into one master fingerprint | the manifest's root is what is written on chain |
| `anchors/NNNN_<name>.tx.json` | The on-chain transaction for that manifest | — |
| `verify/verify.py` | The verifier (Python 3, standard library only) | — |
| `api/` | The demo API: its code (`main.py`, `requirements.txt`) and notes (`README.md`) | — |
| `render.yaml` | Hosting configuration for the demo API | — |
| `README.md`, `docs/` | What the record is, how to verify it, and this page | — |
| `LICENSE` | MIT License | — |
| `NOTICE-SMA.md`, `LICENSES/` | Notice and license text for SMA's published API specification, which the data format follows | — |

---

## The contract

### `ppa/ppa_meta.json`

| Key | Meaning |
|---|---|
| `file`, `version`, `page_count` | The PDF's file name, the contract version and its number of pages |
| `sha256` | Fingerprint of the PDF |
| `execution_date` | The date the contract was signed (fictional) |
| `certification_date` | The date the fictional PSC certification is set, which a PPA cannot state in its own text |
| `proposed_fields` | How the PDF was made: the contract capacity used, the renderer (`converter`), the fingerprint of the source text it was rendered from (`source_file`, `source_sha256`; the source text is not published), and the fingerprint of the contract schedule used for Exhibit B |

### `runs/<time>_<model>.json`: the extraction run

The AI model's output, unchanged. Top-level keys:

| Key | Meaning |
|---|---|
| `run` | The run's details: `model` and `model_requested`, `prompt_version`, `fields_version`, `sdk`, `started_utc`, `finished_utc`, `stop_reason`, `pdf_sha256` (fingerprint of the PDF read), `message_id`, `usage` (input and output tokens), `cost_usd` |
| `proposals` | The model's proposal for each of the 24 terms, keyed by term |
| `problems` | A list of problems recorded for the run (empty for this run) |

### `review/review_<time>_<model>.json`: the review

The person's review of that run. Top-level keys:

| Key | Meaning |
|---|---|
| `run_file` | The run file in `runs/` that was reviewed |
| `entries` | One entry per term: `id`; `ai_status` and `ai_value` (the model's proposal); `action` (`accepted` or `corrected`); `final_status`, `final_value` and `reason` (empty when the proposal was accepted) |

The reviewed result of both files is `extraction_record.json`.

## Contract terms: `extraction_record.json`

### Top level

| Key | Meaning |
|---|---|
| `interface` | `"I5"`, the record's name for this file |
| `run` | The extraction run: `model`, `prompt_version`, `fields_version`, `sdk`, `time_utc`, `run_file` (file in `runs/`), `pdf_sha256` (fingerprint of the PDF read), `message_id`, `usage` (input and output tokens), `cost_usd` |
| `fields` | The 24 terms, in the order below |

### Each term

| Key | Meaning |
|---|---|
| `id` | The term's name (see the list below) |
| `group` | One of: Revenue terms, Volume terms, Operational terms, Counterparty terms, Regulatory terms |
| `level` | The term's tier in the extraction schema, 1 to 3. The schema assigns tiers without defining them further. |
| `unit` | Unit of the value |
| `status` | What the AI model proposed: `found`, `not_stated` or `ambiguous` |
| `proposed_value` | The model's value, as text |
| `proposed_rows` | For schedule-type terms, the model's rows (`label`, `value`) |
| `citation` | Where the term was read: a list of `clause` and `page` |
| `status_note` | The model's note on the term |
| `reviewer_action` | `accepted` (the reviewer kept the proposal) or `corrected` |
| `reason` | Why the reviewer corrected the proposal (empty if accepted) |
| `final_status` | The reviewed status: **the value to use** |
| `final_value` | The reviewed value: **the value to use** |

**Statuses**
- `found`: the document states the term clearly enough to record a value.
- `not_stated`: the document does not address the term. (The demo page calls these "missing".)
- `ambiguous`: the document addresses the term but leaves its value or method undetermined, open to more than one reading, or dependent on a later agreement or a judgment. (The demo page calls these "unclear in the PPA".)

### The 24 terms (schema `outturn-offtake-fields` 1.0)

| Term | Group | Level | Unit | What it captures |
|---|---|---|---|---|
| `seller` | Counterparty | 1 | text | Legal name of the party selling the power, and its entity type and jurisdiction of formation as stated |
| `offtaker` | Counterparty | 1 | text | Legal name of the party buying the power (the offtaker), and its entity type as stated |
| `offtaker_credit_rating` | Counterparty | 1 | text | Any credit rating of the offtaker stated in the document. Ratings or creditworthiness tests that apply only to the seller, a guarantor or a bank do not count. |
| `settlement_type` | Counterparty | 1 | text | Whether the power is physically delivered to the offtaker or settled financially (for example a contract for differences) |
| `contract_price` | Revenue | 1 | USD/MWh | Price paid per unit of energy at the start of the term, converted to USD/MWh only if the document states it in another unit |
| `price_escalator` | Revenue | 1 | %/yr | Any annual escalation, indexation or other scheduled change of the price; `none` if the document says the price does not change |
| `environmental_attributes` | Revenue | 2 | text | Whether renewable energy certificates and other environmental attributes are sold with the energy, whether they are paid for separately, and where or when they transfer |
| `rec_registry` | Revenue | 2 | text | The tracking system or registry named for issuing or transferring renewable energy certificates |
| `term_and_start_date` | Volume | 1 | years; dates | Length of the delivery term and the dates on which deliveries start and end |
| `contracted_capacity` | Volume | 1 | kW (AC) | The capacity stated in the contract as the basis for the deal (for example contract capacity or interconnection limit) |
| `quantity_structure` | Volume | 2 | text | What quantity the buyer must take: for example the entire output as generated, a fixed block or shape, or a capped share |
| `annual_contract_amounts` | Volume | 2 | MWh per contract year | The annual energy quantities the contract uses as the contract amount, one row per contract year (quantities given for information only are excluded) |
| `guaranteed_output` | Volume | 2 | % of contract amount | Any minimum delivery or output guarantee: the threshold, how it is measured, and the consequences of missing it |
| `excess_delivery_ceiling` | Volume | 2 | % of contract amount | Any upper limit on annual deliveries, the consequence of exceeding it, and any exception |
| `delivery_point` | Operational | 2 | text | Where title to the energy transfers and delivery is made |
| `metering_point` | Operational | 2 | text | Where the revenue meter is located, who owns it and who pays for it |
| `meter_error_adjustment` | Operational | 2 | % threshold; period | The tolerance above which past meter readings are corrected, and the period over which the correction applies |
| `curtailment_terms` | Operational | 2 | text | How curtailed energy is treated: whether it counts toward any delivery guarantee, whether it is paid, and any cap on curtailment |
| `curtailed_energy_calculation` | Operational | 2 | method | The method the contract sets for calculating curtailed or otherwise undelivered energy |
| `governing_law` | Regulatory | 1 | jurisdiction | The law that governs the contract and the courts or forum for disputes |
| `credit_support` | Counterparty | 3 | USD by period | Security a party must post: when it is required, the amounts by period, and the acceptable forms |
| `assignment_change_of_control` | Counterparty | 3 | text | Rules for assigning the contract, including collateral assignment to lenders, and for a change of control: when consent or notice is required |
| `lender_step_in` | Counterparty | 3 | text | Any right of the seller's lenders to step in, cure defaults or receive notices before termination |
| `early_termination_payment` | Counterparty | 3 | USD | Any payment owed on early termination: who pays, when, and how the amount is set |

---

## The plant: `data/baseline/plant_config.json`

The plant's public design description, as used by the model. Equipment names are fictional.

| Key | Meaning |
|---|---|
| `plant_id`, `plant_name` | `larkmoor-solar`, Larkmoor Solar |
| `county` | The location, to county level only |
| `cod` | Commercial operation date |
| `ac_capacity_kw`, `dc_capacity_kw`, `dc_ac_ratio` | Modeled AC and DC capacity and their ratio (the PPA's contract capacity is the AC figure rounded to the kW) |
| `degradation_pct_per_year` | The yearly decline in output the model assumes, as in the PPA |
| `modules` | Module count, rating, technology, strings and string length |
| `inverters` | Inverter count, AC rating and the operating limits the model enforces |
| `transformer` | Transformer count and rating |
| `tracker` | Tracker type and geometry |
| `mv_line_design_assumption` | The medium-voltage line to the delivery point: a design assumption |
| `losses` | The loss assumptions used by the model (soiling, mismatch, wiring, transformer and others) |
| `weather_source` | The weather data the model runs on |
| `versions` | Software versions used to build the model |

---

## Delivered data

### `data/delivered/hourly/delivered_YYYY-MM.csv`
One row per UTC hour of the month (for example 744 rows for a 31-day month).

| Column | Unit | Meaning |
|---|---|---|
| `time_utc` | ISO 8601 | Start of the hour, UTC (for example `2025-01-01T00:00Z`) |
| `pv_generation_mwh` | MWh | AC energy produced by the plant's inverters in the hour |
| `grid_feed_in_mwh` | MWh | Energy delivered to the grid at the point of interconnection, as recorded by the revenue meter |
| `grid_consumption_mwh` | MWh | Energy drawn from the grid by the plant (for example at night), as recorded by the revenue meter |

The column names follow the SMA-compatible format used by the demo API (see `NOTICE-SMA.md`).

### `data/delivered/delivered_monthly.csv`
One row per month; the key is `month`.

| Column | Unit | Meaning |
|---|---|---|
| `month` | YYYY-MM | The UTC month |
| `pv_generation_mwh` | MWh | Sum of the hourly inverter AC energy |
| `grid_feed_in_mwh` | MWh | Sum of the hourly delivered energy, as recorded by the meter |
| `grid_consumption_mwh` | MWh | Sum of the hourly energy drawn from the grid |
| `meter_correction_mwh` | MWh | Energy added to correct the meter's under-recording (R2b) |
| `expected_mwh` | MWh | What the plant model expects with that month's actual weather, aged as the contract assumes, before any event |
| `events_applied` | text | IDs of the scripted events that affect the month, separated by `;` (see the event script) |
| `excused_curtailed_mwh` | MWh | Estimated energy not delivered because the buyer curtailed the plant (R2a) |
| `data_status` | text | `final` (as recorded) or `corrected` (a meter correction applies to the month) |
| `source_sha256` | hex | Fingerprint of that month's hourly file |

### `data/delivered/event_script.json`
The events written into the simulation, fixed before the delivered data were generated.

Top-level keys: `interface`, `version`, `plant_id`, `decided`, `conventions`, `events`, `page_assumptions`, `inputs`.

- `conventions.times`: UTC; start included, end excluded; an event with no end persists.
- `conventions.order_within_each_hour`: the order in which the events are applied to each hour.
- `conventions.date_rule`: how event dates were chosen, without looking at the weather.
- `conventions.outcome_rule`: magnitudes were fixed before the data were generated, and nothing was adjusted afterwards.

Each event:

| Key | Meaning |
|---|---|
| `id` | E1 to E5 |
| `type` | `underperformance`, `planned_outage`, `forced_outage`, `excused_curtailment` or `meter_error` |
| `start`, `end` | UTC times; `end` is null if the event persists |
| `equipment` | What is affected |
| `magnitude` | How large the event is (for example the share of the plant offline and the hours) |
| `application` | Exactly how the event changes the data |
| `contract_treatment` | How the PPA treats it |
| `ground_truth` | For the meter error only: what really happened, as opposed to what the parties could know |
| `basis` | Where the event's design comes from |
| `disclosure` | The plain-English description shown to readers |

**Correction.** The `basis` of event E1 cites Lawrence Berkeley National Laboratory for a 6–9% median year-one shortfall. That attribution is wrong. The 7% used rests on kWh Analytics' figures: 6.3% average weather-adjusted underperformance (Solar Generation Index, 2020) and 7–13% in the first year for projects built after 2015 (Solar Risk Assessment, 2022). An anchored file can't be changed, so the correction is made here, in the README and on the demo page.

---

## Results (contract arithmetic)

### `data/results/results_monthly.csv`
One row per month; the key is `month`.

| Column | Unit | Meaning |
|---|---|---|
| `month` | YYYY-MM | The UTC month |
| `delivered_recorded_mwh` | MWh | Energy delivered as recorded by the meter (equals `grid_feed_in_mwh`) |
| `meter_correction_mwh` | MWh | The meter correction for the month (R2b) |
| `price_usd_per_mwh` | USD/MWh | The contract price |
| `energy_payment_usd` | USD | Recorded energy × price, as invoiced |
| `meter_correction_payment_usd` | USD | Meter correction × price |
| `excused_curtailed_mwh_unpaid` | MWh | Excused curtailment: counts toward the 85% test but is not paid (R2a) |
| `data_status` | text | As in `delivered_monthly.csv` |

### `data/results/results_annual.csv`
One row per contract year (a calendar year); the key is `year`.

| Column | Unit | Meaning |
|---|---|---|
| `year` | YYYY | The contract year |
| `months` | count | Months of the year in the record |
| `year_status` | text | `complete`, or `provisional` while the year is in progress |
| `delivered_recorded_mwh` | MWh | Sum of recorded deliveries |
| `meter_correction_mwh` | MWh | Sum of meter corrections |
| `delivered_mwh` | MWh | Recorded deliveries plus meter corrections |
| `excused_curtailed_mwh` | MWh | Excused curtailment (R2a) |
| `force_majeure_mwh` | MWh | Energy excused by force majeure |
| `deemed_delivered_mwh` | MWh | Excused curtailment plus force majeure energy: counts toward the test, not paid |
| `contract_amount_mwh` | MWh | The year's Annual Energy Contract Amount (Exhibit B) |
| `period_share` | 0 to 1 | Share of a typical year's energy in the months covered: 1 for a complete year (C-2) |
| `comparison_amount_mwh` | MWh | Contract amount × period share |
| `adp_pct` | % | Annual Delivery Percentage: (delivered + deemed delivered) ÷ comparison amount × 100 |
| `threshold_pct` | % | The contract's minimum: 85 |
| `status_vs_threshold` | text | `above` or `below`; prefixed `provisional` for a year in progress |
| `consecutive_years_below` | count | Complete years in a row below the threshold (two in a row is an Event of Default) |
| `energy_payment_usd` | USD | Sum of the monthly energy payments |
| `meter_correction_payment_usd` | USD | Sum of the monthly meter-correction payments |
| `p50_mwh_reference` | MWh | The year's P50 reference, for information |
| `p90_mwh_reference` | MWh | The year's P90 reference, for information only, not a test |
| `meter_undercount_uncorrected_mwh` | MWh | Under-recording disclosed but outside the correction period (R2b) |
| `page_assumptions` | text | Which page assumptions apply to the row, separated by `;` |

---

## Baseline and contract schedule

### `data/baseline/contract_schedule.csv`
One row per contract year (30 rows, 2025–2054), from Exhibit B of the PPA.

| Column | Unit | Meaning |
|---|---|---|
| `contract_year` | 1–30 | The contract year number |
| `start_date`, `end_date` | date | First and last day of the contract year |
| `p50_mwh` | MWh | Expected deliveries for the year (P50, declining 0.5% a year for aging) |
| `p90_mwh` | MWh | P90 estimate, for information only (not a contract quantity) |
| `annual_energy_contract_amount_mwh` | MWh | The Annual Energy Contract Amount |
| `price_usd_per_mwh` | USD/MWh | The contract price |

### `data/baseline/baseline.json`
Long-term energy estimates from the model on 2001–2023 weather. Keys: `p50_mwh`, `p90_mwh`, `sigma_pct` and `sigma_method` (year-to-year variation and how it is computed), `per_year` (the estimate for each weather year), `years_used`, `method_label`, and `nsrdb_cross_check` (the comparison with NREL's NSRDB weather).

---

## Weather citation: `data/weather/nasa_power_versions.csv`
One row per delivered month. Not anchored: it records where the weather came from, and no result depends on it.

| Column | Meaning |
|---|---|
| `month` | The UTC month (YYYY-MM) |
| `power_api_version` | The NASA POWER version that served the data (for example `v2.10.5`) |
| `retrieved_utc` | When the data were retrieved, UTC |
| `data_sources` | NASA POWER's source datasets for the month, separated by `;` |

The exact site point and the weather files themselves are not published.

---

## Anchoring

### `anchors/NNNN_<name>.json`: anchor manifest
Lists the fingerprints that were combined into one master fingerprint (the root) and written on chain. `NNNN` is the sequence; `0001_launch` is the launch anchoring.

| Key | Meaning |
|---|---|
| `format` | `outturn-anchor-manifest/1` |
| `name`, `sequence`, `previous` | The manifest's name, its number, and the one before it |
| `created_utc` | When it was built, before sending |
| `chain` | Network, chain ID, explorer, anchoring address and the label written on chain (`OUTTURN-I9-v1`) |
| `recipe` | How fingerprints are computed and combined, in words |
| `references` | Fingerprints of outside references (for example the SMA specification) |
| `leaves` | One entry per anchored item, sorted by `id`: `id`, `type`, `source` (the file), `key` and `key_column` (for rows and fields), `salt`, `sha256` (the item's fingerprint), and `content` (the item itself, for rows and fields) |
| `root` | The master fingerprint |

Leaf types:
- `file`: the fingerprint of the file's bytes. Its `id` is `file:` followed by the path, for example `file:ppa/ppa.pdf`.
- `csv_row`: one row of a CSV file, as an object {column: text exactly as in the file}. Its `id` is `row:` followed by the file and the row's key, for example `row:data/results/results_annual.csv#2026`.
- `json_field`: one element of `extraction_record.json` `fields`, for example `i5:field:contract_price`.
- `json_without_fields`: the top level of `extraction_record.json` without `fields`. Its `id` is `i5:meta`.

For rows and fields, the fingerprint is SHA-256 of the canonical JSON of the content (UTF-8, keys sorted, no spaces). A later manifest can anchor a newer version of the same `id` (for example a year in progress). The latest one is current, and earlier versions remain valid as history.

### `anchors/NNNN_<name>.tx.json`: transaction record
| Key | Meaning |
|---|---|
| `format` | `outturn-anchor-tx/1` |
| `manifest`, `manifest_sha256` | The manifest sent, and the fingerprint of its file |
| `root` | The master fingerprint written on chain |
| `transaction_hash`, `block_number`, `timestamp_utc` | The transaction and when it was included |
| `chain_id`, `from` | The network (80002 = Polygon Amoy) and the anchoring address |
| `gas_used`, `gas_price_wei` | Its cost on the test network |
| `explorer_url` | A link to the transaction on the public explorer |

To check everything, and to check a single item or file, see the [README](../README.md).
