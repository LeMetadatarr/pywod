"""The Wordnik key is in the request URL and must not leave it in an error."""
import logging
import socket
import traceback

import pytest
import requests

from pywod import Transport, aggregator
from pywod.providers.wordnik import Wordnik

KEY = "DUMMY key/+9"
FORMS = ("DUMMY", "key%2F%2B9", "key/+9")


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("a test reached the network")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    for name in ("PYWOD_TRANSPORT", "PYWOD_WAYBACK_FALLBACK",
                 "PYWOD_FLARESOLVERR_URL", "WORDNIK_API_KEY"):
        monkeypatch.delenv(name, raising=False)


class _Adapter(requests.adapters.BaseAdapter):
    def __init__(self, failure):
        super().__init__()
        self.failure, self.urls = failure, []

    def send(self, request, **kwargs):
        self.urls.append(request.url)
        if self.failure == "connection":
            try:
                raise OSError(f"reset while reading {request.url}")
            except OSError as inner:
                raise requests.ConnectionError(
                    f"Max retries exceeded with url: {request.url} (x)",
                    request=request) from inner
        response = requests.Response()
        response.request, response.url = request, request.url
        response.status_code = 302 if self.failure == "redirect" else 401
        response._content = b"{}"
        if self.failure == "redirect":
            response.status_code = 401
            response.headers["Location"] = request.url
        return response

    def close(self):
        pass


def _transport(failure):
    transport = Transport(mode="requests")
    adapter = _Adapter(failure)
    transport.session.mount("https://", adapter)
    return transport, adapter


def _everything(exc):
    parts = [str(exc), repr(exc), repr(exc.args),
             "".join(traceback.format_exception(exc))]
    for held in (exc.__cause__, exc.__context__):
        if held is not None:
            parts.append(_everything(held))
    response = getattr(exc, "response", None)
    if response is not None:
        parts += [response.url, str(dict(response.headers)), response.request.url]
    request = getattr(exc, "request", None)
    if request is not None:
        parts.append(request.url)
    return "\n".join(parts)


@pytest.mark.parametrize("failure,error", [
    ("status", requests.HTTPError),
    ("redirect", requests.HTTPError),
    ("connection", requests.ConnectionError),
])
def test_no_error_holds_the_key(failure, error, caplog):
    transport, adapter = _transport(failure)
    with caplog.at_level(logging.INFO), pytest.raises(error) as caught:
        Wordnik(transport, api_key=KEY).fetch()
    assert "api_key=DUMMY" in adapter.urls[0]
    text = _everything(caught.value) + caplog.text
    assert "api_key=***" in text
    assert not [form for form in FORMS if form in text]


def test_status_code_is_kept():
    transport, _ = _transport("status")
    with pytest.raises(requests.HTTPError) as caught:
        Wordnik(transport, api_key=KEY).fetch()
    assert caught.value.response.status_code == 401


def test_aggregate_error_does_not_hold_the_key(monkeypatch):
    transport, _ = _transport("status")
    monkeypatch.setenv("WORDNIK_API_KEY", KEY)
    monkeypatch.setattr(aggregator, "sources_for", lambda lang: ["wordnik"])
    with pytest.raises(RuntimeError) as caught:
        aggregator.word_of_the_day("en", transport=transport)
    text = _everything(caught.value)
    assert "api_key=***" in text and not [f for f in FORMS if f in text]


@pytest.mark.parametrize("given", ["DUMMY\n", "  DUMMY \r\n"])
def test_key_is_stripped(monkeypatch, given):
    monkeypatch.setenv("WORDNIK_API_KEY", given)
    assert Wordnik(Transport(mode="requests")).api_key == "DUMMY"
    assert Wordnik(Transport(mode="requests"), api_key=given).api_key == "DUMMY"


def test_blank_key_is_no_key(monkeypatch):
    monkeypatch.setenv("WORDNIK_API_KEY", " \n")
    assert not Wordnik(Transport(mode="requests")).available()
