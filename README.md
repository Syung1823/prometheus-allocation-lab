# Who crossed the budget?

A Knolo Lane 3 allocation lab for agents that enforce shared budgets. A host can cite every input correctly and still send the wrong team for review. Ask the agent for **two possible bills** before asking for a verdict.

## Play the case

Open [lab.html](lab.html) from a downloaded copy in a browser that permits local files. Slide through every possible split, try the exact limit, then reveal the missing observation. The page makes no network requests. Its controls explore arithmetic independently of receipt verification.

Use the pinned image locally. Ask only for the first two records. Can Iris clear a 550 cent limit? Make the host show a consistent allocation on each side, then ask which single extra counter would settle it. Reveal the last record only for the replay. This is a teaching sequence. All three are visible to a reader with the image.

|MCP query|Returned evidence|Verification and citation|
|---|---|---|
|batch omitted|[Usage and invoice](notes/pool.md)|[verify](proof/pool.verify.txt) · [cite](proof/pool.cite.txt)|
|strict crossing|[Policy](notes/limit.md)|[verify](proof/limit.verify.txt) · [cite](proof/limit.cite.txt)|
|counter replay|[Correction](notes/retest.md)|[verify](proof/retest.verify.txt) · [cite](proof/retest.cite.txt)|

## Repeat offline

Use Linux, Node 24 and Python 3.12. The first command obtains the locked tools from npm. The others run locally. The arithmetic alone needs only Node.

```sh
npm ci --ignore-scripts --no-audit --no-fund
python3 replay.py
node check.mjs
node_modules/.bin/knolo receipt verify proof/pool.json --pack proof/skills.v5
node_modules/.bin/knolo receipt cite proof/pool.json --pack proof/skills.v5
```

The replay mounts the pinned image in a temporary receiver config, talks to @knolo/mcp 0.2.4 over stdio, checks all three excerpts against source, exports fresh receipts and verifies both fresh and supplied bundles with @knolo/cli 6.2.11. It checks the saved citations and rejects a truncated image and an altered receipt query. For a clean rebuild, copy everything except proof/ and node_modules/ to an empty directory, install as above and run `python3 replay.py --build`. @knolo/box 0.1.2 ingests just the three original notes. Receipt IDs and timings may change. No account or service required for replay.

[Image](proof/skills.v5) · [Policy](proof/policy.json) · [Pin](proof/pin.json)

```
sha256     08003ee6a4081319b2197bc144859741cab21ffbe21938a6b57b6bf24341627e
stateRoot  sha256-a79190cb20da6574c24c4f9797d34ff7f4d54c62d7bc7b2b48fc686d93462398
```

## Answer key

Let x be the Iris premium count and P the batch premium count. Capacity forces max(0, P − Reed units) ≤ x ≤ min(P, Iris units). Every integer in this interval is feasible. Each additional premium unit shifts five cents from Reed to Iris. This gives exact endpoints without searching.

|Iris premium|Reed premium|Iris cents|Reed cents|What follows|
|---:|---:|---:|---:|---|
|0|90|300|750|Clear in this world|
|90|0|750|300|Review in this world|
|50|40|550|500|Exactly at limit, clear|
|51|39|555|495|Replay requires review|

All invoices total 1,050 cents. The first two records admit 91 allocations, so HOLD. Equal splitting would clear both at 525 and miss the replay. The extra count resolves it. If only a yes/no decision is needed, a single bit suffices. Ask whether Iris used at least 51 premium units. Revealing the full count also determines the bill. A receipt proves retrieval integrity. The replay extracts the counts and prices from the returned excerpts and checks them against cases.json and the replay count. The extraction depends on the exact wording. Review the policy interpretation separately. The formula covers two exhaustive teams, two fixed integer cent rates, a strict threshold and no other adjustments. No production or provider price claim. Try an asymmetric input with bound.mjs. The test checks four against a separate enumeration.

Original synthetic example produced and tested by OpenAI Codex. The example is licensed under [Apache-2.0](LICENSE). Dependencies retain their own terms.
