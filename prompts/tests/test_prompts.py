"""
Basic tests for the prompts YAML file.

These tests ensure that the file is valid YAML and that certain sample
prompt IDs exist.  Additional functional tests can be added in this
directory to validate prompt behavior.
"""

import yaml
from pathlib import Path


def test_prompts_yaml_valid():
    """Ensure the prompts YAML file loads correctly and has expected IDs."""
    # Compute path to prompts.yaml relative to this test file
    path = Path(__file__).resolve().parents[1] / "prompts.yaml"
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    assert isinstance(data, dict)
    # Check that some known prompts are present
    assert "movie_sentiment" in data
    assert "pizza_parser" in data