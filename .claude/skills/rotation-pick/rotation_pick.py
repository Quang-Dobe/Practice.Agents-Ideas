import json
from pathlib import Path
import yaml


def pick_domain(state_path: Path, config_path: Path) -> dict:
    state = json.loads(Path(state_path).read_text(encoding="utf-8"))
    config = yaml.safe_load(Path(config_path).read_text(encoding="utf-8"))
    order = config["order"]
    next_index = (state["last_index"] + 1) % len(order)
    return {"domain": order[next_index], "index": next_index}


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        print("usage: rotation_pick.py <state-path> <config-path>", file=sys.stderr)
        sys.exit(2)
    result = pick_domain(Path(sys.argv[1]), Path(sys.argv[2]))
    print(json.dumps(result))
