# Changelog

## [0.2.0](https://github.com/druelle-mobile/ha-last-one-out/compare/v0.1.0...v0.2.0) (2026-12-31)


### New

* add French, German and Spanish versions ([e982305](https://github.com/druelle-mobile/ha-last-one-out/commit/e98230544fba6ef57861cdf1ae364b8b5e32ee08))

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
