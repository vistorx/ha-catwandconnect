# Changelog

What changed in each version of the CatWandConnect integration for Home Assistant. Home Assistant offers each new version in **Settings** and in the Marketplace (HACS before Home Assistant 2026.11); restart Home Assistant afterwards.

## Unreleased

## 0.3.1 - 2026-12-30

**Your robot's PIN stays private.** Nobody looking at your screen can read it any more while you type it in Home Assistant.

### Highlights

- **Your PIN stays hidden.** When you add a robot that has a Settings PIN, or type its new PIN, Home Assistant now masks it as you type.

### Update

In Home Assistant, open **Settings**, install the CatWandConnect update, then restart Home Assistant. Robots already added keep working, there is nothing to type again.

## 0.3.0 - 2026-12-22

**Your cat's Play sessions, planned and followed from Home Assistant.** The robot's Schedule, its speed slider, the end of the running session and a history of what happened, all in Home Assistant. Some of it needs a recent robot firmware: what yours doesn't have simply isn't created, and appears by itself after its update.

### Highlights

- **Your robot's Schedule, in Home Assistant.** With a firmware that has the Schedule (vistorx/CatWandConnect#176), the robot starts Play sessions by itself at the times set on its page. Two new switches, *Schedule* (pauses every slot, for the holidays) and *Automatic sessions* (blocks every session the robot starts by itself), and a *Next Play session* sensor that shows when the next one starts. With an older firmware they aren't created, and they appear by themselves after the robot's update.
- **The Schedule survives a power cut.** The integration gives the robot the time and the summer-time changes to come each time it connects, then every hour, so the robot plays at the right hour without opening its page.
- **The speed slider in Home Assistant.** A new *Speed* number (`number.catwandconnect_speed`, 10–100 %) is the robot's main-screen speed slider: change how fast the wand moves, joystick card included, and see it follow when someone moves it on the robot's page. The ready-made dashboard on the CatWandConnect website has it next to the joystick. Works with the firmware you already have.
- **When does the Play session end?** A new *Play session end* sensor (`sensor.catwandconnect_play_session_end`) shows when the running Play session ends, as "in 7 minutes" on your dashboards, and reads *Unknown* when no session runs. Use it in automations, for example to be told a few minutes before the robot Stows. Works with the firmware you already have.
- **Play session events.** A new *Play session* event entity fires each time a Play session starts, ends, is stopped (Stop, Stow, the joystick…) or is refused (busy, not calibrated), with where it came from and why, for your automations. A *Sessions today* sensor counts the sessions started since midnight. They need a robot firmware with the Play session journal (vistorx/CatWandConnect#239); with an older one they aren't created, and they appear by themselves after the robot's update.
- **Stopped from the robot's Stop button.** With a firmware that supports the optional Stop button on the robot (vistorx/CatWandConnect#238), the *Play session* event says when a session was stopped with it: `source` is `stop_button`, shown as *Stop button*. Nothing changes with an older firmware.
- **The robot knows the time.** The integration gives the robot Home Assistant's time and time zone each time it connects, so the robot's journal shows when things happened. The robot still never connects to the internet.
- **The new CatWandConnect icon in Home Assistant.** The integration now shows the new CatWandConnect icon (a wand and its feather) in Settings → Devices & services and in the Marketplace, and its page in the Marketplace no longer shows a broken image at the top. Restart Home Assistant after the update to see it.
- **Report a problem in the right place.** Bugs in the integration now have their own form, in [this repository](https://github.com/vistorx/ha-catwandconnect/issues/new/choose); Home Assistant's *Known issues* link opens it too. Problems with the robot itself stay in the main CatWandConnect repository.

### Update

Home Assistant offers the update in **Settings** and in the Marketplace (HACS before Home Assistant 2026.11). Restart Home Assistant afterwards.

### Known issues

- The Schedule and the Stop button need the robot's next firmware, 0.3.0-beta.3, not released yet.

## 0.2.0 - 2026-10-15

**Robot updates, right in Home Assistant.** Home Assistant now tells you when a new CatWandConnect firmware is out and installs it on your robot in one click, without a computer or a USB cable.

### Highlights

- **Firmware update entity.** Each robot gets a *Firmware* entity showing the version it runs and the latest one for its Update channel (Stable, or Beta if it runs a beta). When a newer one is out, Home Assistant shows its usual update badge in **Settings**, with the release notes.
- **Install in one click.** **Install** downloads the right firmware for your robot's chip, sends it to the robot (using your Settings PIN if you set one) and shows the progress. The robot restarts on the new version; settings, Calibration and Wi-Fi are kept, and a failed update leaves the current firmware running. It waits while your cat is playing: Install is refused during a Play session, a Calibration or a Speed tuning. See [Firmware updates](https://github.com/vistorx/ha-catwandconnect#firmware-updates).

### Update

In HACS, open CatWandConnect → **Update**, then restart Home Assistant. The *Firmware* entity appears on each robot's device page, under *Configuration*. Updates show up once the CatWandConnect website publishes them for Home Assistant; until then the entity simply shows the installed version.

## 0.1.3 - 2026-10-15

**The joystick card, now on every screen.** A fix for "Custom element doesn't exist catwandconnect-joystick-card" on phones and in the Home Assistant app.

### Highlights

- **Joystick card fixed next to other custom cards.** Some dashboard cards (installed with HACS) swap the browser's list of custom cards while the page loads. When that happened after the joystick had loaded, the dashboard no longer found it and showed "Custom element doesn't exist". The card now registers itself again in that case, so it shows up on phones, in the app and on computers alike.

### Update

In HACS, open CatWandConnect → **Update**, restart Home Assistant, then reload the dashboard (in the app: close it and open it again).

## 0.1.2 - 2026-10-14

**The joystick in your pocket.** The joystick card now works in the Home Assistant app on your phone, and Home Assistant tells you each time it hears your robot on the network.

### Highlights

- **Joystick card in the companion app.** The card showed "Configuration error" in the Home Assistant app on phones. It is now added to your dashboard resources by itself, so the app loads it too. Nothing to set up.

- **See whether Home Assistant hears your robot.** With debug logging on for CatWandConnect, each announcement of the robot leaves a line in the log (`Robot <id> announced at <address>`). No line? Your network blocks it: in a virtual machine, use a bridged network adapter. A line but no card? The robot is already added.

### Update

In HACS, open CatWandConnect → **Update**, then restart Home Assistant. On your phone, if the card still shows an error, clear the app's frontend cache once: Settings → Companion app → Troubleshooting → **Reset frontend cache**.

## 0.1.1 - 2026-10-14

**Move the wand with your finger, right from Home Assistant.** The new joystick card works like the robot's own page: hold and drag, the wand follows; let go, it stops.

### Highlights

- **Joystick card.** Add *CatWandConnect joystick* to a dashboard and move the wand with your finger, like on the robot's own page: it follows while you hold, and stops when you let go or close the app. It shows the Activity and positions, and greys out while the robot is offline. See [Joystick card](https://github.com/vistorx/ha-catwandconnect#joystick-card).
- **The ready-made dashboards work in every language.** Entity ids are now always in English (`switch.catwandconnect_play_session`), as in the guide, even when Home Assistant is in French; names stay translated.

### Update

In HACS, open CatWandConnect → **Update**, restart Home Assistant, then reload the page (pull down in the app) so the joystick card appears in the card picker. A robot added with 0.1.0 in another language than English keeps its entity ids: to get the English ones, remove the robot from **Settings → Devices & services → CatWandConnect** and add it again, or rename the ids on each entity's settings.

## 0.1.0 - 2026-10-14

**Your robot in Home Assistant, without MQTT.** The integration finds CatWandConnect on your network by itself: click **Add**, and the Play session, Stow, positions and speeds are on your dashboard, updated live within a second.

### Highlights

- **Found by itself.** The robot shows under *Discovered*; or add it by IP address or `.local` name. Type the Settings PIN only if you set one.
- **Eight entities, live:** Play session switch and Session duration, Stow button, Activity, position and maximum speed of each axis, in English and French.
- **Looks after itself.** It reconnects after a power cut, asks for the new PIN when you change it, and tells you plainly when the robot's firmware needs an update.
- **Help made easy.** Download redacted diagnostics from the integration's page and attach them to a [bug report](https://github.com/vistorx/CatWandConnect/issues/new/choose).
- **Ready-made dashboard** to copy and paste, in the [Home Assistant guide](https://vistorx.github.io/CatWandConnect/home-assistant/).

### Requirements

CatWandConnect firmware 0.2.0-beta.2 or later, Home Assistant 2026.10 or later, and [HACS](https://hacs.xyz/).
