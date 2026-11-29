#!/usr/bin/env python3
"""Outturn open verifier (outturn-record).

Checks that the published Outturn record has not changed since it was anchored
on Polygon Amoy. Python standard library only: no packages to install.

Commands (run from the repository root):
  python3 verify/verify.py all                 verify every anchoring in anchors/
  python3 verify/verify.py all --offline       same, without asking the blockchain
  python3 verify/verify.py prove MANIFEST ID   print a stand-alone proof for one leaf
  python3 verify/verify.py check-proof PROOF   check one leaf from its proof alone
  python3 verify/verify.py build ...           build a manifest (used by the anchoring job)

How the master fingerprint (Merkle root) is made: see RECIPE below. It is also
written into every manifest, so the rules travel with the record.

Licence: MIT (see LICENSE). Copyright (c) 2026 OnToken, LLC.
"""
import argparse
import csv
import datetime
import glob
import hashlib
import json
import os
import secrets
import sys
import urllib.request

FORMAT = "outturn-anchor-manifest/1"
TX_FORMAT = "outturn-anchor-tx/1"
PROOF_FORMAT = "outturn-leaf-proof/1"
LABEL = b"OUTTURN-I9-v1"
CHAIN = {
    "name": "Polygon Amoy (testnet)",
    "chain_id": 80002,
    "anchoring_address": "0x036927893a7517b3C6c116427075Ed4DC84f4001",
    "label": LABEL.decode("ascii"),
    "explorer": "https://amoy.polygonscan.com",
}
DEFAULT_RPC = "https://polygon-amoy-bor-rpc.publicnode.com"
RECIPE = {
    "content_hash": "SHA-256. type 'file': the file's bytes. Other types: canonical JSON of the content "
                    "(UTF-8, keys sorted, no spaces: separators ',' and ':', non-ASCII kept as is).",
    "csv_row": "The row as an object {column name: text exactly as in the file}; key_column identifies the row.",
    "json_without_fields": "The JSON file's top-level object without its 'fields' member.",
    "json_field": "The element of the file's 'fields' list whose 'id' equals key.",
    "leaf_hash": "SHA-256( 0x00 || salt (32 bytes) || SHA-256(id as UTF-8) || content_hash (32 bytes) )",
    "node_hash": "SHA-256( 0x01 || left (32 bytes) || right (32 bytes) )",
    "order": "Leaves sorted by id (Unicode code point order); paired left to right, level by level.",
    "odd_node": "An unpaired last node moves up to the next level unchanged (never duplicated).",
    "on_chain": "Transaction from the anchoring address to itself; input data = ASCII label followed by the 32-byte root.",
}
REFERENCES = {
    "sma_monitoring_api_build_1_48_swagger_v1_normalised_sha256":
        "6ac3071bcde7c6e85cfdad72bcbecf690e3fa39821c2e4bb41a8239d2d8a3cda",
    "i5_extraction_record_canonical_sha256":
        "94e39298c0dfc351b62d2ae790106fad9fd41e03884423069a3f49bce4fed08b",
}
ROW_TYPES = {"csv_row", "json_without_fields", "json_field"}


class VerifyError(Exception):
    pass


# ---------------------------------------------------------------- hashing

def sha256(b):
    return hashlib.sha256(b).digest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def leaf_hash(leaf_id, salt_hex, content_hex):
    salt = bytes.fromhex(salt_hex)
    content = bytes.fromhex(content_hex)
    if len(salt) != 32 or len(content) != 32:
        raise VerifyError(f"{leaf_id}: salt and content hash must be 32 bytes each")
    return sha256(b"\x00" + salt + sha256(leaf_id.encode("utf-8")) + content)


def node_hash(left, right):
    return sha256(b"\x01" + left + right)


def merkle_levels(leaf_hashes):
    if not leaf_hashes:
        raise VerifyError("no leaves")
    levels = [list(leaf_hashes)]
    while len(levels[-1]) > 1:
        cur, nxt = levels[-1], []
        for i in range(0, len(cur) - 1, 2):
            nxt.append(node_hash(cur[i], cur[i + 1]))
        if len(cur) % 2:
            nxt.append(cur[-1])
        levels.append(nxt)
    return levels


