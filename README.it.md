# Aggiornamento automatico di sicurezza per Home Assistant Core

[English](README.md)

Una blueprint per Home Assistant che installa un aggiornamento di Home Assistant Core **solo quando lo richiede una correzione di sicurezza**. Le release normali restano manuali, quindi i breaking change non arrivano mai da soli.

## Perché

Il 10 dicembre 2026 Nabu Casa ha disattivato l'accesso remoto a tutte le istanze con Home Assistant Core 2026.12.1 o precedente, a causa di vulnerabilità critiche in orjson, una libreria usata da Home Assistant. La correzione era la 2026.12.2 e tutti hanno dovuto installarla a mano. Home Assistant non ha un'impostazione per "installa da solo le correzioni di sicurezza". Questa blueprint la aggiunge.

## Come decide

Installa l'aggiornamento disponibile del Core quando **almeno una** di queste regole è vera:

| Regola | Fonte | Condizione |
|---|---|---|
| 1. Avviso Home Assistant | [alerts.home-assistant.io](https://alerts.home-assistant.io), il feed dietro le Riparazioni di Home Assistant | Un avviso indica il pacchetto `homeassistant` (il Core stesso, non una singola integrazione), ha una `resolved_in_version` più recente della versione installata e la sua `affected_from_version`, se presente, non è più recente della versione installata. |
| 2. CVE | [Avvisi di sicurezza revisionati da GitHub](https://github.com/advisories?query=ecosystem%3Apip+homeassistant) per il pacchetto PyPI `homeassistant` | L'avviso riguarda la versione installata (il confronto degli intervalli lo fa GitHub), ha un ID CVE, non è stato ritirato e ha gravità Alta o Critica (oppure solo Critica, se lo scegli). |

Poi:

- Installa solo se l'aggiornamento disponibile è almeno la versione correttiva. Se la correzione non è ancora uscita, aspetta e lascia una notifica.
- Se una fonte non è leggibile, non installa nulla sulla base di quella fonte e lascia una notifica. Quello che dice l'altra fonte vale comunque.
- Non legge mai titoli o descrizioni. Ogni decisione usa campi strutturati: pacchetto, versione, intervallo di versioni, ID CVE, gravità.

L'avviso del 10 dicembre avrebbe fatto scattare la regola 1. Il controllo parte ogni 30 minuti, all'avvio, quando gli avvisi di Home Assistant aprono o chiudono una riparazione e quando compare una nuova versione del Core.

## Requisiti

- Home Assistant OS o Supervised, così esiste l'entità `update.home_assistant_core_update`. Le installazioni Container e Core non possono aggiornarsi da sole.
- Home Assistant 2024.10 o successivo.
- Accesso a internet da Home Assistant verso `alerts.home-assistant.io` e `api.github.com`.

## Installazione

### 1. Aggiungi il package

La blueprint ha bisogno di due voci `rest_command`, e una blueprint non può definirle. Copia [`package/ha_security_auto_update.yaml`](package/ha_security_auto_update.yaml) in `config/packages/` e verifica che i package siano attivi in `configuration.yaml`:

```yaml
homeassistant:
  packages: !include_dir_named packages
```

Se non usi i package, incolla il blocco `rest_command:` direttamente in `configuration.yaml`. Riavvia Home Assistant.

### 2. Importa la blueprint nella tua lingua

Tutte le lingue contengono la stessa automazione; cambia solo il testo.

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

### 3. Crea l'automazione

Vai in **Impostazioni → Automazioni e scene → Blueprint**, scegli la blueprint e salva. I valori predefiniti vanno bene per iniziare:

| Opzione | Predefinito |
|---|---|
| Entità di aggiornamento di Home Assistant Core | `update.home_assistant_core_update` |
| Regola 1: avvisi di Home Assistant | attiva |
| Regola 2: avvisi di sicurezza CVE | attiva |
| Gravità minima della CVE | Alta e Critica |
| Backup prima dell'aggiornamento | attivo |
| Solo notifica (prova) | disattivo |
| Azioni di notifica aggiuntive | nessuna |

Per provarla prima, attiva **Solo notifica**: mostra cosa installerebbe e non installa nulla.

Le azioni di notifica aggiuntive partono subito prima dell'installazione e possono usare `{{ notify_title }}` e `{{ notify_message }}`, per esempio:

```yaml
- action: notify.mobile_app_il_mio_telefono
  data:
    title: "{{ notify_title }}"
    message: "{{ notify_message }}"
```

## Cosa non fa

- Non installa release normali, add-on, Home Assistant OS o integrazioni custom. Il Supervisor si aggiorna già da solo.
- Non può essere più veloce delle sue fonti. L'avviso orjson è stato pubblicato alle 00:07 UTC dell'11 dicembre, quando Nabu Casa aveva già iniziato a bloccare l'accesso remoto il 10 dicembre.
- Il feed degli avvisi non ha un campo "sicurezza". La regola 1 assume che un avviso su tutto Home Assistant Core con una versione correttiva significhi "aggiornate tutti". Oggi nel feed l'unico avviso di questo tipo è quello di orjson, ma cosa entra nel feed lo decide il team di Home Assistant, non questa blueprint.

## Risoluzione dei problemi

- **Le Riparazioni dicono che l'automazione "uses an unknown action: `rest_command.ha_security_auto_update_alerts`"**: manca il package del passo 1, oppure Home Assistant non è stato riavviato dopo averlo aggiunto. Finché non c'è, non viene installato nulla. Aggiungi il package invece di rimuovere l'azione.
- **Una notifica dice che una fonte non è leggibile**: Home Assistant non raggiunge `alerts.home-assistant.io` o `api.github.com`. La notifica sparisce al primo controllo riuscito.
- **Per capire perché ha installato o no**: apri l'automazione e scegli **Tracce**. Le variabili `alert_hits`, `advisory_hits` e `required` mostrano cosa ha trovato ogni regola.

## Privacy

L'unica informazione che esce dalla tua istanza è la versione del Core installata, inviata ad `api.github.com` nella richiesta degli avvisi. Le richieste sono anonime. GitHub concede 60 richieste anonime all'ora per indirizzo IP; la blueprint ne usa al massimo circa 3.

## Contribuire

Le traduzioni sono in [`src/i18n/`](src/i18n), un file per lingua; la logica sta una volta sola in [`src/blueprint.template.yaml`](src/blueprint.template.yaml). I file in `blueprints/` sono generati.

```sh
uv venv && uv pip install pytest-homeassistant-custom-component pyyaml
.venv/bin/python scripts/build.py      # rigenera blueprint e tabelle dei README
.venv/bin/python -m pytest             # esegue ogni blueprint in un vero Home Assistant
```

Le traduzioni diverse da inglese e italiano non sono ancora state riviste da madrelingua. Se una suona male nella tua lingua, una pull request è benvenuta, come una lingua nuova: copia `src/i18n/en.yaml`, traduci i valori e lascia i `{segnaposto}` come sono.

## Licenza

[MIT](LICENSE)
