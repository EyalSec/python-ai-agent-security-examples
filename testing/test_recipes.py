"""Run each recipe the way its docstring says, against the vulnerable and the fixed app.

A recipe is only worth documenting if it fails on the bug and passes on the
fix, so that is what is asserted here.
"""

import os
import subprocess
import sys
from pathlib import Path

RECIPES = Path(__file__).resolve().parent / "recipes"
GUARD = ["--eyalsec-guard-block=command,deserialization", "--eyalsec-guard-allow-command", "^du$"]


def run_recipe(test_file: str, app: str, *options: str):
    env = dict(os.environ, APP=app)
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", test_file, *options],
        cwd=RECIPES, env=env, capture_output=True, text=True,
    )


def test_schemathesis_run_fails_on_the_command_injection_with_the_guard_report():
    done = run_recipe("test_api_fuzz_schemathesis.py", "vulnerable_app", *GUARD)
    assert done.returncode == 1, done.stdout[-2000:]
    assert "test_api[GET /disk]" in done.stdout
    assert "eyalsec-guard blocked command: /bin/sh -c du -s" in done.stdout
    assert "BLOCKED" in done.stdout


def test_schemathesis_run_passes_on_the_fixed_app():
    done = run_recipe("test_api_fuzz_schemathesis.py", "fixed_app", *GUARD)
    assert done.returncode == 0, done.stdout[-2000:]
    # the fixed app still runs `du`, as an allowed program with an argument list
    assert "du -s -- reports" in done.stdout and "BLOCKED" not in done.stdout


def test_hypothesis_property_fails_on_the_pickle_load_with_the_guard_report():
    done = run_recipe("test_pickle_property_hypothesis.py", "vulnerable_app", *GUARD)
    assert done.returncode == 1, done.stdout[-2000:]
    assert "eyalsec-guard blocked deserialization: builtins." in done.stdout
    assert "pickle.dumps(_Call(" in done.stdout   # the falsifying input Hypothesis prints


def test_hypothesis_property_passes_on_the_fixed_app():
    done = run_recipe("test_pickle_property_hypothesis.py", "fixed_app", *GUARD)
    assert done.returncode == 0, done.stdout[-2000:]


def test_without_the_guard_the_same_fuzz_runs_pass_on_the_vulnerable_app():
    """Why the guard is needed: the responses alone look fine."""
    for recipe in ("test_api_fuzz_schemathesis.py", "test_pickle_property_hypothesis.py"):
        done = run_recipe(recipe, "vulnerable_app")
        assert done.returncode == 0, done.stdout[-2000:]