def merkle_root(leaf_hashes):
    return merkle_levels(leaf_hashes)[-1][0]


def merkle_proof(leaf_hashes, index):
    path = []
    for level in merkle_levels(leaf_hashes)[:-1]:
        sib = index ^ 1
        if sib < len(level):
            path.append({"side": "left" if sib < index else "right", "hash": level[sib].hex()})
        index //= 2
    return path


def root_from_proof(leaf, path):
    h = leaf
    for step in path:
        s = bytes.fromhex(step["hash"])
        h = node_hash(s, h) if step["side"] == "left" else node_hash(h, s)
    return h


# ---------------------------------------------------------------- content

def content_of(repo, leaf):
    """Return (content_hash_hex, content_object_or_None) from the files in repo."""
    t, path = leaf["type"], os.path.join(repo, leaf["source"])
    if not os.path.isfile(path):
        raise VerifyError(f"missing file {leaf['source']}")
    if t == "file":
        with open(path, "rb") as fh:
            return sha256(fh.read()).hex(), None
    if t == "csv_row":
        with open(path, newline="", encoding="utf-8") as fh:
            rows = [r for r in csv.DictReader(fh) if r.get(leaf["key_column"]) == leaf["key"]]
        if len(rows) != 1:
            raise VerifyError(f"{leaf['source']}: {len(rows)} rows with {leaf['key_column']} = {leaf['key']}")
        obj = rows[0]
    elif t in ("json_without_fields", "json_field"):
        with open(path, "rb") as fh:
            data = json.loads(fh.read())
        if t == "json_without_fields":
            obj = {k: v for k, v in data.items() if k != "fields"}
        else:
            items = [f for f in data.get("fields", []) if f.get("id") == leaf["key"]]
            if len(items) != 1:
                raise VerifyError(f"{leaf['source']}: {len(items)} fields with id {leaf['key']}")
            obj = items[0]
    else:
        raise VerifyError(f"unknown leaf type {t}")
    return sha256(canonical(obj)).hex(), obj


# ---------------------------------------------------------------- manifests

def load_json(path):
    with open(path, "rb") as fh:
        return json.loads(fh.read())


def manifests(repo):
    out = []
    for p in sorted(glob.glob(os.path.join(repo, "anchors", "[0-9]*.json"))):
        if p.endswith(".tx.json"):
            continue
        out.append((os.path.relpath(p, repo).replace(os.sep, "/"), load_json(p)))
    return out


def sorted_leaf_hashes(m):
    leaves = m["leaves"]
    ids = [l["id"] for l in leaves]
    if ids != sorted(ids):
        raise VerifyError("leaves are not sorted by id")
    if len(set(ids)) != len(ids):
        raise VerifyError("duplicate leaf id")
    return [leaf_hash(l["id"], l["salt"], l["sha256"]) for l in leaves]


def rpc(url, method, params):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json",
                                                          "User-Agent": "outturn-verify/1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.loads(r.read())
    if out.get("error"):
        raise VerifyError(f"RPC {method}: {out['error']}")
    return out.get("result")


def check_chain(rpc_url, m, txrec):
    """Compare the transaction on the chain with the manifest root. Returns list of problems."""
    problems = []
    tx = rpc(rpc_url, "eth_getTransactionByHash", [txrec["transaction_hash"]])
    if not tx:
        return [f"transaction {txrec['transaction_hash']} not found via {rpc_url}"]
    rc = rpc(rpc_url, "eth_getTransactionReceipt", [txrec["transaction_hash"]])
    addr = m["chain"]["anchoring_address"].lower()
    expected_input = "0x" + (LABEL + bytes.fromhex(m["root"])).hex()
    if int(tx.get("chainId", "0x0"), 16) != m["chain"]["chain_id"]:
        problems.append(f"chain id {tx.get('chainId')} is not {m['chain']['chain_id']}")
    if (tx.get("from") or "").lower() != addr:
        problems.append(f"sent from {tx.get('from')}, not the anchoring address")
    if (tx.get("to") or "").lower() != addr:
        problems.append(f"sent to {tx.get('to')}, not the anchoring address")
    if (tx.get("input") or "").lower() != expected_input:
        problems.append("input data on chain is not label + root")
    if not rc or rc.get("status") != "0x1":
        problems.append("transaction did not succeed")
    if int(tx.get("blockNumber") or "0x0", 16) != txrec["block_number"]:
        problems.append(f"block {tx.get('blockNumber')} differs from the record ({txrec['block_number']})")
    return problems


