# Last One Out

[![CI](https://github.com/druelle-mobile/ha-last-one-out/actions/workflows/ci.yml/badge.svg)](https://github.com/druelle-mobile/ha-last-one-out/actions/workflows/ci.yml)

**English** · [Français](docs/README.fr.md) · [Deutsch](docs/README.de.md) · [Español](docs/README.es.md)

*Last one out arms the alarm.*

A Home Assistant automation blueprint that arms your alarm in away mode a few minutes after the last person has gone. It works with any `alarm_control_panel` entity, or with your own script.

**It starts in simulation mode.** Until you turn that off, it only writes what it would have done and never touches the alarm.

> [!NOTE]
> Not yet tried with a real alarm. The automated tests run it in a real Home Assistant with a simulated panel. Reports are welcome, whether it works or not.

<img src="docs/images/editor-en.png" width="560" alt="The blueprint in the automation editor, with simulation mode on">

## What it does

- Arms once everyone has been gone for a set time without interruption (10 minutes by default, 1 to 60).
- **Never disarms.** If somebody comes back after arming, they disarm the alarm themselves.
- A person whose location is `unknown` or `unavailable` is never counted as gone.
- A "someone is staying home" switch blocks arming.
- Motion or occupancy sensors inside can restart the countdown (optional).
- After a restart of Home Assistant while everyone is away, it counts down again and arms.
- Leaves an alarm that is arming, pending or triggered alone.
- After arming, checks that the panel really changed state and reports a failure if not.

Other blueprints cover part of this, and one of them may suit you better. If you use Alarmo with a Ring keypad, look at the [Advanced Ring Keypad V2 blueprint](https://community.home-assistant.io/t/advanced-ring-keypad-v2-blueprint-for-home-assistant-alarmo/1010017). If you want open-door checks, or an "arm anyway" or "disarm" button on your phone, look at [ChuckBuilds/ha-blueprints](https://github.com/ChuckBuilds/ha-blueprints).

## Requirements

- Home Assistant 2024.10 or later.
- One `person` per member of the household, each with a working tracker.
- The logbook, which is part of the default configuration. If you removed `default_config`, add `logbook:` to your configuration, otherwise reports fail.

## Installation

1. Import the blueprint in your language. They work the same way; only the texts change.

   | | |
   | --- | --- |
   | English | [![Import the English blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fdruelle-mobile%2Fha-last-one-out%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Flast_one_out%2Flast_one_out.yaml) |
   | Français | [![Importer le blueprint en français](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fdruelle-mobile%2Fha-last-one-out%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Flast_one_out%2Flast_one_out_fr.yaml) |
   | Deutsch | [![Den deutschen Blueprint importieren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fdruelle-mobile%2Fha-last-one-out%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Flast_one_out%2Flast_one_out_de.yaml) |
   | Español | [![Importar el blueprint en español](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fdruelle-mobile%2Fha-last-one-out%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Flast_one_out%2Flast_one_out_es.yaml) |

2. Go to **Settings > Automations & scenes > Blueprints** and create an automation from it.
3. Choose your panel and the people. Leave simulation on.

To install it by hand instead, copy the file to `config/blueprints/automation/last_one_out/`, then reload the automations in **Settings > Tools > YAML** (**Developer tools > YAML** in older versions). The files are [`last_one_out.yaml`](blueprints/automation/last_one_out/last_one_out.yaml) for English, [`last_one_out_fr.yaml`](blueprints/automation/last_one_out/last_one_out_fr.yaml) for French, [`last_one_out_de.yaml`](blueprints/automation/last_one_out/last_one_out_de.yaml) for German or [`last_one_out_es.yaml`](blueprints/automation/last_one_out/last_one_out_es.yaml) for Spanish.

For guests, create a toggle helper (**Settings > Devices & services > Helpers**), for example "Someone is staying home", and select it in the blueprint.

## Using your own arming action

By default the blueprint calls `alarm_control_panel.alarm_arm_away` on the panel you selected. If your alarm is armed by a script, replace the action:

```yaml
arm_action:
  - action: script.my_alarm_set_mode
    data:
      mode: away
```

If your panel needs a code to arm, add it to the default action:

```yaml
arm_action:
  - action: alarm_control_panel.alarm_arm_away
    target:
      entity_id: "{{ alarm_panel }}"
    data:
      code: !secret alarm_code
```

`!secret` only works if you write the automation in a YAML file. In the visual editor the code is stored as plain text.

Your action is not run in simulation mode, so **run it once by hand before you turn simulation off**. If it calls an action that does not exist, or contains a `stop`, the automation ends there without a report. Home Assistant shows the error in the automation's trace and in its log. Put complex logic in a script and call the script.

## Try it for a week

1. Create the automation with simulation on. Do not change how you use your alarm.
2. Live normally for a week. Include a short errand, a day when one person stays home, a guest, and if you can a restart of Home Assistant while everyone is out.
3. Open the automation's activity (logbook). Home Assistant keeps 10 days of history by default, so look before then.
4. Compare each line with what really happened:

<img src="docs/images/activity-en.png" width="640" alt="The activity of the automation: arming blocked by the switch, then a simulated arming">

| What you see | What to do |
| --- | --- |
| `would have been armed now` while the house was empty | Correct. |
| `would have been armed now` while somebody was in | Do not turn simulation off. Find out who was not detected, then fix their tracker, add an indoor motion sensor, or use the switch. |
| No line although the house was empty for longer than the delay | A phone was probably still seen as home. Look at the history of each `person`. |
| `the location of ... is not known` | That tracker drops out. Fix it, or the alarm will not be armed on those days. |
| `the alarm is armed_home: left alone` | If you normally leave the alarm in home mode, add "Armed home" under **Arming**. |

Turn simulation off only after a week with no line in the second row. In simulation the panel is never armed, so a tracker that drops out while you are away can produce more than one line for the same absence.

To also get a notification, add an action under **Reports**:

```yaml
report_action:
  - action: notify.mobile_app_my_phone
    data:
      message: "{{ message }}"
```

The variable `outcome` is `simulated`, `armed`, `failed`, `uncertain` or `skipped`. By default the action does not run for `skipped`.

## Good to know

- **Flat phone at home.** Its owner normally stays `home`, so the alarm is not armed.
- **Phone that dies while its owner is out.** The person stays `not_home`, even after they come back. If everyone else then leaves, the alarm can be armed with that person inside. No setting based on phones alone can detect this. Indoor motion sensors reduce the risk, but somebody asleep or sitting still will not be noticed.
- **People without a tracked phone** are invisible. Use the switch.
- **Zones near your home.** A person shown in another zone, such as a "Garden" zone, is not `home` and counts as gone.
- **Your alarm's own app.** Turn off geofencing and schedules in the manufacturer's app, or let only one system decide. If the other system changes the mode after this blueprint has armed, the blueprint does not change it back.
- **Disarming remotely while everyone is away.** The alarm stays off until the next departure. A restart of Home Assistant, a change to this automation, or a tracker that drops out and comes back starts a new countdown. If you are letting somebody in, turn on the "staying home" switch as well.
- **The "Run" button** of the automation does nothing, on purpose.
- **Pets** can trigger motion sensors and prevent arming. Leave those sensors out.
- **This is a convenience, not a guarantee.** Check that your alarm is armed when it matters.

## Updating

Home Assistant does not update blueprints on its own. In **Settings > Automations & scenes > Blueprints**, open the menu of the blueprint and choose **Re-import blueprint**. If you installed it by hand, replace the file with the one in the same language from the [latest release](https://github.com/druelle-mobile/ha-last-one-out/releases/latest), then reload the automations. Your settings are kept. The installed version is `blueprint_version` in the automation's traces, under **Changed variables**.

## Development

The scenarios in [`tests/scenarios.py`](tests/scenarios.py) run the blueprint in a real, throwaway Home Assistant core with shortened delays. They cover departures, returns, lost trackers, restarts, guests and panel problems. They do not connect to your Home Assistant and need no hardware.

You need the Python version written in [`tests/.python-version`](tests/.python-version), preferably in a virtual environment:

```
pip install -r tests/requirements.txt
python tests/run.py
```

This takes a little over a minute. Add a word to run only some scenarios, for example `python tests/run.py restart`. If scenarios fail on a slow computer, try `--jobs 2`.

The logbook is replaced by a stand-in, and the visual editor is not tested.

Home Assistant has no translations for blueprints, so there is one file per language. Edit only the English blueprint and the files in [`translations/`](translations), then run `python translations/build.py`. The CI fails if a text is not translated. To add a language, copy one of them under its code, translate it, and add the generated file to `release-please-config.json`.

The CI runs the scenarios with the oldest version of Home Assistant that the blueprint accepts and with the current one. Every Monday, a workflow opens a pull request if a new version of Home Assistant is out, and tries the beta if there is one. Dependabot looks after the rest. Nothing is merged without a review.

Versions follow [semantic versioning](https://semver.org) and are computed from the titles of merged pull requests: `fix:` leads to 1.2.**4**, `feat:` to 1.**3**.0 and `feat!:` to **2**.0.0. `docs:`, `ci:`, `test:`, `refactor:` and `chore:` do not lead to a new version. A release pull request gathers the changes; merging it publishes the version. GitHub holds the checks of pull requests opened by a workflow: start them with **Approve workflows to run**.

## License

[MIT](LICENSE)
