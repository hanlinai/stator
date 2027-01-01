# Running an SN11 validator (v1)

In v1 the allocation is computed by a deterministic, published derivation and signed once per tempo. Your
validator reproduces it independently from the statement's own line items: it refuses anything it cannot
reproduce and submits what it can.

## Every tick (default 60 s)

1. `GET {STATOR_API}/api/subnet/v1/tempo/latest`. The response is capped at 4 MiB.
2. **Verify.**
   - Recompute `sha256(result_json)`. It must equal `digest`.
   - Verify the **raw** sr25519 signature over `trajrl-sn11:tempo:v1:{netuid}:{tempo}:{digest}` against `STATOR_MASTER_HOTKEY`.
     The prefix `trajrl-sn11` is a protocol constant and does not follow the product's name.
   - The signer named in the payload is ignored.
3. **Refuse replays.** A tempo lower than the last one applied is never submitted.
4. **Re-derive** (rule `pool-v1`: the miners' pool split in proportion to verified unit-hours; with rails v3 the
   pool is 10% of the emission and the rest goes to the owner hotkey).
   `mechanism.derive(strip(result))` must reproduce the following exactly, using integer arithmetic:
   - the emission value
   - the pool price (`prices[].price_uusd` = pool × 1000 // total muh)
   - the bonus
   - every hotkey's base, bonus, gross and alloc
   - every coldkey's net and closing balance
   - the recycle amount
   - the u16 vector
5. **Check the rails** (`spec/statement-v1.md`):

   | Rail | Check |
   |---|---|
   | Rule | `rule_version` is `pool-v1` (anything else is refused) |
   | Constitution | Rails equal one of your pinned sets of rails |
   | Catalog only | Every paid spec is in the catalog and live |
   | Verified only | Only verified supply is paid |
   | No self-payment | Your `STATOR_TEAM_KEYS` are never paid |
   | Payout cap | Total payout respects the cap |
   | Ledger continuity | Each opening balance equals the previous tempo's closing balance (fetched and verified when not cached) |

6. **Decide:**
   1. A valid `allocation` (Eleven's, empty in v1) is submitted.
   2. Otherwise the valid baseline `weights` are submitted.
   3. Otherwise the last vector you landed is resubmitted.
   4. Otherwise 100% goes to the owner hotkey.
7. **Map hotkeys to uids on your own metagraph.** Weight held by hotkeys that are no longer registered moves to the owner uid, so the vector is never silently scaled up. The result is renormalised to exactly 65535.
8. **Submit.**
   - A new tempo is submitted at once. The same tempo is resubmitted every `STATOR_RESUBMIT_BLOCKS` (150) to stay inside `activity_cutoff`.
   - `ExtrinsicResponse.success` is read explicitly: bittensor 10.x responses are always truthy.
9. **Post a signed heartbeat** to `/api/subnet/v1/validator/heartbeat` every loop, signed with your own hotkey.
   - **What it carries:**
     - the release version (`STATOR_VALIDATOR_VERSION` when the image sets it, else the package's);
     - the tempo, digest and source;
     - the failures: rail failures, plus `set_weights:not-landed` when a submission did not land. A rate limit just after a restart is normal.
   - **A failing loop** still posts, with source `error` and `loop:<Exception>`.
   - **Where it shows:** the public roster `GET /api/subnet/v1/validators` lists every permitted validator as `reporting`, `stale` (more than 15 minutes old) or `silent`.

## Published hotkeys

SN11 production, since 2026-11-29 (https://provider.stator.io). Pin these from here, never from the provider API:

| | ss58 | |
|---|---|---|
| `STATOR_MASTER_HOTKEY` | `5F4xLB3qWEG93R2tvyjMBz968k7REBsE2qphnTnHfHSaH9F6` | signs every statement |
| `STATOR_OWNER_HOTKEY` | `5ECzcM7sixWNEeD6RbpeEHW1YcYMFejwHuvDBgQxVSjGyrMS` | the recycle target. It is the chain's `SubnetOwnerHotkey(11)`: check it there yourself |

`/api/subnet/v1/params` serves both too, for a cross-check only: a site that served another key would be refused by
the pin, which is the point of it.

**If the master key is rotated**, the new hotkey is published here first, then the site signs with it. Until a
validator pins the new value, its statements fail the signature check and the validator keeps its last vector
(or recycles 100% to the owner). If `SubnetOwnerHotkey(11)` changes on chain, the owner value here changes with it.

## Configuration

| Env | Default | |
|---|---|---|
| `STATOR_WALLET`, `STATOR_HOTKEY` | — | bittensor wallet names |
| `STATOR_MASTER_HOTKEY` | — | statement signer: pin the published value below |
| `STATOR_OWNER_HOTKEY` | — | recycle target: pin the published value below |
| `STATOR_API` | `https://provider.stator.io` | |
| `STATOR_NETUID` / `STATOR_NETWORK` | `11` / `finney` | |
| `STATOR_TEAM_KEYS` | empty | comma-separated hotkeys/coldkeys that must never be paid |
| `STATOR_PINNED_RAILS` | rails v2 and v3, both accepted: `[{"version": 2, "bonus_enabled": false, "bonus_budget_ppm": 100000, "bonus_cap_ppm": 200000}, {"version": 3, "miner_pool_ppm": 100000, "bonus_enabled": false, "bonus_budget_ppm": 100000, "bonus_cap_ppm": 200000}]` | JSON to override (one object, or a list of accepted objects), `off` to disable the constitution check. Leave it unset: release 1.1.0 accepts both, so you can update before the switch to rails v3. An earlier release refuses rails v3 and keeps resubmitting its last vector |
| `STATOR_POLL_S` | 60 | |
| `STATOR_RESUBMIT_BLOCKS` | 150 | must stay above `weights_rate_limit` |
| `STATOR_STATE_FILE`, `STATOR_HEARTBEAT_FILE` | `/var/lib/stator/…`, or the former `/var/lib/trajrl/…` where that directory exists | |
| `STATOR_DRY_RUN` | off | verify and log only |

Stator was TrajRL until January 2027. The former names still work and need no change: the commands `trajrl-validator` and `trajrl-health`, `python -m trajrl_validator.verify`, every `TRAJRL_*` variable (a `STATOR_*` variable wins when both are set), `https://provider.trajrl.com`, and an existing `/var/lib/trajrl`.

## What the validator cannot check

The validator recomputes everything derivable from the statement. It cannot independently verify the following:

- **Service records** (which intervals were verified). They are platform-signed evidence, and their hashes are in the statement's `inputs_digest`.
- **Incidents.**
- **Market source values.**

Penalties and debt only ever reduce payouts. Continuity catches debt being dropped or forgiven between tempos.
