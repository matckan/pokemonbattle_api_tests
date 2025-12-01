import yaml
from pathlib import Path

def load_yaml(filename):
    path = Path(__file__).parent.parent / "schemas" / filename
    with path.open() as file:
        return yaml.safe_load(file)

