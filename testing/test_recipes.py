"""Run each recipe against the vulnerable and the fixed app, then show what the responses hid.

Both recipes pass on the vulnerable app: every response is a 200. The last two
tests send one HTTP request each to the app, served locally, and show that the
same endpoints start a shell command and unpickle a call. That gap is why the
recipes are meant to run under es-python (see README.md).
"""

import base64
import os
import pickle
import subprocess
import sys
from pathlib import Path

import httpx

RECIPES = Path(__file__).resolve().parent / "recipes"
sys.path.insert(0, str(RECIPES))

import local_server  # noqa: E402

MARKER = os.path.join(os.environ.get("TMPDIR") or "/tmp", "testing-example-owned")


def run_recipe(test_file: str, app: str):
    env = dict(os.environ, APP=app)
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", test_file],
        cwd=RECIPES, env=env, capture_output=True, text=True,
    )


def test_both_fuzz_recipes_pass_on_the_vulnerable_app():
    """The responses alone look fine."""
    for recipe in ("test_api_fuzz_schemathesis.py", "test_pickle_property_hypothesis.py"):
        done = run_recipe(recipe, "vulnerable_app")
        assert done.returncode == 0, done.stdout[-2000:]


def test_both_fuzz_recipes_pass_on_the_fixed_app():
    for recipe in ("test_api_fuzz_schemathesis.py", "test_pickle_property_hypothesis.py"):
        done = run_recipe(recipe, "fixed_app")
        assert done.returncode == 0, done.stdout[-2000:]


def test_a_request_value_reaches_the_shell_on_the_vulnerable_app_only():
    folder = f"reports; echo owned > {MARKER}"
    if os.path.exists(MARKER):
        os.remove(MARKER)
    assert httpx.get(local_server.start("fixed_app") + "/disk", params={"folder": folder}).status_code == 422
    assert not os.path.exists(MARKER)
    assert httpx.get(local_server.start("vulnerable_app") + "/disk", params={"folder": folder}).status_code == 200
    assert os.path.exists(MARKER)       # a 200, and the command ran
    os.remove(MARKER)


class _Call:
    """Pickles to "call this function with these arguments" (what an attacker sends)."""

    def __reduce__(self):
        return (Path.touch, (Path(MARKER),))


def test_a_posted_pickle_is_loaded_on_the_vulnerable_app_only():
    blob = base64.b64encode(pickle.dumps(_Call())).decode()
    if os.path.exists(MARKER):
        os.remove(MARKER)
    assert httpx.post(local_server.start("fixed_app") + "/session", json={"blob": blob}).json() == {"restored": False}
    assert not os.path.exists(MARKER)
    assert httpx.post(local_server.start("vulnerable_app") + "/session", json={"blob": blob}).status_code == 200
    assert os.path.exists(MARKER)       # a 200, and the pickled call ran
    os.remove(MARKER)
