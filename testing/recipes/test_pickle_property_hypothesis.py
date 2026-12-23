"""Recipe 2: a Hypothesis property test on the endpoint that restores a session.

    pytest test_pickle_property_hypothesis.py              # the property holds
    es-python -m pytest test_pickle_property_hypothesis.py # and what each input reached is reported

The app runs as a local server (local_server.py). The property is ordinary:
whatever bytes a client posts, /session answers 200 and never 500. Hypothesis is told what a pickle looks like, so some inputs are
real pickles of standard-library callables. The assertion on the response
passes for all of them, on the vulnerable app too: the response does not show
that the app unpickled a call. Run under es-python, the same test run reports
the posted bytes that reached the deserializer (see README.md).
"""

import base64
import pickle

import httpx
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st


class _Call:
    """Pickles to "call this function with these arguments" (what an attacker sends)."""

    def __init__(self, func, *args):
        self.func, self.args = func, args

    def __reduce__(self):
        return (self.func, self.args)


harmless_callables = st.sampled_from([len, sorted, str.upper, abs])
pickled_calls = st.builds(lambda f: pickle.dumps(_Call(f, "x")), harmless_callables)
blobs = st.one_of(st.binary(max_size=16), st.builds(pickle.dumps, st.dictionaries(st.text(max_size=5), st.integers())), pickled_calls)


@given(blob=blobs)
@settings(max_examples=60, deadline=None, derandomize=True, suppress_health_check=list(HealthCheck))
def test_session_endpoint_never_fails(base_url, blob):
    # a real HTTP request to the local server, as a client would send it
    response = httpx.post(f"{base_url}/session", json={"blob": base64.b64encode(blob).decode()})
    assert response.status_code == 200