def verify_all(repo, rpc_url, offline):
    ms = manifests(repo)
    if not ms:
        print("No manifests in anchors/.")
        return False
    latest_by_id = {}
    for name, m in ms:
        for l in m["leaves"]:
            latest_by_id[l["id"]] = name
    ok_all = True
    prev = None
    for name, m in ms:
        print(f"\n=== {name}  (root {m['root'][:16]}..., {len(m['leaves'])} leaves)")
        problems = []
        if m.get("format") != FORMAT:
            problems.append(f"unknown format {m.get('format')}")
        want_prev = None if prev is None else {"file": prev[0], "root": prev[1]["root"]}
        if m.get("previous") != want_prev:
            problems.append(f"'previous' should be {want_prev}")
        # 1. the manifest's own arithmetic
        try:
            if merkle_root(sorted_leaf_hashes(m)).hex() != m["root"]:
                problems.append("root does not match the leaves listed in the manifest")
        except VerifyError as e:
            problems.append(str(e))
        # 2. each leaf against the published files
        npass = nsup = 0
        for l in m["leaves"]:
            if l["type"] in ROW_TYPES and "content" in l and sha256(canonical(l["content"])).hex() != l["sha256"]:
                problems.append(f"{l['id']}: content stored in the manifest does not match its sha256")
            superseded = latest_by_id[l["id"]] != name
            try:
                h, _ = content_of(repo, l)
            except VerifyError as e:
                h = None
                err = str(e)
            if h == l["sha256"]:
                npass += 1
            elif superseded and l["type"] in ROW_TYPES:
                nsup += 1
                print(f"  SUPERSEDED  {l['id']}  (later value anchored in {latest_by_id[l['id']]}; "
                      f"this value is kept in the manifest)")
            else:
                problems.append(f"FAIL {l['id']}: " + ("published content differs" if h else err))
        print(f"  leaves matching the published files: {npass} of {len(m['leaves'])}"
              + (f"; superseded: {nsup}" if nsup else ""))
        # 3. the blockchain
        txp = os.path.join(repo, name[:-5] + ".tx.json")
        if not os.path.isfile(txp):
            problems.append("no .tx.json: this manifest has not been anchored")
        else:
            txrec = load_json(txp)
            mh = sha256(open(os.path.join(repo, name), "rb").read()).hex()
            if txrec.get("manifest_sha256") != mh or txrec.get("root") != m["root"]:
                problems.append(".tx.json does not belong to this manifest")
            elif offline:
                print(f"  chain: skipped (--offline); transaction {txrec['transaction_hash']}")
            else:
                try:
                    cp = check_chain(rpc_url, m, txrec)
                except Exception as e:  # network trouble is reported, not hidden
                    cp = [f"could not reach {rpc_url}: {e}"]
                problems += cp
                if not cp:
                    print(f"  chain: root found in transaction {txrec['transaction_hash']} "
                          f"(block {txrec['block_number']}) from {m['chain']['anchoring_address']}")
        for p in problems:
            print("  " + p)
        print("  RESULT: " + ("PASS" if not problems else "FAIL"))
        ok_all = ok_all and not problems
        prev = (name, m)
    print("\nOVERALL: " + ("PASS" if ok_all else "FAIL"))
    return ok_all


# ---------------------------------------------------------------- proofs

