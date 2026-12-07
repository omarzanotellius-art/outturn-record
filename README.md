# outturn-record

From PPA to plant output, with AI: an AI reads a power purchase agreement, a person reviews what it found, and the plant's output is checked against the contract month by month, in a record anyone can verify.

**Status: a working demonstration.** It records a fictional solar plant, its contract and its output on a public test network. It is not a product, service, offering, investment or security token, and it has not been audited. Not investment, legal or financial information. What is recorded, and what is simulated or illustrative, is set out under Live demo.

## An example: Larkmoor Solar

Larkmoor Solar is a fictional 5.2 MW solar plant in Bibb County, Georgia. It sells all its output to a fictional utility, Merrowgate Electric Company, under a 30-year power purchase agreement (PPA) at $55.00 per MWh. Each year, the plant must deliver at least 85% of a fixed contract amount; two years in a row below that is a default.

An AI model read the 14-page PPA and proposed 24 key terms, each with its page and clause. Three terms are not in the contract at all, and three are unclear in it. Six of these had been planted to test the model. It got four right; a person reviewed every term and corrected the other two. Both versions are kept. The extraction cost under one cent.

The plant's record starts in January 2025. In 2025 it delivered above the 85% test, despite a planned transformer outage and a meter that read slightly low for a year. In 2026, the buyer curtailed it for three days, and one of its two inverters failed for three weeks. The record shows each event, how the contract treats it, and what it did to revenue, month by month.

Nothing in the record says whether the plant is good or bad. It shows what the contract promises, what was delivered, and the arithmetic between them.

The location is real at county level; the plant, companies, contract and events are fictional, and any resemblance to real companies or people is unintended. Merrowgate and its service territory are invented: in reality, the part of Bibb County used for the model lies in territory assigned to an electric cooperative.

## What it shows

**Contracted: what the agreement promises.** The 24 terms the AI read, as reviewed: price, term, the delivery guarantee, the contract amount for each year, curtailment, meter errors, credit support, termination and more. Where the PPA is unclear or silent, the record says so instead of guessing.

**Delivered: what the plant produced.** Energy delivered each month, as recorded by the meter, next to what the plant model expected with that month's actual weather.

**Compared: what the contract says about it.** Each year's delivery against the 85% test, and the payments the contract produces each month.

The demo page also shows revenue against a PPA budget, and where any gap came from: weather, buyer curtailment, or the plant and its outages. These are computed on the page, not stored in the record.

## How it works

**Extraction.** The AI reads the PPA and proposes each term with its page and clause, and marks what it can't find or can't settle. Its original output is kept unchanged.

**Review.** A person checks every term against the contract and confirms or corrects it. The reviewed terms are what the comparison uses; the AI's proposal stays next to each one.

**Delivery.** Each month, the plant's output is added once NASA's hourly weather data for every hour of it are complete, about three months later. Output, expected output and the contract results are calculated and published together.

**Anchoring.** Every file of the record (contract, terms, extraction trail, data and results) is fingerprinted. The fingerprints are combined into one master fingerprint, written on a public blockchain, where it can't be changed. If any file changes by even one byte afterwards, the check fails. Each monthly update is anchored the same way.

**Where the contract is unclear.** The PPA leaves three methods to the parties: how to estimate curtailed energy, the period for correcting a meter error, and (for a year in progress) how to compare part of a year with an annual test. The record uses three page assumptions for these, each labeled as the page's, not the contract's. The demo page's PPA budget, which spreads each year's contract amount over the months, is a page assumption too.

## Why it matters

A PPA sets out what a renewable energy asset earns for decades. Anyone buying into the asset, lending to it or holding a token in it needs to know two things: what the contract promises, and whether the plant is delivering it. Today, the first usually means reading the contract by hand, and the second means trusting a report from someone with an interest in it.

Reading the contract with AI makes the first fast and cheap, and keeping the AI's output next to a person's review shows exactly what was checked. A fixed, public record of output against the contract lets anyone check the second instead of taking it on trust.

That this would change how such assets are bought, financed or tokenized is an assumption, not something this project has tested.

## What it doesn't solve

Being clear about the limits is part of the point.

