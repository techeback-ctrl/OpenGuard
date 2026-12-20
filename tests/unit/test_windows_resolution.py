import socket
from unittest.mock import Mock

import pytest


def test_windows_lookup_failure_only_retries_address_selection(monkeypatch):
    from shared.pinned_https import connect_address
    tcp = Mock(side_effect=[socket.gaierror(11003, "lookup"), "ok"])
    dns = Mock(return_value=[(2, 1, 6, "", ("192.0.2.1", 443))])
    monkeypatch.setattr(socket, "create_connection", tcp)
    monkeypatch.setattr(socket, "getaddrinfo", dns)
    assert connect_address(("service.test", 443), 5, None) == "ok"
    dns.assert_called_once_with("service.test", 443, socket.AF_INET, socket.SOCK_STREAM)
    tcp.assert_called_with(("192.0.2.1", 443), 5, None)


@pytest.mark.parametrize("code", [11001, 11002, 11004])
def test_other_failures_propagate(monkeypatch, code):
    from shared.pinned_https import connect_address
    tcp = Mock(side_effect=socket.gaierror(code, "lookup"))
    monkeypatch.setattr(socket, "create_connection", tcp)
    with pytest.raises(socket.gaierror):
        connect_address(("service.test", 443), 5, None)
    assert tcp.call_count == 1
