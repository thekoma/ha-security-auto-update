# Security auto-update for Home Assistant Core

A Home Assistant blueprint that acts on a Home Assistant Core update **only when a security fix requires it**: it installs the update, notifies you, or runs your own actions. Ordinary releases stay manual, so breaking changes never arrive on their own.

## Why

On 10 December 2026 Nabu Casa turned off remote access for every instance running Home Assistant Core 2026.12.1 or older, because of critical vulnerabilities in orjson, a library Home Assistant used. The fix was 2026.12.2, and everybody had to install it by hand. Home Assistant has no setting for "install security fixes automatically". This blueprint adds one.

## How it decides

It acts when **at least one** of these rules is true:

| Rule | Source | Condition |
|---|---|---|
| 1. Home Assistant alert | [alerts.home-assistant.io](https://alerts.home-assistant.io), the feed behind Home Assistant's Repairs | An alert lists the package `homeassistant` (Core itself, not a single integration), has a `resolved_in_version` newer than the installed version, and its `affected_from_version`, if present, is not newer than the installed version. |
| 2. CVE | [GitHub-reviewed security advisories](https://github.com/advisories?query=ecosystem%3Apip+homeassistant) for the PyPI package `homeassistant` | The advisory affects the installed version (GitHub matches the version ranges), has a CVE ID, is not withdrawn, and has severity High or Critical (or only Critical, if you choose). |

Then:

- In "Install the update" mode it installs only if the available update is at least the fixed version. If the fix is not released yet, it waits and leaves a notification.
- If a source cannot be read, it installs nothing on that source's account and leaves a notification. Evidence from the other source still counts.
- It never reads titles or descriptions. Every decision uses structured fields: package, version, version range, CVE ID, severity.

The 10 December alert would have triggered rule 1. The check runs every 30 minutes, at startup, when Home Assistant's alerts create or clear a repair, and when a new Core version appears.

## What it does when a fix is needed

| Option "When a fix is needed" | What happens | Installation types |
|---|---|---|
| Install the update (default) | Installs the Core update as soon as it contains the fix. Until then it waits and notifies. | Home Assistant OS, Supervised |
| Notify only | Installs nothing. Notifies inside Home Assistant and runs "My actions". | All |
| Run my actions only | Installs nothing. Runs "My actions", for example a script that pulls a new Docker image and recreates the container. | All |

**My actions** run in every mode: before installing, while waiting for a fix, when only notifying, or instead of installing. They receive these variables:

| Variable | Content |
|---|---|
| `stage` | `install`, `waiting` (fix not released yet), `available` (notify only, fix released), `affected` (version sensor, so availability unknown), `custom` (run my actions only) |
| `installed` | Installed Core version |
| `latest` | Latest version offered by the update entity (empty with a version sensor) |
| `required` | `required.v` is the lowest version that fixes every problem found (empty if no fix exists yet) |
| `fix_available` | `true` if the update entity offers a version with the fix. Always `false` with a version sensor, where only your actions can know what is available |
| `hits` | List of problems: `id`, `title`, `fixed`, `source` (`alert` or `advisory`) |
| `reasons`, `notify_title`, `notify_message` | Ready-made text in the chosen notification language |

**Memory helper.** The check runs every 30 minutes. To run "My actions" only once for each new situation, create an `input_text` helper (**Settings → Devices & services → Helpers → Text**, maximum length 255) and select it in **Memory helper**. The automation stores there a fingerprint of the situation: stage, required version, number of problems, their IDs. "My actions" run again only when the fingerprint changes, and it is cleared when the problem is gone. Without the helper, "My actions" run at every check while the problem lasts. Installing is retried at every check either way.

## Requirements

- For "Install the update": Home Assistant OS or Supervised, so that the entity `update.home_assistant_core_update` exists.
- For Container and Core installations: the [Version integration](https://www.home-assistant.io/integrations/version/) with source "Local installation". Select its sensor (for example `sensor.current_version`) as **Version source**, and use "Notify only" or "Run my actions only".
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

### 2. Import the blueprint

[![Open your Home Assistant instance and show the blueprint import dialog with this blueprint pre-filled.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fthekoma%2Fha-security-auto-update%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsecurity_auto_update.yaml)

Or import this URL by hand: `https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation/security_auto_update.yaml`

### 3. Create the automation

Go to **Settings → Automations & scenes → Blueprints**, select the blueprint, and save. The defaults are a good start:

| Option | Default |
|---|---|
| Notification language | English (23 languages available) |
| Version source | `update.home_assistant_core_update` |
| Rule 1: Home Assistant alerts | on |
| Rule 2: CVE security advisories | on |
| Minimum CVE severity | High and Critical |
| When a fix is needed | Install the update |
| Back up before updating | on |
| My actions | none |
| Memory helper | none |

To try it first, choose **Notify only**: it shows what it would install and installs nothing.

Example of "My actions": a phone notification, plus a webhook to an external updater in "Run my actions only" mode, when a fixed version exists:

```yaml
- action: notify.mobile_app_my_phone
  data:
    title: "{{ notify_title }}"
    message: "{{ notify_message }}"
- if: "{{ stage == 'custom' and required.v != '' }}"
  then:
    - action: rest_command.my_updater   # defined by you, e.g. a webhook that pulls the new image
      data:
        version: "{{ required.v }}"
```

## What it does not do

- It does not install ordinary releases, add-ons, Home Assistant OS, or custom integrations. The Supervisor already updates itself.
- On Container and Core installations it cannot install anything itself: that is the job of "My actions".
- It cannot be faster than its sources. The orjson alert was published at 00:07 UTC on 11 December, after Nabu Casa had already started blocking remote access on 10 December.
- The alerts feed has no "security" field. Rule 1 trusts that an alert for all of Home Assistant Core with a fixed version means "everyone should update". In the feed today the only such alert is the orjson one, but what goes into the feed is a decision of the Home Assistant team, not of this blueprint.

## Troubleshooting

- **Repairs says the automation "uses an unknown action: `rest_command.ha_security_auto_update_alerts`"**: the package from step 1 is missing or Home Assistant was not restarted after adding it. Nothing is installed until it is there. Add the package instead of removing the action.
- **A notification says a source could not be read**: Home Assistant could not reach `alerts.home-assistant.io` or `api.github.com`. The notification disappears at the next successful check.
- **To see why it did or did not install**: open the automation and select **Traces**. The variables `alert_hits`, `advisory_hits` and `required` show what each rule found.

## Privacy

The only information that leaves your instance is your installed Core version, sent to `api.github.com` in the advisory query. Requests are anonymous. GitHub allows 60 anonymous requests per hour per IP address; the blueprint uses at most about 3.

## Contributing

Everything is in one file, [`blueprints/automation/security_auto_update.yaml`](blueprints/automation/security_auto_update.yaml). The notification texts are in the `messages` variable, one block per language.

```sh
uv venv && uv pip install pytest-homeassistant-custom-component pyyaml
.venv/bin/python -m pytest   # runs the blueprint in a real Home Assistant, in every language
```

Notification languages: English, Čeština, Dansk, Deutsch, Ελληνικά, Español, Suomi, Français, Magyar, Italiano, 日本語, 한국어, Norsk bokmål, Nederlands, Polski, Português, Română, Русский, Svenska, Türkçe, Українська, 简体中文, 繁體中文.

The translations other than English and Italian have not been reviewed by native speakers yet. If one reads wrong in your language, a pull request is very welcome, as is a new language: copy the `en` block under `messages`, translate the values, keep the `{placeholders}` as they are, and add the language to the `language` input.

## License

[MIT](LICENSE)
