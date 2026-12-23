"""The debug lines of urllib3 do not hold the Wordnik key. The server is on this machine."""
import logging
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from requests.adapters import HTTPAdapter

from pywod import Transport
from pywod.providers import wordnik


class _Answer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Length", str(len(self.server.body)))
        self.end_headers()
        self.wfile.write(self.server.body)

    def log_message(self, *args):
        pass


@pytest.fixture
def server():
    http = HTTPServer(("127.0.0.1", 0), _Answer)
    threading.Thread(target=http.serve_forever, daemon=True).start()
    yield http
    http.shutdown()
    http.server_close()


@pytest.fixture
def transport(monkeypatch, caplog):
    for name in ("PYWOD_TRANSPORT", "PYWOD_WAYBACK_FALLBACK"):
        monkeypatch.delenv(name, raising=False)
    caplog.set_level(logging.DEBUG)
    t = Transport(mode="requests")
    t.session.trust_env = False
    return t


def test_the_request_line_does_not_hold_the_key(server, transport, monkeypatch, caplog):
    server.body = b'{"word": "lark"}'
    monkeypatch.setattr(wordnik, "API_URL",
                        f"http://127.0.0.1:{server.server_port}/v4/words.json/wordOfTheDay")
    assert wordnik.Wordnik(transport, api_key="DUMMY key/+9").fetch().word == "lark"
    assert "DUMMY" not in caplog.text and "%2F%2B9" not in caplog.text
    assert '"GET /v4/words.json/wordOfTheDay?api_key=*** HTTP/1.1" 200' in caplog.text


def test_the_retry_line_does_not_hold_the_key(transport, monkeypatch, caplog):
    transport.session.mount("http://", HTTPAdapter(max_retries=1))
    monkeypatch.setattr(wordnik, "API_URL", "http://127.0.0.1:1/v4/words.json/wordOfTheDay")
    with pytest.raises(Exception):
        wordnik.Wordnik(transport, api_key="DUMMY").fetch()
    assert "Retrying" in caplog.text and "DUMMY" not in caplog.text


def test_the_line_of_another_request_does_not_change(server, transport, caplog):
    server.body = b"{}"
    transport.session.get(f"http://127.0.0.1:{server.server_port}/x?api_key=mine")
    assert '"GET /x?api_key=mine HTTP/1.1" 200' in caplog.text


@pytest.mark.parametrize("name", ["urllib3.connectionpool", "urllib3.util.retry"])
def test_a_log_call_with_wrong_arguments_does_not_raise(name, monkeypatch, caplog):
    monkeypatch.setattr(logging, "raiseExceptions", False)
    logger = logging.getLogger(name)
    monkeypatch.setattr(logger, "handlers", [logging.StreamHandler()])
    monkeypatch.setattr(logger, "propagate", False)
    with caplog.at_level(logging.DEBUG, name):
        logger.debug("%d and %d", "one")