def prove(repo, manifest_rel, leaf_id):
    m = load_json(os.path.join(repo, manifest_rel))
    hashes = sorted_leaf_hashes(m)
    idx = [l["id"] for l in m["leaves"]].index(leaf_id)
    l = m["leaves"][idx]
    txp = os.path.join(repo, manifest_rel[:-5] + ".tx.json")
    tx = load_json(txp) if os.path.isfile(txp) else {}
    return {"format": PROOF_FORMAT, "manifest": manifest_rel, "root": m["root"],
            "leaf": l, "path": merkle_proof(hashes, idx),
            "chain": m["chain"], "transaction_hash": tx.get("transaction_hash")}


def check_proof(proof, repo, content_file, rpc_url, offline):
    l = proof["leaf"]
    if content_file:  # the item itself, supplied separately (file leaves)
        with open(content_file, "rb") as fh:
            h = sha256(fh.read()).hex()
    elif "content" in l:  # row and field leaves carry their (public) content in the proof
        h = sha256(canonical(l["content"])).hex()
    else:
        h, _ = content_of(repo, l)
    print(f"leaf {l['id']}: content {'matches' if h == l['sha256'] else 'DOES NOT match'} its fingerprint")
    root = root_from_proof(leaf_hash(l["id"], l["salt"], h), proof["path"]).hex()
    ok = root == proof["root"]
    print(f"proof path gives root {root[:16]}... : {'matches' if ok else 'DOES NOT match'} the anchored root")
    if ok and not offline and proof.get("transaction_hash"):
        m = {"chain": proof["chain"], "root": proof["root"]}
        tx = rpc(rpc_url, "eth_getTransactionByHash", [proof["transaction_hash"]])
        cp = check_chain(rpc_url, m, {"transaction_hash": proof["transaction_hash"],
                                      "block_number": int(tx["blockNumber"], 16)}) if tx else ["transaction not found"]
        for p in cp:
            print("chain: " + p)
        ok = ok and not cp
        if not cp:
            print(f"chain: root found in transaction {proof['transaction_hash']}")
    print("RESULT: " + ("PASS" if ok else "FAIL"))
    return ok


# ---------------------------------------------------------------- building (anchoring job)

def spec(leaf_id, t, source, key=None, key_column=None):
    d = {"id": leaf_id, "type": t, "source": source}
    if key is not None:
        d["key"] = key
    if key_column is not None:
        d["key_column"] = key_column
    return d


def one(repo, pattern):
    found = sorted(glob.glob(os.path.join(repo, pattern)))
    if len(found) != 1:
        raise VerifyError(f"expected exactly one file for {pattern}, found {len(found)}")
    return os.path.relpath(found[0], repo).replace(os.sep, "/")


def csv_keys(repo, rel, col):
    with open(os.path.join(repo, rel), newline="", encoding="utf-8") as fh:
        return [r[col] for r in csv.DictReader(fh)]


def period_specs(repo, months, years):
    out = []
    for mo in months:
        out.append(spec(f"file:data/delivered/hourly/delivered_{mo}.csv", "file",
                        f"data/delivered/hourly/delivered_{mo}.csv"))
        out.append(spec(f"row:data/delivered/delivered_monthly.csv#{mo}", "csv_row",
                        "data/delivered/delivered_monthly.csv", mo, "month"))
        out.append(spec(f"row:data/results/results_monthly.csv#{mo}", "csv_row",
                        "data/results/results_monthly.csv", mo, "month"))
    for y in years:
        out.append(spec(f"row:data/results/results_annual.csv#{y}", "csv_row",
                        "data/results/results_annual.csv", y, "year"))
    return out


def launch_specs(repo):
    files = ["data/baseline/plant_config.json", "data/baseline/baseline.json",
             "data/baseline/contract_schedule.csv", "ppa/ppa.pdf", "ppa/ppa_meta.json",
             one(repo, "runs/*.json"), one(repo, "review/*.json"), "data/delivered/event_script.json"]
    out = [spec(f"file:{f}", "file", f) for f in files]
    out.append(spec("i5:meta", "json_without_fields", "extraction_record.json"))
    for fid in [f["id"] for f in load_json(os.path.join(repo, "extraction_record.json"))["fields"]]:
        out.append(spec(f"i5:field:{fid}", "json_field", "extraction_record.json", fid))
    months = csv_keys(repo, "data/delivered/delivered_monthly.csv", "month")
    years = csv_keys(repo, "data/results/results_annual.csv", "year")
    return out + period_specs(repo, months, years)


