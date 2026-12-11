"""Recipe 1: Schemathesis fuzzes every operation of the API from its OpenAPI schema.

    pytest recipes/test_api_fuzz_schemathesis.py --eyalsec-guard-block=command,deserialization \
        --eyalsec-guard-allow-command '^du$'

Schemathesis generates the requests. eyalsec-guard's pytest plugin is the
oracle for what a response cannot show: a request that made the app start a
shell, or unpickle a class, fails the test with the guard's record.
"""

import importlib
import os

import schemathesis
from hypothesis import HealthCheck, settings
from schemathesis.checks import not_a_server_error

_app = importlib.import_module(os.environ.get("APP", "vulnerable_app")).app
schema = schemathesis.openapi.from_asgi("/openapi.json", _app)


@schema.parametrize()
@settings(max_examples=40, deadline=None, derandomize=True, suppress_health_check=list(HealthCheck))
def test_api(case):
    case.call_and_validate(checks=[not_a_server_error])
