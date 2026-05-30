from cahoot_mobile.url import normalize_server_url


def test_normalize_ip_and_ws():
    assert normalize_server_url("100.87.237.28") == "ws://100.87.237.28:9876/ws/operator"
    assert normalize_server_url("ws://100.87.237.28:9876") == "ws://100.87.237.28:9876/ws/operator"


def test_normalize_domain_prefers_wss():
    assert normalize_server_url("cahoot.example.com") == "wss://cahoot.example.com/ws/operator"
    assert normalize_server_url("https://cahoot.example.com") == "wss://cahoot.example.com/ws/operator"
    assert normalize_server_url("wss://cahoot.example.com/ws/operator") == "wss://cahoot.example.com/ws/operator"


def test_normalize_localhost():
    assert normalize_server_url("localhost:9876") == "ws://localhost:9876/ws/operator"
