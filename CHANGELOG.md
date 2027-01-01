# Changelog

## [0.3.0](https://github.com/druelle-mobile/ha-last-one-out/compare/v0.2.0...v0.3.0) (2027-01-01)


The blueprint can now be installed in one click, in your language. It works exactly as in 0.2.0.

### New

* Import buttons in the four guides, one for each language. Installing by hand is still described.
* Each blueprint knows its own address, so **Re-import blueprint** in Home Assistant brings the new version in the same language.
* The guides now say that the blueprint has not been tried with a real alarm yet.

### If you installed 0.1.0 or 0.2.0 by hand

An imported blueprint goes into another folder (`druelle-mobile` instead of `last_one_out`), so it appears next to the old one. To move an existing automation, edit it as YAML and change `path`, for example to `druelle-mobile/last_one_out.yaml`. The settings have the same names, so they are kept. You can then delete the old blueprint. You can also keep installing by hand: nothing changes in that case.

### Known limits

* Importing takes the blueprint from the `main` branch, which can be slightly ahead of the latest release.
* Not yet tried with a real alarm. The scenarios run in a real Home Assistant core with a simulated panel.
* The German and Spanish texts have not been reviewed by native speakers. Corrections are welcome.

Needs Home Assistant 2024.10 or later. Tested in English with 2024.10.0 and 2026.12.4, and in the other languages with 2026.12.4.

## [0.2.0](https://github.com/druelle-mobile/ha-last-one-out/compare/v0.1.0...v0.2.0) (2026-12-31)


The blueprint now exists in four languages. It works exactly as in 0.1.0: only the texts are new.

### New

* The blueprint in French, German and Spanish: settings, descriptions and the messages in the activity log. There is one file per language, because Home Assistant cannot translate a blueprint.
* A guide in each language: [Français](https://github.com/druelle-mobile/ha-last-one-out/blob/main/docs/README.fr.md), [Deutsch](https://github.com/druelle-mobile/ha-last-one-out/blob/main/docs/README.de.md), [Español](https://github.com/druelle-mobile/ha-last-one-out/blob/main/docs/README.es.md).
* Screenshots of the settings and of the activity log after a simulated arming.

### Fixes

* The guide gives the right place to reload automations in recent versions of Home Assistant: **Settings > Tools > YAML**.

### Which file to take

| Language | File |
| --- | --- |
| English | `last_one_out.yaml` |
| Français | `last_one_out_fr.yaml` |
| Deutsch | `last_one_out_de.yaml` |
| Español | `last_one_out_es.yaml` |

To change the language of an existing automation, add the new file, reload the automations, then edit the automation as YAML and replace the file name in `path`. The settings are the same in every language, so they are kept.

### Known limits

* The German and Spanish texts have not been reviewed by native speakers. Corrections are welcome.
* The state of the alarm stays in English in the messages, for example `disarmed`.
* Not yet tried with a real alarm. The scenarios run in a real Home Assistant core with a simulated panel.

Needs Home Assistant 2024.10 or later. Tested in English with 2024.10.0 and 2026.12.4, and in the other languages with 2026.12.4.

## 0.1.0 (2026-12-31)


First version. It starts in simulation mode: it writes what it would have done, and does not touch the alarm until you turn simulation off.

### New

* Arms any `alarm_control_panel` in away mode once everyone has been gone for a set time (10 minutes by default). It never disarms.
* Simulation mode, on by default, to compare with real life before trusting it.
* Your own arming action, for example a script, instead of the standard one.
* "Someone is staying home" switches that block arming.
* Motion or occupancy sensors inside that restart the countdown (optional).
* A person whose location is unknown or unavailable is never counted as gone.
* A new countdown after a restart of Home Assistant while everyone is away.
* An alarm that is arming, pending or triggered is left alone. An unavailable panel is waited for.
* Checks that the panel really armed, and reports a failure if not.
* Reports in the activity log, and an optional action to get notifications.

### Known limits

* If a phone dies while its owner is out, that person still counts as gone after coming back. Indoor motion sensors reduce the risk.
* An arming action that does not exist, or that contains a `stop`, ends the run without a report. Run your action once by hand before turning simulation off.
* Not yet tried with a real alarm. The scenarios run in a real Home Assistant core with a simulated panel.

Needs Home Assistant 2024.10 or later. Tested with 2024.10.0 and 2026.12.4.
