<h1 align="center">Enphase Envoy D7 for Home Assistant</h1>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=hawkinslabdev&repository=homeassistant-envoy_d7&category=integration"><img src="https://img.shields.io/badge/Home_Assistant-Add_HACS_repository-41BDF5?logo=homeassistant&logoColor=white" alt="Add HACS repository"></a>
  <a href="https://github.com/hawkinslabdev/homeassistant-envoy_d7/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/hawkinslabdev/homeassistant-envoy_d7/tests.yml?branch=main&label=tests" alt="Tests"></a>
  <a href="https://github.com/hawkinslabdev/homeassistant-envoy_d7/releases"><img src="https://img.shields.io/github/v/release/hawkinslabdev/homeassistant-envoy_d7" alt="Release"></a>
  <img src="https://img.shields.io/badge/Envoy_firmware-7.x-blue.svg" alt="Envoy firmware 7.x">
</p>

Enphase Envoy D7 is a Home Assistant integration that reads solar production, home consumption, battery and grid status from an Enphase Envoy with firmware 7.x. It reads the data over your own network and uses your Enlighten account to get an access token.

## Installation

[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=hawkinslabdev&repository=homeassistant-envoy_d7&category=integration)

1. Install [HACS](https://hacs.xyz/) if you do not have it yet.
2. Select the button above and download **Enphase Envoy (DEV)**.
3. Restart Home Assistant.
4. Go to **Settings** > **Devices & services** > **Add integration** and select **Enphase Envoy (DEV)**.
5. Enter the IP address of the Envoy, your Enlighten username and password, and the Envoy serial number. Select **Use Enlighten**.

Your Envoy appears under **Settings** > **Devices & services**. This integration uses the same domain as the built-in Enphase Envoy integration and replaces it while installed.

<details>
<summary>Known limitations</summary>

<br>

- Setup can take a few login attempts before the Enphase authentication service returns a valid token.
- On systems with an Enpower Smart Switch (ATS), a bug in common Envoy firmware versions restarts the Envoy when the grid goes up or down.
- The Envoy returns more battery data than the integration shows, such as the `led_status` values. Enphase does not document what these values mean.
- With Encharge battery storage, **home consumption includes battery charge and discharge power**, because of where the consumption CTs are placed. To measure the home load by itself, put a separate set of CTs on your main load panel. The difference between the two is the battery charge or discharge power.

</details>

## Credits

This project started from [jrutski/home_assistant_envoy_d7_fw](https://github.com/jrutski/home_assistant_envoy_d7_fw), a fork of [briancmpbll/home_assistant_custom_envoy](https://github.com/briancmpbll/home_assistant_custom_envoy), and builds on work by @DanBeard.
