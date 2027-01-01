# Stator · SN11

Stator (Bittensor SN11) is an open compute marketplace for AI agents, offering verified sandboxes and GPUs on demand.

SN11 is confidential infrastructure for recursive self-improvement on Bittensor (see `docs/about.md`).
This repository holds the subnet's design, the allocation statement spec, and the **validator**.

| Path | What |
|---|---|
| `docs/about.md`, `docs/incentive-mechanism.md` | Strategy and incentive mechanism (`pool-v3`, 2026-12-17) |
| `docs/v1-implementation.md` | What v1 actually implements, and how it maps to the mechanism |
| `docs/validator.md` | Running a validator |
| `spec/statement-v1.md` | The signed allocation statement: format, normative derivation, rails |
| `spec/vectors/` | Golden vectors shared with the TypeScript settlement (`trajrl-provider`) |
| `stator_validator/` | The validator |
| `scripts/gen_vectors.py` | Regenerates the vectors from the reference derivation |

Stator was TrajRL until January 2027. The former names still work and need no change: the commands `trajrl-validator` and `trajrl-health`, `python -m trajrl_validator.verify`, every `TRAJRL_*` variable (a `STATOR_*` variable wins when both are set), `https://provider.trajrl.com`, and an existing `/var/lib/trajrl`.

## v1 in one paragraph

Settlement is **deterministic and verifiable**. The provider site (`trajrl-provider`) splits the miners' emission in
proportion to verified unit-hours (rule `pool-v1`), deducts penalties and carried debt, recycles the rounding dust and
penalties to the owner hotkey, and signs one statement per native tempo with the master key.
Validators **verify** it independently. They check the master signature, **re-derive every number** from the statement's
own line items with integer math, check the rails against values they pin locally, and submit the
weights. If anything fails, they keep the last vector they landed (or recycle 100% to the owner).
Eleven's agent allocation has a slot in the statement (`allocation`), empty in v1.

## Validator quick start

```bash
uv venv && uv pip install -e '.[chain,dev]'
pytest                                   # 63 tests, includes the shared golden vectors

export STATOR_WALLET=my-wallet STATOR_HOTKEY=my-hotkey
export STATOR_MASTER_HOTKEY=5F4xLB3qWEG93R2tvyjMBz968k7REBsE2qphnTnHfHSaH9F6   # SN11 production, docs/validator.md "Published hotkeys"
export STATOR_OWNER_HOTKEY=5ECzcM7sixWNEeD6RbpeEHW1YcYMFejwHuvDBgQxVSjGyrMS
export STATOR_API=https://provider.stator.io
stator-validator --once --dry-run        # verify + re-derive + log the vector, no chain write
stator-validator                         # run
```

Or with Docker: `docker compose -f docker/docker-compose.validator.yml up -d`. Details in `docs/validator.md`.

## Check any statement yourself

```bash
curl -s https://provider.stator.io/api/subnet/v1/tempo/1234 > t.json
curl -s https://provider.stator.io/api/subnet/v1/tempo/1233 > prev.json
STATOR_MASTER_HOTKEY=5F4xLB3qWEG93R2tvyjMBz968k7REBsE2qphnTnHfHSaH9F6 python -m stator_validator.verify t.json --prev prev.json
```
