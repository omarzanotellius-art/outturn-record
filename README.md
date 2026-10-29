# outturn-record

The public record for **Outturn**, OnToken's contracted-vs-delivered pilot:
the open verifier and the anchored files it checks.

Status: under construction. Nothing here is final until the launch
record is anchored.

## What will be here

- **Verifier**: a small open tool that recomputes the Merkle root from the
  published files and compares it with the root anchored on Polygon Amoy.
  It contains no extraction code, prompts or service logic.
- **Anchored files**: the fictional PPA, the confirmed extraction and its
  trail, the baseline and plant configuration, the event script, monthly
  delivered data and calculation results, with salts and proofs.

## What verification proves, and what it doesn't

It proves the published records have not changed since they were anchored.
It does not prove the simulated data is real (it is not: the plant, the
parties, the contract and the output are fictional), that the AI
extraction is correct, or that the weather data is accurate.