- **It can't tell whether the data are true.** Anchoring proves the published files haven't changed since they were anchored. It doesn't prove the output is real (here it's simulated), that the meter was accurate, or that NASA's weather is.
- **The AI can be wrong.** On this contract it got four of six test items right. A person's review is what makes the terms reliable, and one fictional 14-page PPA says little about long, messy real ones.
- **Where the contract is unclear, someone has to choose.** The three page assumptions are reasonable, but they aren't what any real parties agreed.
- **The weather is coarse.** NASA's data cover a 1° × 1° grid, and arrive about three months late, so the record is never current.
- **The baseline is simpler than a lender's.** Year-to-year variation here is weather-only, so the gap between P50 and P90 is narrower than in a bank's energy report.
- **Real data would need real cooperation.** In this demo, a script plays the plant and its meter. In practice, the owner would have to share meter data every month, and nothing here makes them do it.

## Live demo (Polygon Amoy test network)

The plant, its owner and buyer, the contract and the output are fictional or simulated. The PPA is illustrative, modeled on public forms approved by the Georgia Public Service Commission, in original wording, and is not any party's contract.

**Scripted events.** Every event in the record is scripted. Outages, a curtailment and a meter error were written into an event script, with dates set by a fixed rule, without looking at the weather. The script was written before the delivered data were generated from it, and is anchored with the rest of the record. The plant also runs 7% below its model every hour, by design.

**Launch anchoring.** The record was anchored on 29 November 2026, 02:55:38 UTC, on Polygon Amoy, a public test network where nothing has monetary value. Do not send real funds to the anchoring address.

