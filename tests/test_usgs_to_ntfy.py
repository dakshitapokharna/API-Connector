import httpx
import pytest

from automations import usgs_to_ntfy as automation

NTFY = "https://ntfy.sh/test-topic"


def quake(quake_id, magnitude):
    """One earthquake, shaped like the USGS GeoJSON feed."""
    return {
        "id": quake_id,
        "properties": {"mag": magnitude, "place": "Test place", "url": f"https://example.com/{quake_id}"},
    }


@pytest.fixture(autouse=True)
def settings(monkeypatch):
    monkeypatch.setenv("NTFY_TOPIC", "test-topic")
    monkeypatch.setattr("sys.argv", ["automation"])


def feed(mock_api, *quakes, status=200):
    mock_api.add("GET", automation.USGS_URL, status=status, json={"features": list(quakes)})
    mock_api.add("POST", NTFY)


def test_sends_only_earthquakes_above_5(mock_api):
    feed(mock_api, quake("big", 6.1), quake("exact", 5.0), quake("small", 4.6), quake("unknown", None))
    automation.main()
    [message] = mock_api.sent("POST")
    assert message.content == b"Magnitude 6.1 - Test place"
    assert message.headers["Click"] == "https://example.com/big"


def test_no_earthquakes_sends_nothing(mock_api):
    feed(mock_api)
    automation.main()
    assert mock_api.sent("POST") == []


def test_dry_run_sends_nothing(mock_api, monkeypatch):
    monkeypatch.setattr("sys.argv", ["automation", "--dry-run"])
    feed(mock_api, quake("big", 6.1))
    automation.main()
    assert mock_api.sent("POST") == []


def test_server_error_is_reported(mock_api):
    feed(mock_api, status=500)
    with pytest.raises(httpx.HTTPStatusError):
        automation.main()
