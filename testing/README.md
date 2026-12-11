# How do I fuzz a Python web app, and find security bugs with pytest?

Let a fuzzer generate the inputs and let a runtime guard judge what each input reached. These recipes, by [EyalSec](https://eyalsec.com), run [Schemathesis](https://schemathesis.readthedocs.io/) and [Hypothesis](https://hypothesis.readthedocs.io/) against a FastAPI app while the pytest plugin of [eyalsec-guard](https://github.com/EyalSec/eyalsec-guard) is on. A generated input that makes the app start a shell or unpickle a class fails the test with the guard's record, even when the HTTP response looks fine.

Thank you to the Schemathesis, Hypothesis, FastAPI and OWASP ZAP maintainers; the recipes use their tools as documented.

```bash
pip install -r requirements.txt
pytest test_recipes.py     # runs every recipe against the vulnerable and the fixed app
```

| File | What it is |
|---|---|
| [`vulnerable_app.py`](vulnerable_app.py) | FastAPI app with a shell command built from a query parameter and a `pickle.loads` on a posted value |
| [`fixed_app.py`](fixed_app.py) | The same API with both fixed |
| [`recipes/test_api_fuzz_schemathesis.py`](recipes/test_api_fuzz_schemathesis.py) | Recipe 1: API fuzzing from the OpenAPI schema |
| [`recipes/test_pickle_property_hypothesis.py`](recipes/test_pickle_property_hypothesis.py) | Recipe 2: a property test |
| [`test_recipes.py`](test_recipes.py) | Checks each recipe fails on the bug and passes on the fix |

## Recipe 1: Schemathesis API fuzzing with the guard on

```bash
cd recipes
pytest test_api_fuzz_schemathesis.py \
    --eyalsec-guard-block=command,deserialization --eyalsec-guard-allow-command '^du$'
```

The test is the standard Schemathesis one:

```python
schema = schemathesis.openapi.from_asgi("/openapi.json", app)

@schema.parametrize()
def test_api(case):
    case.call_and_validate(checks=[not_a_server_error])
```

On the vulnerable app, `GET /disk` fails:

```text
eyalsec_guard.GuardBlocked: eyalsec-guard blocked command: /bin/sh -c du -s reports
...
================================ eyalsec-guard =================================
  test_api_fuzz_schemathesis.py::test_api[GET /disk]
    command         /bin/sh -c du -s reports  BLOCKED
FAILED test_api_fuzz_schemathesis.py::test_api[GET /disk] - eyalsec_guard.GuardBlocked: ...
```

The endpoint puts a request value on a shell command line, and the guard fails the test on the first request that reaches the shell. On the fixed app, which runs `du` with an argument list, the same run passes and the summary lists each `du -s -- <folder>` it started. The guard adds the part a response cannot carry: with its options left out, every response of the vulnerable app is a 200 and the run passes.

## Recipe 2: a Hypothesis property test with the guard on

```bash
cd recipes
pytest test_pickle_property_hypothesis.py --eyalsec-guard-block=command,deserialization
```

The property is an ordinary one: whatever a client posts, `/session` answers 200. Hypothesis is given a strategy that includes real pickles. The response assertion holds for all of them; the guard fails the test at the unpickling:

```text
eyalsec_guard.GuardBlocked: eyalsec-guard blocked deserialization: builtins.len
Falsifying example: test_session_endpoint_never_fails(
    blob=(lambda f: pickle.dumps(_Call(f, 'x')))(len),
)
```

## Recipe 3: OWASP ZAP against an app under the guard

These are commands to run on your own machine; this repository's CI does not run ZAP.

```bash
# terminal 1: the app under the guard, one JSON line per risky operation
python -m eyalsec_guard --log guard.jsonl -m uvicorn vulnerable_app:app --port 8000

# terminal 2: ZAP baseline scan (spider and passive checks), official image
docker run --rm --network host -v "$(pwd):/zap/wrk/:rw" ghcr.io/zaproxy/zaproxy:stable \
    zap-baseline.py -t http://127.0.0.1:8000 -r zap-baseline.html

# or the API scan, which imports the OpenAPI schema and sends attack payloads
docker run --rm --network host -v "$(pwd):/zap/wrk/:rw" ghcr.io/zaproxy/zaproxy:stable \
    zap-api-scan.py -t http://127.0.0.1:8000/openapi.json -f openapi -r zap-api.html

# afterwards: what the scan made the app do
grep '"category": "command"' guard.jsonl
```

ZAP reports what it could tell from the responses. `guard.jsonl` adds what the scan's requests reached inside the app, each with the line of code: a payload such as `reports;sleep 15` shows up as the command `/bin/sh -c du -s reports;sleep 15` at `vulnerable_app.py:25 in disk`, whether or not the response gave it away.

## How do I run security checks while my Python tests run?

Add the plugin options to the pytest command you already have:

```bash
pytest --eyalsec-guard                                # list risky operations per test
pytest --eyalsec-guard-block=command,code,network     # fail a test that performs one
```

## Run the same tests under es-python

```bash
es-python -m pytest
```

The guard tells you a test reached a command or a pickle load. es-python also tells you that the fuzzer's input is what reached it: each event in your dashboard shows the source (the request parameter or body), the sink and the call path, so a fuzz run or a ZAP scan ends with a list of proven flows. es-python is runtime application self-protection (RASP) and interactive application security testing (IAST) for Python, made by EyalSec. Guides: [Security testing for Python](https://eyalsec.com/docs/python-security-testing), [FastAPI runtime security](https://eyalsec.com/docs/fastapi-runtime-security). Start: [Quick start](https://eyalsec.com/docs/quick-start), the first month is free.