def next_specs(repo):
    """Leaves for a monthly anchoring: new months, plus annual rows whose content changed."""
    ms = manifests(repo)
    anchored = {}
    for _, m in ms:
        for l in m["leaves"]:
            anchored[l["id"]] = l["sha256"]
    months = [mo for mo in csv_keys(repo, "data/delivered/delivered_monthly.csv", "month")
              if f"row:data/delivered/delivered_monthly.csv#{mo}" not in anchored]
    years = []
    for y in csv_keys(repo, "data/results/results_annual.csv", "year"):
        lid = f"row:data/results/results_annual.csv#{y}"
        h, _ = content_of(repo, spec(lid, "csv_row", "data/results/results_annual.csv", y, "year"))
        if anchored.get(lid) != h:
            years.append(y)
    return period_specs(repo, months, years)


def build(repo, name, kind, created_utc):
    ms = manifests(repo)
    if kind == "launch" and ms:
        raise VerifyError("anchors/ already has manifests: a launch manifest must be the first")
    if kind == "next" and not ms:
        raise VerifyError("no earlier manifest: use --kind launch")
    specs = launch_specs(repo) if kind == "launch" else next_specs(repo)
    if not specs:
        return None
    if kind == "launch":
        c = sha256(canonical(load_json(os.path.join(repo, "extraction_record.json")))).hex()
        if c != REFERENCES["i5_extraction_record_canonical_sha256"]:
            raise VerifyError("extraction_record.json is not the reviewed I5 (canonical hash differs)")
    leaves = []
    for s in sorted(specs, key=lambda d: d["id"]):
        h, obj = content_of(repo, s)
        l = dict(s, sha256=h, salt=secrets.token_bytes(32).hex())
        if obj is not None:
            l["content"] = obj
        leaves.append(l)
    seq = len(ms) + 1
    m = {"format": FORMAT, "sequence": seq, "name": name, "created_utc": created_utc,
         "recipe": RECIPE, "chain": CHAIN, "references": REFERENCES,
         "previous": None if not ms else {"file": ms[-1][0], "root": ms[-1][1]["root"]},
         "leaves": leaves}
    m["root"] = merkle_root(sorted_leaf_hashes(m)).hex()
    rel = f"anchors/{seq:04d}_{name}.json"
    os.makedirs(os.path.join(repo, "anchors"), exist_ok=True)
    with open(os.path.join(repo, rel), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(m, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    return rel


# ---------------------------------------------------------------- command line

def main(argv=None):
    ap = argparse.ArgumentParser(description="Outturn open verifier")
    ap.add_argument("--repo", default=".", help="repository root (default: current folder)")
    ap.add_argument("--rpc", default=DEFAULT_RPC, help=f"Amoy JSON-RPC endpoint (default {DEFAULT_RPC})")
    ap.add_argument("--offline", action="store_true", help="skip the blockchain check")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("all")
    p = sub.add_parser("prove")
    p.add_argument("manifest")
    p.add_argument("leaf_id")
    p = sub.add_parser("check-proof")
    p.add_argument("proof")
    p.add_argument("--content", help="the item's own file (file leaves), e.g. a downloaded ppa.pdf")
    p = sub.add_parser("build")
    p.add_argument("--kind", choices=["launch", "next"], required=True)
    p.add_argument("--name", required=True)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "all":
            return 0 if verify_all(a.repo, a.rpc, a.offline) else 1
        if a.cmd == "prove":
            print(json.dumps(prove(a.repo, a.manifest, a.leaf_id), indent=1))
            return 0
        if a.cmd == "check-proof":
            return 0 if check_proof(load_json(a.proof), a.repo, a.content, a.rpc, a.offline) else 1
        if a.cmd == "build":
            now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            rel = build(a.repo, a.name, a.kind, now)
            print(rel if rel else "NOTHING_NEW")
            return 0
    except VerifyError as e:
        print("ERROR: " + str(e))
        return 2


if __name__ == "__main__":
    sys.exit(main())
