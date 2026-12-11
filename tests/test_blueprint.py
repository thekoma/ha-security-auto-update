"""Run the generated blueprints inside a real Home Assistant instance.

The HTTP sources are mocked; everything else (rest_command, the automation
engine, the templates) is real Home Assistant code.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import async_mock_service
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

ROOT = Path(__file__).resolve().parent.parent
BLUEPRINT = ROOT / "blueprints" / "automation" / "security_auto_update.yaml"
PACKAGE = ROOT / "package" / "ha_security_auto_update.yaml"
ALERTS_URL = "https://alerts.home-assistant.io/alerts.json"
ADVISORIES_URL = "https://api.github.com/advisories"
ENTITY = "update.home_assistant_core_update"
SENSOR = "sensor.current_version"
MEMORY = "input_text.sau_memory"
# Records the variables "My actions" receive.
CUSTOM_ACTION = {
    "action": "test.notify",
    "data": {
        "stage": "{{ stage }}",
        "installed": "{{ installed }}",
        "required": "{{ required.v }}",
        "fix_available": "{{ fix_available }}",
        "hits": "{{ hits | map(attribute='id') | join(',') }}",
        "title": "{{ notify_title }}",
        "message": "{{ notify_message }}",
    },
}
FEATURES_INSTALL_AND_BACKUP = 1 | 8
JSON_HEADERS = {"Content-Type": "application/json"}

# The real alert published on 2026-12-11.
ORJSON_ALERT = {
    "id": "orjson",
    "title": "Update Home Assistant Core to address orjson vulnerabilities",
    "created": "2026-12-11T00:06:59.000Z",
    "integrations": [{"package": "homeassistant"}],
    "homeassistant": {"package": "homeassistant", "resolved_in_version": "2026.12.2", "max": "2026.12.2"},
    "filename": "orjson.markdown",
    "alert_url": "https://alerts.home-assistant.io/alerts/orjson/",
}
FITBIT_ALERT = {
    "id": "fitbit",
    "title": "Legacy Fitbit Web API has been shut down",
    "integrations": [{"package": "fitbit"}],
    "homeassistant": {"package": "homeassistant", "resolved_in_version": "2026.12.0"},
    "filename": "fitbit.markdown",
}


def advisory(**overrides: Any) -> dict[str, Any]:
    base = {
        "ghsa_id": "GHSA-xxxx-xxxx-xxxx",
        "cve_id": "CVE-2026-99999",
        "summary": "Remote code execution in Home Assistant Core",
        "severity": "critical",
        "withdrawn_at": None,
        "vulnerabilities": [
            {
                "package": {"ecosystem": "pip", "name": "homeassistant"},
                "vulnerable_version_range": "< 2026.12.2",
                "first_patched_version": "2026.12.2",
            }
        ],
    }
    return {**base, **overrides}


@pytest.fixture
def blueprint_path(hass: HomeAssistant, tmp_path: Path) -> str:
    hass.config.config_dir = str(tmp_path)
    target = tmp_path / "blueprints" / "automation" / "thekoma" / BLUEPRINT.name
    target.parent.mkdir(parents=True)
    shutil.copy(BLUEPRINT, target)
    return f"thekoma/{BLUEPRINT.name}"


async def run(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    blueprint_path: str,
    *,
    alerts: Any = (),
    advisories: Any = (),
    alerts_status: int = 200,
    advisories_status: int = 200,
    installed: str = "2026.12.1",
    latest: str = "2026.12.2",
    state: str = "on",
    features: int = FEATURES_INSTALL_AND_BACKUP,
    inputs: dict[str, Any] | None = None,
    as_text: bool = False,
    with_package: bool = True,
    memory_max: int | None = None,
    sensor_version: str | None = None,
    raw_alerts: str | None = None,
) -> dict[str, list]:
    mock_sources(aioclient_mock, alerts, advisories, alerts_status, advisories_status, as_text, raw_alerts)
    hass.states.async_set(
        ENTITY,
        state,
        {"installed_version": installed, "latest_version": latest, "in_progress": False, "supported_features": features},
    )
    inputs = {"custom_actions": [CUSTOM_ACTION], **(inputs or {})}
    if sensor_version is not None:
        hass.states.async_set(SENSOR, sensor_version)
        inputs["version_entity"] = SENSOR
    if memory_max is not None:
        assert await async_setup_component(
            hass, "input_text", {"input_text": {"sau_memory": {"max": memory_max, "initial": ""}}}
        )
        inputs["state_helper"] = MEMORY
    calls = {
        "install": async_mock_service(hass, "update", "install"),
        "notify": async_mock_service(hass, "persistent_notification", "create"),
        "dismiss": async_mock_service(hass, "persistent_notification", "dismiss"),
        "custom": async_mock_service(hass, "test", "notify"),
    }
    if with_package:
        package = yaml.safe_load(PACKAGE.read_text(encoding="utf-8"))
        assert await async_setup_component(hass, "rest_command", {"rest_command": package["rest_command"]})
    assert await async_setup_component(
        hass,
        "automation",
        {
            "automation": {
                "id": "sau",
                "alias": "sau",
                "use_blueprint": {"path": blueprint_path, "input": inputs},
            }
        },
    )
    await hass.async_block_till_done()
    await trigger(hass)
    return calls


def mock_sources(
    aioclient_mock, alerts=(), advisories=(), alerts_status=200, advisories_status=200, as_text=False, raw_alerts=None
):
    aioclient_mock.clear_requests()
    if raw_alerts is not None:
        aioclient_mock.get(ALERTS_URL, text=raw_alerts)
        aioclient_mock.get(ADVISORIES_URL, json=list(advisories), status=advisories_status, headers=JSON_HEADERS)
    elif as_text:
        aioclient_mock.get(ALERTS_URL, text=json.dumps(list(alerts)), status=alerts_status)
        aioclient_mock.get(ADVISORIES_URL, text=json.dumps(list(advisories)), status=advisories_status)
    else:
        aioclient_mock.get(ALERTS_URL, json=list(alerts), status=alerts_status, headers=JSON_HEADERS)
        aioclient_mock.get(ADVISORIES_URL, json=list(advisories), status=advisories_status, headers=JSON_HEADERS)


async def trigger(hass: HomeAssistant) -> None:
    await hass.services.async_call("automation", "trigger", {"entity_id": "automation.sau"}, blocking=True)
    await hass.async_block_till_done()


def notifications(calls: dict[str, list], notification_id: str = "ha_security_auto_update") -> list[dict]:
    return [c.data for c in calls["notify"] if c.data["notification_id"] == notification_id]


async def test_orjson_alert_installs_with_backup(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[FITBIT_ALERT, ORJSON_ALERT])
    assert len(calls["install"]) == 1
    assert calls["install"][0].data == {"entity_id": [ENTITY], "backup": True}
    assert "orjson" in notifications(calls)[0]["message"]
    advisory_call = next(c for c in aioclient_mock.mock_calls if str(c[1]).startswith(ADVISORIES_URL))
    assert "affects=homeassistant@2026.12.1" in str(advisory_call[1])


async def test_json_served_as_text_is_parsed(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], as_text=True)
    assert len(calls["install"]) == 1


async def test_invalid_json_counts_as_source_down(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, raw_alerts="<html>maintenance</html>")
    assert calls["install"] == []
    assert len(notifications(calls, "ha_security_auto_update_error")) == 1


async def test_alert_for_other_integration_is_ignored(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[FITBIT_ALERT])
    assert calls["install"] == []
    assert notifications(calls) == []


async def test_alert_already_resolved_is_ignored(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], installed="2026.12.2", latest="2026.12.3")
    assert calls["install"] == []


async def test_alert_before_affected_version_is_ignored(hass, aioclient_mock, blueprint_path):
    alert = {**ORJSON_ALERT, "homeassistant": {"affected_from_version": "2026.12.2", "resolved_in_version": "2026.12.3"}}
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[alert])
    assert calls["install"] == []


async def test_critical_cve_installs(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, advisories=[advisory()])
    assert len(calls["install"]) == 1
    assert "CVE-2026-99999" in notifications(calls)[0]["message"]


@pytest.mark.parametrize(
    ("overrides", "inputs"),
    [
        ({"severity": "medium"}, {}),
        ({"severity": "low"}, {}),
        ({"severity": "high"}, {"min_severity": "critical"}),
        ({"cve_id": None}, {}),
        ({"withdrawn_at": "2026-12-01T00:00:00Z"}, {}),
        (
            {"vulnerabilities": [{"package": {"ecosystem": "npm", "name": "homeassistant"}, "first_patched_version": "2026.12.2"}]},
            {},
        ),
    ],
    ids=["medium", "low", "high-below-threshold", "no-cve", "withdrawn", "other-ecosystem"],
)
async def test_advisories_that_do_not_qualify(hass, aioclient_mock, blueprint_path, overrides, inputs):
    calls = await run(hass, aioclient_mock, blueprint_path, advisories=[advisory(**overrides)], inputs=inputs)
    assert calls["install"] == []
    assert notifications(calls) == []


async def test_every_reason_on_its_own_line(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], advisories=[advisory()])
    lines = notifications(calls)[0]["message"].splitlines()
    assert "- orjson: Update Home Assistant Core to address orjson vulnerabilities → 2026.12.2" in lines
    assert "- CVE-2026-99999: Remote code execution in Home Assistant Core → 2026.12.2" in lines


async def test_high_cve_installs_with_default_threshold(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, advisories=[advisory(severity="high")])
    assert len(calls["install"]) == 1


async def test_fix_not_released_waits(hass, aioclient_mock, blueprint_path):
    alert = {**ORJSON_ALERT, "homeassistant": {"resolved_in_version": "2026.12.3"}}
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[alert])
    assert calls["install"] == []
    assert "2026.12.3" in notifications(calls)[0]["message"]


async def test_cve_without_patch_waits(hass, aioclient_mock, blueprint_path):
    vuln = {"package": {"ecosystem": "pip", "name": "homeassistant"}, "first_patched_version": None}
    calls = await run(hass, aioclient_mock, blueprint_path, advisories=[advisory(vulnerabilities=[vuln])])
    assert calls["install"] == []
    assert len(notifications(calls)) == 1


async def test_nothing_affected_dismisses(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path)
    assert calls["install"] == []
    assert notifications(calls) == []
    assert {c.data["notification_id"] for c in calls["dismiss"]} == {
        "ha_security_auto_update",
        "ha_security_auto_update_error",
    }


async def test_install_mode_runs_my_actions_before_installing(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT])
    assert len(calls["custom"]) == 1 and len(calls["install"]) == 1
    data = calls["custom"][0].data
    assert data["stage"] == "install" and data["required"] == "2026.12.2" and data["hits"] == "orjson"
    assert "orjson" in data["message"]


async def test_notify_mode_does_not_install(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], inputs={"fix_action": "notify"})
    assert calls["install"] == []
    assert calls["custom"][0].data["stage"] == "available"
    assert notifications(calls)[0]["title"] == MESSAGES["en"]["dryrun_title"]


async def test_notify_mode_fix_not_released(hass, aioclient_mock, blueprint_path):
    alert = {**ORJSON_ALERT, "homeassistant": {"resolved_in_version": "2026.12.3"}}
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[alert], inputs={"fix_action": "notify"})
    assert calls["install"] == []
    assert calls["custom"][0].data["stage"] == "waiting"


async def test_custom_mode_runs_my_actions_instead_of_installing(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], inputs={"fix_action": "custom"})
    assert calls["install"] == []
    data = calls["custom"][0].data
    assert data["stage"] == "custom" and data["installed"] == "2026.12.1" and data["required"] == "2026.12.2"
    assert data["fix_available"] is True
    assert notifications(calls)[0]["title"] == MESSAGES["en"]["affected_title"]


async def test_container_with_version_sensor(hass, aioclient_mock, blueprint_path):
    calls = await run(
        hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], sensor_version="2026.12.1", inputs={"fix_action": "custom"}
    )
    assert calls["install"] == []
    data = calls["custom"][0].data
    assert data["stage"] == "custom" and data["installed"] == "2026.12.1" and data["required"] == "2026.12.2"
    advisory_call = next(c for c in aioclient_mock.mock_calls if str(c[1]).startswith(ADVISORIES_URL))
    assert "affects=homeassistant@2026.12.1" in str(advisory_call[1])


async def test_version_sensor_cannot_install(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], sensor_version="2026.12.1")
    assert calls["install"] == []
    assert calls["custom"][0].data["stage"] == "affected"


async def test_version_sensor_not_affected(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], sensor_version="2026.12.2")
    assert calls["custom"] == [] and calls["install"] == []


async def test_without_memory_my_actions_repeat_at_every_check(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], inputs={"fix_action": "notify"})
    await trigger(hass)
    assert len(calls["custom"]) == 2


async def test_memory_runs_my_actions_once_per_situation(hass, aioclient_mock, blueprint_path):
    calls = await run(
        hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], inputs={"fix_action": "notify"}, memory_max=255
    )
    assert hass.states.get(MEMORY).state == "available|2026.12.2|1|orjson"
    await trigger(hass)
    await trigger(hass)
    assert len(calls["custom"]) == 1
    assert len(notifications(calls)) == 3  # the notification inside HA is just replaced

    # A new problem is a new situation.
    mock_sources(aioclient_mock, alerts=[ORJSON_ALERT], advisories=[advisory()])
    await trigger(hass)
    assert len(calls["custom"]) == 2
    assert calls["custom"][1].data["hits"] == "orjson,CVE-2026-99999"

    # Problem gone: memory is cleared, so a recurrence is reported again.
    mock_sources(aioclient_mock)
    await trigger(hass)
    assert hass.states.get(MEMORY).state == ""
    assert len(calls["custom"]) == 2


async def test_memory_waiting_then_install_are_two_situations(hass, aioclient_mock, blueprint_path):
    calls = await run(
        hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], state="off", latest="2026.12.1", memory_max=255
    )
    await trigger(hass)
    assert [c.data["stage"] for c in calls["custom"]] == ["waiting"]
    assert calls["install"] == []

    hass.states.async_set(
        ENTITY,
        "on",
        {"installed_version": "2026.12.1", "latest_version": "2026.12.2", "in_progress": False, "supported_features": 9},
    )
    await hass.async_block_till_done()
    await trigger(hass)
    assert [c.data["stage"] for c in calls["custom"]] == ["waiting", "install"]
    assert len(calls["install"]) >= 1


async def test_memory_install_retried_without_repeating_my_actions(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], memory_max=255)
    await trigger(hass)  # the update did not happen (still 2026.12.1): try again
    assert len(calls["install"]) == 2
    assert len(calls["custom"]) == 1


async def test_memory_fingerprint_fits_helper(hass, aioclient_mock, blueprint_path):
    many = [advisory(cve_id=f"CVE-2026-{n:05d}") for n in range(30)]
    calls = await run(
        hass, aioclient_mock, blueprint_path, advisories=many, inputs={"fix_action": "notify"}, memory_max=40
    )
    value = hass.states.get(MEMORY).state
    assert value.startswith("available|2026.12.2|30|") and len(value) <= 40
    await trigger(hass)
    assert len(calls["custom"]) == 1


async def test_backup_disabled(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], inputs={"backup": False})
    assert calls["install"][0].data == {"entity_id": [ENTITY]}


async def test_entity_without_backup_support(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], features=1)
    assert calls["install"][0].data == {"entity_id": [ENTITY]}


async def test_no_update_available(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], state="off", latest="2026.12.1")
    assert calls["install"] == []


async def test_source_down_never_installs_on_missing_data(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts_status=500, advisories_status=503)
    assert calls["install"] == []
    error = notifications(calls, "ha_security_auto_update_error")
    assert "alerts.home-assistant.io" in error[0]["message"]
    assert "api.github.com" in error[0]["message"]


async def test_one_source_down_other_still_counts(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts_status=500, advisories=[advisory()])
    assert len(calls["install"]) == 1
    assert len(notifications(calls, "ha_security_auto_update_error")) == 1


async def test_rules_can_be_disabled(hass, aioclient_mock, blueprint_path):
    calls = await run(
        hass,
        aioclient_mock,
        blueprint_path,
        alerts=[ORJSON_ALERT],
        advisories=[advisory()],
        inputs={"use_alerts": False, "use_advisories": False},
    )
    assert calls["install"] == []
    assert aioclient_mock.call_count == 0


async def test_missing_package_installs_nothing_and_raises_a_repair(hass, aioclient_mock, blueprint_path):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], with_package=False)
    assert calls["install"] == []
    issues = ir.async_get(hass).issues
    assert any(issue_id.endswith("_service_not_found_rest_command.ha_security_auto_update_alerts") for _, issue_id in issues)


async def test_numeric_looking_versions_stay_versions(hass, aioclient_mock, blueprint_path):
    """'2026.10' must not turn into the number 2026.1."""
    vuln = {"package": {"ecosystem": "pip", "name": "homeassistant"}, "first_patched_version": "2026.10"}
    calls = await run(
        hass,
        aioclient_mock,
        blueprint_path,
        advisories=[advisory(vulnerabilities=[vuln])],
        installed="2026.9.3",
        latest="2026.9.4",
    )
    assert calls["install"] == []
    assert "2026.10" in notifications(calls)[0]["message"]


class _BlueprintLoader(yaml.SafeLoader):
    """SafeLoader that accepts Home Assistant's !input tag."""


