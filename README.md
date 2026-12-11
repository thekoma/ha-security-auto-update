# Security auto-update for Home Assistant Core

[Italiano](README.it.md)

A Home Assistant blueprint that installs a Home Assistant Core update **only when a security fix requires it**. Ordinary releases stay manual, so breaking changes never arrive on their own.

## Why

On 10 December 2026 Nabu Casa turned off remote access for every instance running Home Assistant Core 2026.12.1 or older, because of critical vulnerabilities in orjson, a library Home Assistant used. The fix was 2026.12.2, and everybody had to install it by hand. Home Assistant has no setting for "install security fixes automatically". This blueprint adds one.

## How it decides

It installs the available Core update when **at least one** of these rules is true:

| Rule | Source | Condition |
|---|---|---|
| 1. Home Assistant alert | [alerts.home-assistant.io](https://alerts.home-assistant.io), the feed behind Home Assistant's Repairs | An alert lists the package `homeassistant` (Core itself, not a single integration), has a `resolved_in_version` newer than the installed version, and its `affected_from_version`, if present, is not newer than the installed version. |
| 2. CVE | [GitHub-reviewed security advisories](https://github.com/advisories?query=ecosystem%3Apip+homeassistant) for the PyPI package `homeassistant` | The advisory affects the installed version (GitHub matches the version ranges), has a CVE ID, is not withdrawn, and has severity High or Critical (or only Critical, if you choose). |

Then:

- It installs only if the available update is at least the fixed version. If the fix is not released yet, it waits and leaves a notification.
- If a source cannot be read, it installs nothing on that source's account and leaves a notification. Evidence from the other source still counts.
- It never reads titles or descriptions. Every decision uses structured fields: package, version, version range, CVE ID, severity.

The 10 December alert would have triggered rule 1. The check runs every 30 minutes, at startup, when Home Assistant's alerts create or clear a repair, and when a new Core version appears.

## Requirements

- Home Assistant OS or Supervised, so that the entity `update.home_assistant_core_update` exists. Container and Core installations cannot update themselves.
- Home Assistant 2024.10 or newer.
- Internet access from Home Assistant to `alerts.home-assistant.io` and `api.github.com`.

## Installation

### 1. Add the package

The blueprint needs two `rest_command` entries, and blueprints cannot define them. Copy [`package/ha_security_auto_update.yaml`](package/ha_security_auto_update.yaml) to `config/packages/` and make sure packages are enabled in `configuration.yaml`:

```yaml
homeassistant:
  packages: !include_dir_named packages
```

If you do not use packages, paste the `rest_command:` block into `configuration.yaml` instead. Restart Home Assistant.

### 2. Import the blueprint in your language

Every language contains the same automation; only the text changes.

<!-- languages:start -->
| Language | Code | Import | File |
|---|---|---|---|
| English | `en` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_en.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_en.yaml) |
| Čeština | `cs` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_cs.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_cs.yaml) |
| Dansk | `da` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_da.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_da.yaml) |
| Deutsch | `de` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_de.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_de.yaml) |
| Ελληνικά | `el` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_el.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_el.yaml) |
| Español | `es` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_es.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_es.yaml) |
| Suomi | `fi` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_fi.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_fi.yaml) |
| Français | `fr` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_fr.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_fr.yaml) |
| Magyar | `hu` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_hu.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_hu.yaml) |
| Italiano | `it` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_it.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_it.yaml) |
| 日本語 | `ja` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_ja.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_ja.yaml) |
| 한국어 | `ko` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_ko.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_ko.yaml) |
| Norsk bokmål | `nb` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_nb.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_nb.yaml) |
| Nederlands | `nl` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_nl.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_nl.yaml) |
| Polski | `pl` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_pl.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_pl.yaml) |
| Português | `pt` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_pt.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_pt.yaml) |
| Română | `ro` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_ro.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_ro.yaml) |
| Русский | `ru` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_ru.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_ru.yaml) |
| Svenska | `sv` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_sv.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_sv.yaml) |
| Türkçe | `tr` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_tr.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_tr.yaml) |
| Українська | `uk` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_uk.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_uk.yaml) |
| 简体中文 | `zh-Hans` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_zh-Hans.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_zh-Hans.yaml) |
| 繁體中文 | `zh-Hant` | [Import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update_zh-Hant.yaml) | [YAML](https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update_zh-Hant.yaml) |
<!-- languages:end -->

### 3. Create the automation

Go to **Settings → Automations & scenes → Blueprints**, select the blueprint, and save. The defaults are a good start:

| Option | Default |
|---|---|
| Home Assistant Core update entity | `update.home_assistant_core_update` |
| Rule 1: Home Assistant alerts | on |
| Rule 2: CVE security advisories | on |
| Minimum CVE severity | High and Critical |
| Back up before updating | on |
| Notify only (dry run) | off |
| Extra notification actions | none |

To try it first, turn on **Notify only**: it shows what it would install and installs nothing.

Extra notification actions run right before the install. They can use `{{ notify_title }}` and `{{ notify_message }}`, for example:

```yaml
- action: notify.mobile_app_my_phone
  data:
    title: "{{ notify_title }}"
    message: "{{ notify_message }}"
```

## What it does not do

- It does not install ordinary releases, add-ons, Home Assistant OS, or custom integrations. The Supervisor already updates itself.
- It cannot be faster than its sources. The orjson alert was published at 00:07 UTC on 11 December, after Nabu Casa had already started blocking remote access on 10 December.
- The alerts feed has no "security" field. Rule 1 trusts that an alert for all of Home Assistant Core with a fixed version means "everyone should update". In the feed today the only such alert is the orjson one, but what goes into the feed is a decision of the Home Assistant team, not of this blueprint.

## Troubleshooting

- **Repairs says the automation "uses an unknown action: `rest_command.ha_security_auto_update_alerts`"**: the package from step 1 is missing or Home Assistant was not restarted after adding it. Nothing is installed until it is there. Add the package instead of removing the action.
- **A notification says a source could not be read**: Home Assistant could not reach `alerts.home-assistant.io` or `api.github.com`. The notification disappears at the next successful check.
- **To see why it did or did not install**: open the automation and select **Traces**. The variables `alert_hits`, `advisory_hits` and `required` show what each rule found.

## Privacy

The only information that leaves your instance is your installed Core version, sent to `api.github.com` in the advisory query. Requests are anonymous. GitHub allows 60 anonymous requests per hour per IP address; the blueprint uses at most about 3.

## Contributing

Translations live in [`src/i18n/`](src/i18n), one file per language; the logic lives once in [`src/blueprint.template.yaml`](src/blueprint.template.yaml). The files in `blueprints/` are generated.

```sh
uv venv && uv pip install pytest-homeassistant-custom-component pyyaml
.venv/bin/python scripts/build.py      # regenerate blueprints and README tables
.venv/bin/python -m pytest             # run every blueprint in a real Home Assistant
```

The translations other than English and Italian have not been reviewed by native speakers yet. If one reads wrong in your language, a pull request is very welcome, as is a new language: copy `src/i18n/en.yaml`, translate the values, and keep the `{placeholders}` as they are.

## License

[MIT](LICENSE)
