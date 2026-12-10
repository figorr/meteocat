# Meteocat for Home Assistant
![Meteocat Banner](images/banner.png)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
![Python](https://img.shields.io/badge/Language-Python-blue)
[![Marketplace](https://img.shields.io/badge/Marketplace-Default-orange.svg)](https://www.home-assistant.io/integrations/marketplace/)
[![Validate](https://github.com/figorr/meteocat/actions/workflows/validate.yaml/badge.svg)](https://github.com/figorr/meteocat/actions/workflows/validate.yaml)
[![Release](https://github.com/figorr/meteocat/actions/workflows/release.yml/badge.svg)](https://github.com/figorr/meteocat/actions/workflows/release.yml)
![GitHub all releases](https://img.shields.io/github/downloads/figorr/meteocat/total)
![GitHub release](https://img.shields.io/github/downloads/figorr/meteocat/latest/total)
![Latest release](https://img.shields.io/github/v/release/figorr/meteocat?label=latest)
[![Breaking Changes](https://img.shields.io/badge/Breaking%20Changes-critical?logo=data:image/svg+xml;base64,PHN2ZyBpZD0iTGF5ZXJfMSIgZGF0YS1uYW1lPSJMYXllciAxIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMjIuODggMTExLjU0Ij48ZGVmcz48c3R5bGU+LmNscy0xe2ZpbGw6IzFhMWExYTt9LmNscy0ye2ZpbGw6I2ZmZWYxMTtmaWxsLXJ1bGU6ZXZlbm9kZDt9PC9zdHlsZT48L2RlZnM+PHRpdGxlPmNhdXRpb248L3RpdGxlPjxwYXRoIGNsYXNzPSJjbHMtMSIgZD0iTTIuMzUsODQuNDIsNDUuMjgsMTAuMmwuMTctLjI3aDBBMjMsMjMsMCwwLDEsNTIuNSwyLjY5LDE3LDE3LDAsMCwxLDYxLjU3LDBhMTYuNywxNi43LDAsMCwxLDkuMTEsMi42OSwyMi43OSwyMi43OSwwLDAsMSw3LDcuMjZxLjE5LjMyLjM2LjYzbDQyLjIzLDczLjM0LjI0LjQ0aDBhMjIuNDgsMjIuNDgsMCwwLDEsMi4zNywxMC4xOSwxNy42MywxNy42MywwLDAsMS0yLjE3LDguMzUsMTUuOTQsMTUuOTQsMCwwLDEtNi45Myw2LjZjLS4xOS4xLS4zOS4xOC0uNTguMjZhMjEuMTksMjEuMTksMCwwLDEtOS4xMSwxLjc1djBIMTcuNjFjLS4yMiwwLS40NCwwLS42NSwwYTE4LjA3LDE4LjA3LDAsMCwxLTYuMi0xLjE1QTE2LjQyLDE2LjQyLDAsMCwxLDMsMTA0LjI0YTE3LjUzLDE3LjUzLDAsMCwxLTMtOS41NywyMywyMywwLDAsMSwxLjU3LTguNzQsNy42Niw3LjY2LDAsMCwxLC43Ny0xLjUxWiIvPjxwYXRoIGNsYXNzPSJjbHMtMiIgZD0iTTksODguNzUsNTIuMTIsMTQuMTZjNS4yNC04LjI1LDEzLjU0LTguNDYsMTguODcsMGw0Mi40Myw3My42OWMzLjM5LDYuODEsMS43MSwxNi05LjMzLDE1Ljc3SDE3LjYxQzEwLjM1LDEwMy44LDUuNjcsOTcuNDMsOSw4OC43NVoiLz48cGF0aCBjbGFzcz0iY2xzLTEiIGQ9Ik01Ny41Nyw4Mi42OUE1LjQ4LDUuNDgsMCwwLDEsNjEsODEuMTFhNS42Niw1LjY2LDAsMCwxLDQuNDIsMS42Niw1LjUzLDUuNTMsMCwwLDEsMS42MiwzLjU0QTUuNiw1LjYsMCwwLDEsNjcsODcuNzJhNiw2LDAsMCwxLS40MiwxLjM0LDUuNTMsNS41MywwLDAsMS0yLjkyLDIuODQsNS43OSw1Ljc5LDAsMCwxLTQuNTctLjEsNS41MSw1LjUxLDAsMCwxLTIuODEtMi45NCw1LjMxLDUuMzEsMCwwLDEtLjM2LTEuMjcsNS45LDUuOSwwLDAsMS0uMDYtMS4zMmgwYTYuNDUsNi40NSwwLDAsMSwuNTctMiw0LjYsNC42LDAsMCwxLDEuMTQtMS41NlptOC4xNS0xMC4yNGMtLjE5LDQuNzktOC4zMSw0LjgtOC40OSwwLS44Mi04LjIxLTIuOTItMjcuNy0yLjg2LTM1LjQyLjA3LTIuMzgsMi0zLjc4LDQuNTYtNC4zMmExMS4xOSwxMS4xOSwwLDAsMSwyLjQ5LS4yNCwxMS43NywxMS43NywwLDAsMSwyLjUuMjVjMi42MS41NSw0LjY1LDIsNC42NSw0LjQ0di4yNEw2NS43Miw3Mi40NVoiLz48L3N2Zz4=&logoColor=white)](#-breaking-changes---upgrade-to-3x)

This is a project to obtain meteorological data from the Meteocat API inside the Home Assistant environment.

All the data is property of Meteocat ("Servei Meteorològic de Catalunya"). This project is only a tool to offer an easy and secure access to the meteorological data provided by the "Servei Meteorològic de Catalunya" API, so you can use the data for your personal use.

Commercial use of this project or the data obtained from the API is not allowed without prior permission from the author, in case of the project, or from the "Servei Meteorològic de Catalunya" in the case of the data provided by the API.

**NOTE:** Meteocat API requires to use an API_KEY, you should ask to (https://apidocs.meteocat.gencat.cat/documentacio/acces-ciutada-i-administracio/)

You should include the following plans when you ask for the API KEY, otherwise the integration would fail during setup:
- "Dades de la XEMA"
- "Dades de la XDDE"
- "Dades de Predicció"

If you didn't include the XDDE plan when you asked for your API Key, you can set the XDDE limit to "0" during the setup, but it is not the recommended setup.

> **Note:** Station (XEMA) data and the derived ETo values use **UTC** day boundaries. `eto_daily` resets at `00:00 UTC` (≈02:00 local in summer, ≈01:00 in winter in Spain). See the [Wiki](https://github.com/figorr/meteocat/wiki) for details.

# Credits

This is a personal project.

**Authors:**  
- [Figorr](https://github.com/figorr)

**Contributors:**  
- [mcasellas](https://github.com/mcasellas) 
  - contributed [c505f27](https://github.com/figorr/meteocat/commit/c505f27) - Improve Catalan translations
  - contributed [1c54bd9](https://github.com/figorr/meteocat/commit/1c54bd9) - Improved translations code and remove whitespaces.
  - contributed [521dc7d](https://github.com/figorr/meteocat/commit/521dc7d)	- Fixed coordinator lightning logs
  - contributed   - Propose a XDDE optional plan approach


## ⚠️ Breaking changes - Upgrade to 3.0.0 or later coming from prior versions

Version **3.0.0 and later** introduces a **breaking change** in how entities are identified.

### ⚠️ What this affects
- This affects any update **from a version prior to 3.0.0** to **any version 3.x or later**. 
- Entities now use **`town_id`** instead of `region_id` in their `unique_id`.  
- This change allows multiple integration entries that share the same `region_id` but different towns.  

### ✅ Recommended upgrade procedure
To avoid issues with duplicated or unavailable entities:

1. **Uninstall** the existing integration (v2.x).<br>
  🔗 See [Uninstallation Guide](https://github.com/figorr/meteocat/wiki/Uninstallation) for the proper way of removing prior versions.  
2. **Restart** Home Assistant.  
3. **Install v3.0.0 or later** and configure the integration again.  

### 🚨 If you update directly
If you update without uninstalling first:

- Old entities will remain as **Unavailable**.  
- New entities will be created (sometimes with a suffix like `2`).  
- You may need to manually **remove old entities** and update your automations, dashboards, or scripts to point to the new entities.

### 📑 Additional notes

- This change affects all entity types, including **sensors, diagnostic sensors, and alerts**.  
- Always backup your **Home Assistant configuration** before performing major upgrades.

## ⚠️ Entity IDs and Home Assistant 2026.6

Home Assistant **2026.6** (Home Assistant Core [PR #170560](https://github.com/home-assistant/core/pull/170560)) changed how `entity_id`s are generated, adding area and device prefixes when IDs are (re)created.

To keep `entity_id`s stable and predictable, this integration now sets them explicitly using the format:

```
sensor.meteocat_{station_id}_{town_name}_{sensor_name}
```

### ✅ What this means for existing installations

- Your current `entity_id`s are **kept as they are**. Updating the integration will **not** rename your entities and will **not** require you to update your automations, dashboards, or scripts.
- The new format only applies to **newly installed** integrations, or to entities whose IDs are **regenerated**.

### 🚨 If you regenerate entity IDs

If you (or Home Assistant) ever regenerate an entity ID (e.g. by using *Recreate entity IDs* in the entity settings, or after a Home Assistant upgrade that triggers regeneration), the new ID will follow the format above and your automations using that literal ID would need to be updated.

## Installation

Starting with Home Assistant 2026.11, [HACS is built into Home Assistant as the Marketplace](https://www.home-assistant.io/integrations/marketplace/). On Home Assistant 2026.10 or older, use the HACS instructions below.

### Home Assistant 2026.11 or newer - Marketplace

#### Install from the catalog

1. Go to `Settings > Marketplace`
1. Search for `Meteocat` and open its repository page
1. Select `Install` and follow the configuration instructions
1. Restart Home Assistant only if it asks you to do so

#### Install using a custom repository

Use this only if `Meteocat` is not available in the Marketplace catalog.

1. Go to `Settings > Marketplace`
1. Select `Add from link` and enter `https://github.com/figorr/meteocat`
1. Select `Add`. A GitHub connection is required for custom repositories
1. Open the `Meteocat` repository, select `Install`, and follow the configuration instructions

### Home Assistant 2026.10 or older - HACS

#### Install from the store

1. Go to `HACS`
1. Search for `Meteocat` and add it to HACS
1. Restart Home Assistant
1. Go to `Settings > Devices & Services`
1. Click `+ Add Integration`
1. Search for `Meteocat` and follow the configuration instructions

#### Install using a custom repository

1. Add a custom repository as described in the [HACS documentation](https://hacs.xyz/docs/faq/custom_repositories/)
1. Download the integration from HACS
1. Restart Home Assistant
1. Go to `Settings > Devices & Services`
1. Click `+ Add Integration`
1. Search for `Meteocat` and follow the configuration instructions

### Manually

Copy the `custom_components/meteocat` folder into the config folder.

## Configuration

To add a Meteocat device, go to `Settings > Devices & Services`, select `+ Add Integration`, and choose `Meteocat`.

On the first screen, enter:

- **API Key** (required): the key issued by Meteocat.
- **API key issue date** (recommended): the date the key was issued. It defaults to today, cannot be in the future, and is used to estimate expiry 12 months later.
- **Notify me before the API key expires** (optional): enables expiry reminders. It requires an issue date.

![Meteocat custom component login dialog](images/login.png)

The issue date and reminder setting are stored per config entry. Use the API key fingerprint sensor to identify entries that share the same API key. See [API key date and expiry reminders](#api-key-date-and-expiry-reminders) below.

After submitting your API Key you will be prompted to pick a town. The town picker is searchable: type part of the municipality name or its code to filter the list. The `+` button only lets you enter a search value; values that do not match a real municipality are rejected.

The screenshots show the initial field, the filtered list while typing, and the selected municipality code.

![Meteocat custom component town picker dialog](images/pick_town.png)

![Meteocat custom component town picker filtered](images/pick_town_search.png)

![Meteocat custom component town picker selected](images/pick_town_confirm.png)

Once you pick the town you will be prompted to pick a station from the list. These are the nearest stations to the picked town.

![Meteocat custom component station picker dialog](images/pick_station.png)

Then you will be asked to set the API limits from your plan.

![Meteocat custom component api limits setting dialog](images/api_limits.png)

Then you will be asked to pick an area for the device.

![Area](images/pick_area.png)

If the device is added successfully it should appear as shown.

![Device](images/devices.png)

This device will then have the entities shown below. The sensors are translated to your system language (according to tranlation folder: en, es, ca). Or English by default.

![Dynamic Sensors](images/dynamic_sensors.png)

![Diagnostic Sensors](images/diagnostic_sensors.png)

### API key date and expiry reminders

During setup, Meteocat asks for the API key issue date and whether expiry reminders should be enabled.

- The issue date is optional, but it is required to enable reminders.
- The API key is considered valid for 12 months from the issue date.
- Reminders are disabled by default. When enabled, a persistent notification is created 3 days before expiry at 09:00 local time.
- The configured issue date is only an estimate. When it is reached, the notification is updated to indicate that Meteocat may still accept the key temporarily.
- Reauthentication is started only when the Meteocat API actually rejects the key with a forbidden error, not solely because the configured date has passed.

If you are updating from an older version, the issue date may not be set. Go to `Settings > Devices & Services > Meteocat > Configure > Update API Key and limits`, leave the API Key field empty to keep the current key, set the issue date and enable the reminder if needed.

> The issue date and reminder setting are stored per config entry. Use the API key fingerprint sensor to identify entries that share the same API key.

### API key diagnostic sensors

The integration adds the following diagnostic sensors:

| Sensor | Description | Attributes |
| --- | --- | --- |
| **API Key Date** | API key issue date. The state uses ISO 8601 (`YYYY-MM-DD`), as expected for Home Assistant date sensors. | `expiry_date`, `days_until_expiry` |
| **API Key Reminder** | Whether expiry reminders are enabled (`enabled` / `disabled`). | |
| **API Key Fingerprint** | Short SHA-256 fingerprint of the API key. The API key itself is never exposed. | `entries_using_key` |

Entries with the same API key fingerprint share the same API key. The fingerprint is only used for identification and cannot be used to recover the original key.

### Public alert feed diagnostic sensor

The **Public Alert Feed** diagnostic sensor reports the health of the public SMP feed used to complement the official alerts API.

- `OK`: the feed is reachable. A `404` response is normal and means there are no alerts for that day.
- `Degraded`: a technical failure occurred, such as a timeout, DNS/HTTP error or invalid payload.
- `Unknown`: the feed has not been queried yet.

| Attribute | Description |
| --- | --- |
| `last_result` | `ok`, `no_alerts`, `error` or `unknown`. |
| `last_success` | Last successful feed query. |
| `last_200` | Last valid HTTP 200 response. |
| `last_error` | Last technical error, if any. |
| `last_http_status` | Last HTTP status received. |
| `http_statuses` | HTTP statuses for the last three-day query. |
| `consecutive_failures` | Number of consecutive technical failures. |
| `alerts` | Number of unique alert episodes in the latest feed, after removing duplicates repeated across the daily files and keeping the newest emission. |
| `region_id` | Configured comarca identifier. |
| `region_name` | Configured comarca name. |
| `alerts_region` | Number of unique feed alerts that affect the configured comarca, including periods that start later. |
| `alerts_region_meteors` | Number of distinct meteor types among those alerts. |
| `cache_age_seconds` | Age of the cached public feed. |

The general alert sensor (`sensor.*_alerts`) remains the source for active alerts merged from the API and the public feed, and counts one entry per meteor. `alerts_region` is a raw feed count: it can be higher because it includes future periods and does not merge the API.

## Changing Units

To change units select one of the entities and open the more info dialog and click the cog in the top right. This will bring up the settings for the entity. Then select `Unit of Measurement`, and a dropdown will appear where you can select the units you want.

![Entity more info settings dialog](images/change_units.png)

## Options

Once the integration is installed, you can reconfigure some parameters without having to remove and reinstall Meteocat.

Go to:
`Settings > Devices & Services > Meteocat > Configure`

You will see the following options:

- **Update API Key and limits**  
  Allows you to change the API key, its issue date, the expiry reminder setting, and all API plan limits at the same time.
  - Leave **API Key** empty to keep the current key.
  - Changing the issue date recalculates the estimated expiry date and reschedules the reminder.
  - The reminder is disabled by default. When enabled, it creates a persistent notification 3 days before expiry and updates it when the configured date is reached. It does not force reauthentication; reauthentication is only requested when Meteocat rejects the key.
  - When entering a different key, set its issue date so the reminder matches the new key.

- **Update limits only**  
  Allows you to adjust only the API plan limits, keeping the same API Key.

- **Regenerate assets**  
  If for any reason some files in the `assets` folder (`towns.json`, `stations.json`, `variables.json`, `symbols.json`, or `stations_<town_id>.json`) are missing or outdated, you can regenerate them directly from the options menu.  
  > ℹ️ If the Meteocat API is not available at that moment, the integration will still start, and you can retry regeneration later.

- **Update coordinates and elevation**  
  Change the default station coordinates and elevation that were set during the first setup. So you can use your location coordinates and elevation for more accurate sun and moon data.

- **Force data update**  
  Force the data update for just one or even for multiple options at a time. Please be aware of your quota limits, each data update will consume an API call. If you force the data update for example for hourly and daily data at the same time ... this means 2 API calls, not just one.

> The **API Key Date** and **API Key Reminder** diagnostic sensors reflect the current options. Use the **API Key Fingerprint** sensor to identify entries that share the same API key.

### Accessing the Options Menu

You can access the Options Menu in two ways, both inside the integration:

- **Setup Options**  

  ![Setup Options menu](images/setup_options.png)

- **System Options**  

  ![System Options menu](images/system_options.png)

  Once you are inside, you will see the following options:  

  ![Available Options](images/options.png)


## Uninstallation

To correctly uninstall the integration:

- If you are upgrading due to **breaking changes**, remove all configured entries from  
  **Settings > Devices & Services > Integrations**, restart Home Assistant, and reinstall the new version.  
- If you want to **completely remove Meteocat**, after removing the entries and restarting, uninstall the integration from the **Marketplace** on Home Assistant 2026.11 or newer (open the `Meteocat` repository, then select the three dots menu > `Uninstall`) or from **HACS > Integrations** on Home Assistant 2026.10 or older.

👉 For detailed steps with screenshots, check the [Uninstallation Guide](https://github.com/figorr/meteocat/wiki/Uninstallation).

## Custom Meteocat Card available

Meteocat integration has its own weather card.

To install the card, please follow the instructions from its own repository, [🎫 Meteocat Card](https://github.com/figorr/meteocat-card).

![Meteocat Card with alerts](images/daily_forecast_3_alerts.png)

![Meteocat Card Astronomy tab](images/astronomy_tab.png)

# Documentation

For more detailed information about:
- Installation and configuration  
- Usage examples  
- Extra attributes in sensors  
- Known issues and troubleshooting  

please visit the [📖 Meteocat Wiki](https://github.com/figorr/meteocat/wiki).

# Contributing

1.  [Check for open features/bugs](https://github.com/figorr/meteocat/issues)
    or [initiate a discussion on one](https://github.com/figorr/meteocat/issues/new/choose).
2.  [Fork the repository](https://github.com/figorr/meteocat/fork).
3.  Install the dev environment: `make init`.
4.  Enter the virtual environment: `pipenv shell`
5.  Code your new feature or bug fix.
6.  Write a test that covers your new functionality.
7.  Update `README.md` with any new documentation.
8.  Run tests and ensure 100% code coverage for your contribution: `make coverage`
9.  Ensure you have no linting errors: `make lint`
10. Ensure you have typed your code correctly: `make typing`
11. Add yourself to `AUTHORS.md`.
12. Submit a pull request!

# License

[Apache-2.0](LICENSE). By providing a contribution, you agree the contribution is licensed under Apache-2.0.

# API Reference

[See the docs 📚](https://apidocs.meteocat.gencat.cat/section/informacio-general/).