- Transaction: [`0x4011a7af…8f9c`](https://amoy.polygonscan.com/tx/0x4011a7af1f3f2c965e1c355d166c29cfd60166a3d6b12f1f9d8104a243df8f9c), block 54098201, 95 records
- Anchoring address: `0x036927893a7517b3C6c116427075Ed4DC84f4001`
- Label: `OUTTURN-I9-v1`; master fingerprint `a7f42df5…4cf0`

**Times.** Months and years are in UTC.

**The demo page** replays the real extraction run of 24 November 2026: the AI's output and the review are the recorded ones, played back in the browser. Nothing you do on the page is uploaded or sent. [Link added at launch.]

**The demo API** serves Larkmoor's delivered data in an SMA-compatible format (SMA Monitoring API, Build 1.48). It is not SMA's API and is not affiliated with SMA. Address: https://outturn-mock-api.onrender.com, no sign-in. Details in [`api/README.md`](api/README.md).

## Verify the record yourself

You don't need to trust anyone to check that the record hasn't changed. It takes a few minutes and Python 3 (already there on most Mac and Linux computers; on Windows you may need to install it). Nothing else is needed. If you'd rather not, skip this section: nothing else in this README depends on it.

1. **Get the record.** Clone this repository (or download it), and go into its folder:
   ```
   git clone https://github.com/omarzanotellius-art/outturn-record.git
   cd outturn-record
   ```
2. **Check everything.** This rebuilds the master fingerprint from the files and compares it with the one on the network:
   ```
   python3 verify/verify.py all
   ```
   Expected result: `OVERALL: PASS`
3. **Check one item on its own,** for example the contract price, without the rest of the record:
   ```
   python3 verify/verify.py prove anchors/0001_launch.json i5:field:contract_price > proof.json
   python3 verify/verify.py check-proof proof.json
   ```
   Whole files work the same way. To check a copy of the PPA you hold yourself, for example one downloaded from the demo page, prove the file's record and point `--content` at your copy:
   ```
   python3 verify/verify.py prove anchors/0001_launch.json file:ppa/ppa.pdf > proof.json
   python3 verify/verify.py check-proof proof.json --content ppa/ppa.pdf
   ```
4. **Look it up on the block explorer.** Open the [transaction](https://amoy.polygonscan.com/tx/0x4011a7af1f3f2c965e1c355d166c29cfd60166a3d6b12f1f9d8104a243df8f9c), scroll down to More Details and click "+ Click to show more". *Input Data* starts with the label `OUTTURN-I9-v1` (in hex: `4f55545455524e2d49392d7631`), followed by the master fingerprint `a7f42df5…4cf0`.
5. **Change one character in any anchored file** and repeat step 2: the check fails.

## Connect your own plants

For anyone who holds, buys or finances assets under PPAs: integrate your plants' monitoring data with AI-powered PPA extraction, and get automated reporting of delivered output against the contract, every month. API access is planned to open to a small number of approved users, free during the pilot. Contracts are processed and discarded, never stored.

[Request early access to the Outturn API](mailto:support@ontoken.cloud?subject=Outturn%3A%20API%20early%20access%20request&body=Name%3A%0ACompany%3A%0ARole%3A%0AYour%20plants%20%28how%20many%2C%20roughly%20what%20size%29%3A%0AMonitoring%20system%28s%29%20you%20use%3A%0ARoughly%20how%20many%20PPAs%3A%0AAnything%20else%3A%0A%0AI%20understand%20access%20is%20not%20open%20yet%20and%20requests%20are%20approved%20one%20by%20one.%0A%28Please%20don%27t%20attach%20any%20contracts%20or%20plant%20data%20to%20this%20email.%29)

Or write to support@ontoken.cloud.

OnToken, LLC receives your message and contact details, and handles them under its [privacy policy](https://ontoken.cloud/privacy.html).

## Sources and method

- **Weather.** The data was obtained from National Aeronautics and Space Administration (NASA) Langley Research Center's Prediction Of Worldwide Energy Resources (POWER) project funded through the NASA Earth Science Division. Baseline: the data was obtained from the POWER Project's Hourly 2.10.4 version on 2026/11/03 (2001–2023). Delivered record: the data was obtained from the POWER Project's Hourly 2.10.5 version on 2026/11/24 (January 2025 – August 2026). Later months: the version and retrieval date for each month are in `data/weather/nasa_power_versions.csv` (citation information, not anchored).
- **Baseline.** P50 and P90 follow PVsyst's method, with the plant simulated in pvlib.
- **Cross-check.** With the same model, NASA's weather gives 6.7% less tracker-plane sunlight and 4.2% less energy than NREL's NSRDB (PSM v4, 2001–2023), so the NASA-based estimate is conservative.
- **Equipment.** Modeled on current published datasheets (some postdate the 2025 start). The 2-mile medium-voltage line is a design assumption. Soiling of 2% is NREL's PVWatts default, not a Georgia measurement.
- **Aging.** Expected output falls by the PPA's 0.5% a year. For comparison, NREL's PV Fleet study (Jordan et al., 2022) finds a median loss of 0.76% a year for tracked silicon systems.
- **Year-one shortfall.** kWh Analytics, Solar Generation Index (2020: 6.3% average, weather-adjusted) and Solar Risk Assessment (2022: 7–13% in the first year for projects built after 2015). **Correction:** a note in the anchored event script cites Lawrence Berkeley National Laboratory for a 6–9% median year-one shortfall. That attribution is wrong. The 7% used here rests on kWh Analytics' figures above. An anchored file can't be changed, so the correction is made here and on the demo page.
- **Contract model.** Georgia PSC, Docket 44942, *Order Approving and Certifying Power Purchase Agreements from the 2023 DG RFP* (5 Nov 2024), p. 1. The contract is modeled on that RFP, not awarded under it.
- **Extraction.** Claude Haiku 5.5, prompt version 1, 24 terms. Cost: under one cent ($0.0078).
- **The PPA file.** The PDF's metadata date (2000-01-01) is the renderer's fixed default, used so the file can be re-created byte for byte. The contract's dates are in its text.

## Technical details

What each file contains, field by field: [`docs/FORMAT.md`](docs/FORMAT.md). The verifier is in `verify/`; it contains no extraction code, prompts or service logic.

Copyright © 2026 OnToken, LLC. Free to use under the MIT License: anyone may use, copy and adapt it, at their own risk and with no warranty. The API format follows SMA's published specification, which is under the Apache License 2.0: see [`NOTICE-SMA.md`](NOTICE-SMA.md) and `LICENSES/Apache-2.0.txt`.
