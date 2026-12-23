"""Recipe 1: Schemathesis fuzzes every operation of the API from its OpenAPI schema.

    pytest test_api_fuzz_schemathesis.py              # every response is checked
    es-python -m pytest test_api_fuzz_schemathesis.py # and what each request reached is reported

The app runs as a local server (local_server.py). Schemathesis generates the
requests, sends them over HTTP and checks the responses. A request that
made the app start a shell answers 200 like any other, so the response check
passes on the vulnerable app. Run under es-python, the same test run reports
the request value that reached the command (see README.md).
"""

import schemathesis
from hypothesis import HealthCheck, settings
from schemathesis.checks import not_a_server_error

import local_server

# the app runs as a real local server, and every generated case is an HTTP request to it
schema = schemathesis.openapi.from_url(local_server.start() + "/openapi.json")


@schema.parametrize()
@settings(max_examples=40, deadline=None, derandomize=True, suppress_health_check=list(HealthCheck))
def test_api(case):
    case.call_and_validate(checks=[not_a_server_error])
