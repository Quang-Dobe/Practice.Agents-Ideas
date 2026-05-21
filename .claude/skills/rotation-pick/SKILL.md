---
name: rotation-pick
description: Pick today's domain from rotation order. Pure function over state file + config.
---

# rotation-pick

## Inputs
- `state/rotation-state.json` — current state (last_index, timestamps).
- `config/rotation.yml` — domain order, cadence.

## Behavior
Returns the next domain in the rotation order. If `last_index == -1`, returns the first entry. Wraps around at the end.

The rotation index does NOT advance here. Advancement happens post-merge via the `on-merge-update-state.yml` GitHub Action.

## Usage from agent
```bash
python .claude/skills/rotation-pick/rotation_pick.py state/rotation-state.json config/rotation.yml
```

Outputs JSON: `{"domain": "fintech", "index": 0}`.

## Tests
`pytest .claude/skills/rotation-pick/tests/`
