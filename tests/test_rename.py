import pytest

from tests.fakes import FakeClient, bulb, fake_session
from wyzectl.lights import LightError, Lights
from wyzectl.rename import rename


@pytest.fixture
def client():
    return FakeClient(token="t", refresh_token="r")


@pytest.fixture
def session(client, tmp_path):
    return fake_session(client, tmp_path)


def names(session):
    return {d.mac: d.name for d in Lights(session).devices()}


def test_rename_light_sends_only_the_name(session, client):
    before = names(session)
    assert rename(session, "office strip", " Desk Strip ").name == "Desk Strip"
    assert client.calls == [
        (
            "/app/device/set_device_info",
            {
                "device_mac": "AAAA00000003",
                "device_model": "HL_LSL",
                "device_nickname": "Desk Strip",
                "sv": "e8e1db44128f4e31a2047a8f5f80b2bd",
            },
        )
    ]
    assert names(session) == before | {"AAAA00000003": "Desk Strip"}


def test_rename_plug_and_by_mac(session):
    assert rename(session, "Chair Light", "Chair Lamp").mac == "CCCC00000001"
    assert rename(session, "cccc00000001", "Chair Light").name == "Chair Light"


def test_rename_camera_changes_only_its_name(session, client):
    before = names(session)
    assert rename(session, "Front Door", "Porch Cam").type == "Camera"
    assert names(session) == before | {"BBBB00000001": "Porch Cam"}
    assert [path for path, _ in client.calls] == ["/app/device/set_device_info"]


def test_change_only_the_case(session):
    assert rename(session, "Office Strip", "office strip").name == "office strip"


def test_names_that_differ_only_by_case(tmp_path):
    client = FakeClient(
        token="t",
        refresh_token="r",
        bulbs=[bulb("hall", "AAAA00000001", "WLPA19C"), bulb("Hall", "AAAA00000002", "HL_HWB2")],
    )
    session = fake_session(client, tmp_path)
    assert rename(session, "Hall", "Hall white").mac == "AAAA00000002"
    assert names(session)["AAAA00000001"] == "hall"


@pytest.mark.parametrize(
    ("name", "new", "error"),
    [
        ("Front Lock", "Side Lock", "not a light, plug or camera"),
        ("office", "Desk", "called exactly"),
        ("Office Strip", "chair light", "already called"),
        ("Office Strip", "front door", "already called"),
        ("Office Strip", "  ", "1-64"),
        ("Office Strip", "x" * 65, "1-64"),
        ("Office Strip", "a\nb", "1-64"),
    ],
)
def test_refused_renames_make_no_call(session, client, name, new, error):
    with pytest.raises(LightError, match=error):
        rename(session, name, new)
    assert client.calls == []


def test_a_rename_wyze_ignores_is_an_error(session, client, monkeypatch):
    monkeypatch.setattr("time.sleep", lambda _: None)
    client.ignores_rename = True
    with pytest.raises(LightError, match="still shows 'Office Strip'"):
        rename(session, "Office Strip", "Desk Strip")


def test_rename_refreshes_an_expired_session(session, client):
    client.expired = True
    assert rename(session, "Office Strip", "Desk Strip").name == "Desk Strip"
