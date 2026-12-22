"""Set up the integration against a fake metered Envoy with firmware 7."""

import logging
import time
from unittest.mock import patch

import httpx
import jwt
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.enphase_envoy_custom.const import DOMAIN

SERIAL = "123456789012"
TOKEN = jwt.encode({"exp": time.time() + 86400}, "k" * 32)
DATA = {
    "host": "192.0.2.1",
    "username": "user",
    "password": "pass",
    "serial": SERIAL,
    "use_enlighten": True,
}
ENERGY = {"wNow": 5, "whToday": 10, "whLastSevenDays": 70}
REPORT = {
    "whDlvdCum": 900,
    "pwrFactor": 1,
    "rmsVoltage": 230,
    "freqHz": 50,
    "rmsCurrent": 2,
}
METER = {"state": "enabled", "phaseCount": 1, "measurementType": "net-consumption"}
BATTERY = {"percentFull": 50, "encharge_capacity": 1000, "last_rpt_date": 0}
PAGES = {
    "/login/login.json": {"session_id": "s"},
    "/production.json": {
        "production": [ENERGY] * 2,
        "consumption": [ENERGY],
        "storage": [{}],
    },
    "/ivp/ensemble/inventory": [
        {
            "devices": [
                {**BATTERY, "serial_num": "b1", "led_status": 17},
                {**BATTERY, "serial_num": "b2", "led_status": 0},
            ]
        }
    ],
    "/home.json": {"enpower": {"grid_status": "closed"}},
    "/ivp/meters": [METER, METER],
    "/ivp/meters/reports": [
        {"cumulative": {**REPORT, "currW": watts}} for watts in (400, -100, 300)
    ],
    "/ivp/meters/readings": [{"instantaneousDemand": -100}] * 2,
    "/api/v1/production/inverters": [
        {"serialNumber": "i1", "lastReportWatts": 200, "lastReportDate": 0}
    ],
}


def _respond(request: httpx.Request) -> httpx.Response:
    path = request.url.path
    if path == "/tokens":
        return httpx.Response(200, text=TOKEN)
    if path == "/auth/check_jwt":
        return httpx.Response(200, text="<h2>Valid token.</h2>")
    if path in ("/info", "/info.xml"):
        return httpx.Response(
            200, text=f"<envoy_info><device><sn>{SERIAL}</sn></device></envoy_info>"
        )
    if path in PAGES:
        return httpx.Response(200, json=PAGES[path])
    return httpx.Response(404)


@pytest.fixture(autouse=True)
def fake_envoy(enable_custom_integrations):
    """Answer all HTTP requests from PAGES."""
    client = httpx.AsyncClient
    with patch(
        "custom_components.enphase_envoy_custom.envoy_reader.httpx.AsyncClient",
        lambda **kw: client(
            transport=httpx.MockTransport(_respond),
            headers=kw["headers"],
            cookies=kw["cookies"],
        ),
    ):
        yield


async def test_setup_states_options_unload(hass, caplog):
    """Entities load, a battery in error counts as empty, the token is not logged."""
    caplog.set_level(logging.DEBUG)
    entry = MockConfigEntry(
        domain=DOMAIN, unique_id=SERIAL, data={**DATA, "name": f"Envoy {SERIAL}"}
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    prefix = f"sensor.envoy_{SERIAL}_"
    for key, value in {
        "current_power_production": "400",
        "inverter_i1": "200",
        "battery_b1": "50",
        "battery_b2": "0",
        "total_battery_percentage": "25.0",
        "current_battery_capacity": "500",
    }.items():
        assert hass.states.get(prefix + key).state == value, key
    assert hass.states.get(f"binary_sensor.envoy_{SERIAL}_grid_status").state == "on"
    ours = [r.getMessage() for r in caplog.records if "enphase_envoy" in r.name]
    assert ours
    assert not any(TOKEN in message for message in ours)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == "form"
    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_config_flow(hass):
    """The user form creates an entry."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}, data=DATA
    )
    assert result["type"] == "create_entry"
    assert result["result"].unique_id == SERIAL