_BlueprintLoader.add_constructor("!input", lambda loader, node: loader.construct_scalar(node))
DOC = yaml.load(BLUEPRINT.read_text(encoding="utf-8"), Loader=_BlueprintLoader)
MESSAGES: dict[str, dict[str, str]] = DOC["variables"]["messages"]
LANGUAGES = [o["value"] for o in DOC["blueprint"]["input"]["language"]["selector"]["select"]["options"]]
PLACEHOLDERS = ("{installed}", "{latest}", "{required}", "{reasons}", "{sources}")


def test_language_options_match_messages():
    assert LANGUAGES[0] == "en"
    assert sorted(LANGUAGES) == sorted(MESSAGES)


@pytest.mark.parametrize("language", LANGUAGES)
def test_translation_has_same_keys_and_placeholders(language):
    reference = MESSAGES["en"]
    assert MESSAGES[language].keys() == reference.keys()
    for key, text in reference.items():
        translated = MESSAGES[language][key]
        assert translated.strip(), key
        assert [p for p in PLACEHOLDERS if p in translated] == [p for p in PLACEHOLDERS if p in text], key
        assert "{{" not in translated and "{%" not in translated, key


@pytest.mark.parametrize("language", LANGUAGES)
async def test_every_language_installs_on_orjson(hass, aioclient_mock, blueprint_path, language):
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[ORJSON_ALERT], inputs={"language": language})
    assert len(calls["install"]) == 1
    note = notifications(calls)[0]
    assert note["title"] == MESSAGES[language]["install_title"]
    assert "2026.12.1" in note["message"] and "2026.12.2" in note["message"] and "orjson" in note["message"]
    assert "{" not in note["message"]


