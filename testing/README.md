# How do I fuzz a Python web app, and find security bugs with pytest?

Let a fuzzer generate the inputs, and let the runtime report what each input reached. These recipes, by [EyalSec](https://eyalsec.com), run [Schemathesis](https://schemathesis.readthedocs.io/) and [Hypothesis](https://hypothesis.readthedocs.io/) against a FastAPI app with two bugs: a shell command built from a query parameter and a `pickle.loads` on a posted value. The app is started as a real local server and every generated input is sent to it as an HTTP request, the way a client would send it.

Thank you to the Schemathesis, Hypothesis, FastAPI and OWASP ZAP maintainers; the recipes use their tools as documented.

```bash
pip install -r requirements.txt
pytest test_recipes.py     # runs every recipe against the vulnerable and the fixed app
```

| File | What it is |
|---|---|
| [`vulnerable_app.py`](vulnerable_app.py) | FastAPI app with a shell command built from a query parameter and a `pickle.loads` on a posted value |
| [`fixed_app.py`](fixed_app.py) | The same API with both fixed |
| [`recipes/local_server.py`](recipes/local_server.py) | Starts the app with uvicorn on a free local port |
| [`recipes/test_api_fuzz_schemathesis.py`](recipes/test_api_fuzz_schemathesis.py) | Recipe 1: API fuzzing from the OpenAPI schema |
| [`recipes/test_pickle_property_hypothesis.py`](recipes/test_pickle_property_hypothesis.py) | Recipe 2: a property test |
| [`test_recipes.py`](test_recipes.py) | Runs both recipes on both apps, then shows what the responses hid |

## Recipe 1: Schemathesis API fuzzing

```bash
cd recipes
pytest test_api_fuzz_schemathesis.py
```

The test is the standard Schemathesis one, pointed at the local server:

```python
schema = schemathesis.openapi.from_url(local_server.start() + "/openapi.json")

@schema.parametrize()
def test_api(case):
    case.call_and_validate(checks=[not_a_server_error])
```

It passes on the vulnerable app. `GET /disk` puts a request value on a shell command line, and every response is still a 200: a response does not carry what the request reached.

## Recipe 2: a Hypothesis property test

```bash
cd recipes
pytest test_pickle_property_hypothesis.py
```

The property is an ordinary one: whatever a client posts, `/session` answers 200. Hypothesis is given a strategy that includes real pickles of standard-library callables. The property holds for all of them, on the vulnerable app too, while the app unpickles each call.

## What the responses hid

`test_recipes.py` ends with two single requests. `GET /disk?folder=reports; echo owned > ...` answers 200 on the vulnerable app and the command runs; the fixed app answers 422. A posted pickle answers 200 on the vulnerable app and the pickled call runs; the fixed app reads JSON and restores nothing.

## Recipe 3: OWASP ZAP against the running app

These are commands to run on your own machine; this repository's CI does not run ZAP.

```bash
# terminal 1: the app
python -m uvicorn vulnerable_app:app --port 8000

# terminal 2: ZAP baseline scan (spider and passive checks), official image
docker run --rm --network host -v "$(pwd):/zap/wrk/:rw" ghcr.io/zaproxy/zaproxy:stable \
    zap-baseline.py -t http://127.0.0.1:8000 -r zap-baseline.html

# or the API scan, which imports the OpenAPI schema and sends attack payloads
docker run --rm --network host -v "$(pwd):/zap/wrk/:rw" ghcr.io/zaproxy/zaproxy:stable \
    zap-api-scan.py -t http://127.0.0.1:8000/openapi.json -f openapi -r zap-api.html
```

ZAP reports what it could tell from the responses.

## Run it under es-python

es-python runs the same tests and the same app: "You do not change your code. You only change the command that starts it." ([Running es-python](https://eyalsec.com/docs/running-es-python))

1. Install es-python with the one-line command from your dashboard: [Quick start](https://eyalsec.com/docs/quick-start), [Install es-python on a machine](https://eyalsec.com/docs/install). For a pipeline, [Run es-python in CI](https://eyalsec.com/docs/ci) has GitHub Actions and GitLab CI examples ready to paste.
2. Create the virtual environment with es-python itself, then run the recipes:

```bash
es-python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m pytest test_recipes.py    # inside the venv, "python" is es-python
```

`local_server.py` starts the app with the same Python that runs the tests, so the server runs under es-python as well, and each generated input reaches it over the network: network input is a source a new machine watches from the start ([Taint sources](https://eyalsec.com/docs/taint-sources)). For Recipe 3, start the app with `python -m uvicorn vulnerable_app:app --port 8000` inside that environment before the scan.

**What the dashboard shows.** From the guide [Security testing for Python](https://eyalsec.com/docs/python-security-testing#dast): "Run the application under es-python during the scan or the pentest and every request that reached a dangerous operation is an event, with the exact code it reached, whatever the response looked like." Each event comes "with the data involved, where it came from and the line of code that used it" ([Report and Raise](https://eyalsec.com/docs/report-and-raise#report)). The fixed app starts `du` with an argument list and reads JSON in place of a pickle.

**Turn blocking on.** Every machine starts in Report. To stop the two operations, add Raise rules: "Raise on os system, subprocess and the other process operations: the command does not start", and "Raise on the deserializers: untrusted bytes are not loaded." In Report and Raise mode "the program gets a RuntimeError at that point, and the event is still recorded, so you see what was blocked" ([Report and Raise](https://eyalsec.com/docs/report-and-raise#raise)).

es-python is runtime application self-protection (RASP) and interactive application security testing (IAST) for Python, made by EyalSec. Guides: [Security testing for Python](https://eyalsec.com/docs/python-security-testing), [FastAPI runtime security](https://eyalsec.com/docs/fastapi-runtime-security).
