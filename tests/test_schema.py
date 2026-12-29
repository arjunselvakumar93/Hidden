import json
from pathlib import Path
from services.events import Event


def test_generated_schema_matches_versioned_artifact():
    expected = json.loads(
        (Path(__file__).parents[1] / "schemas/event-v1.json").read_text(
            encoding="utf-8"
        )
    )
    assert expected == Event.model_json_schema()