@pytest.mark.parametrize("language", LANGUAGES)
async def test_every_language_waiting_and_error_messages(hass, aioclient_mock, blueprint_path, language):
    alert = {**ORJSON_ALERT, "homeassistant": {"resolved_in_version": "2026.12.3"}}
    calls = await run(hass, aioclient_mock, blueprint_path, alerts=[alert], advisories_status=500, inputs={"language": language})
    assert calls["install"] == []
    assert notifications(calls)[0]["title"] == MESSAGES[language]["waiting_title"]
    assert notifications(calls, "ha_security_auto_update_error")[0]["title"] == MESSAGES[language]["error_title"]
    for note in calls["notify"]:
        assert "{" not in note.data["message"]


async def test_readme_container_example(hass, aioclient_mock, blueprint_path):
    """The README's "My actions" example calls the external updater on a Container install."""
    updater = async_mock_service(hass, "test", "updater")
    example = {
        "if": "{{ stage == 'custom' and required.v != '' }}",
        "then": [{"action": "test.updater", "data": {"version": "{{ required.v }}"}}],
    }
    await run(
        hass,
        aioclient_mock,
        blueprint_path,
        alerts=[ORJSON_ALERT],
        sensor_version="2026.12.1",
        inputs={"fix_action": "custom", "custom_actions": [example]},
    )
    assert [c.data for c in updater] == [{"version": "2026.12.2"}]
