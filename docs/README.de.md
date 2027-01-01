# Last One Out

[English](../README.md) · [Français](README.fr.md) · **Deutsch** · [Español](README.es.md)

*Wer zuletzt geht, schaltet den Alarm scharf.*

Ein Automations-Blueprint für Home Assistant, der deine Alarmanlage einige Minuten, nachdem die letzte Person gegangen ist, in den Abwesend-Modus schaltet. Er funktioniert mit jeder `alarm_control_panel`-Entität oder mit deinem eigenen Skript.

**Er startet im Simulationsmodus.** Solange du die Simulation nicht ausschaltest, schreibt er nur auf, was er getan hätte, und rührt die Alarmanlage nicht an.

> [!NOTE]
> Noch nicht mit einer echten Alarmanlage erprobt. Die automatischen Tests lassen ihn in einem echten Home Assistant mit einer simulierten Anlage laufen. Rückmeldungen sind willkommen, ob es klappt oder nicht.

<img src="images/editor-de.png" width="560" alt="Der Blueprint im Automationseditor, mit eingeschaltetem Simulationsmodus">

## Was er macht

- Schaltet scharf, sobald alle eine bestimmte Zeit ohne Unterbrechung weg sind (standardmäßig 10 Minuten, 1 bis 60).
- **Schaltet niemals unscharf.** Wer nach dem Scharfschalten zurückkommt, muss die Anlage selbst unscharf schalten.
- Eine Person, deren Standort `unknown` oder `unavailable` ist, gilt nie als abwesend.
- Ein Schalter „Jemand bleibt zu Hause“ verhindert das Scharfschalten.
- Bewegungs- oder Anwesenheitssensoren im Haus können die Verzögerung neu starten (optional).
- Startet Home Assistant neu, während alle weg sind, beginnt die Verzögerung von vorn, danach wird scharf geschaltet.
- Rührt eine Alarmanlage nicht an, die gerade scharf schaltet, wartet oder ausgelöst hat.
- Prüft nach dem Scharfschalten, ob die Anlage ihren Zustand wirklich geändert hat, und meldet sonst einen Fehler.

Andere Blueprints decken einen Teil davon ab, und vielleicht passt einer davon besser zu dir. Wenn du Alarmo mit einem Ring-Tastenfeld nutzt, sieh dir den [Blueprint Advanced Ring Keypad V2](https://community.home-assistant.io/t/advanced-ring-keypad-v2-blueprint-for-home-assistant-alarmo/1010017) an. Wenn du offene Türen prüfen oder auf dem Telefon eine Taste zum trotzdem Scharfschalten oder zum Unscharfschalten haben möchtest, sieh dir [ChuckBuilds/ha-blueprints](https://github.com/ChuckBuilds/ha-blueprints) an. Beide sind auf Englisch.

## Voraussetzungen

- Home Assistant 2024.10 oder neuer.
- Eine `person`-Entität für jedes Mitglied des Haushalts, jeweils mit einem funktionierenden Tracker.
- Das Logbuch (`logbook`), das zur Standardkonfiguration gehört. Wenn du `default_config` entfernt hast, füge `logbook:` zu deiner Konfiguration hinzu, sonst schlagen die Meldungen fehl.

## Installation

1. Importiere die deutsche Version des Blueprints:

   [![Den deutschen Blueprint importieren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fdruelle-mobile%2Fha-last-one-out%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Flast_one_out%2Flast_one_out_de.yaml)

2. Öffne **Einstellungen > Automationen & Szenen > Blueprints** und erstelle daraus eine Automation.
3. Wähle deine Alarmanlage und die Personen. Lass die Simulation eingeschaltet.

Um ihn von Hand zu installieren, kopiere [`last_one_out_de.yaml`](../blueprints/automation/last_one_out/last_one_out_de.yaml) nach `config/blueprints/automation/last_one_out/` und lade dann unter **Einstellungen > Werkzeuge > YAML** (in älteren Versionen **Entwicklerwerkzeuge > YAML**) die Automationen neu.

Lege für Gäste einen Schalter an (**Einstellungen > Geräte & Dienste > Helfer**), zum Beispiel „Jemand bleibt zu Hause“, und wähle ihn im Blueprint aus.

## Eine eigene Aktion zum Scharfschalten verwenden

Standardmäßig ruft der Blueprint `alarm_control_panel.alarm_arm_away` für die gewählte Alarmanlage auf. Wenn deine Anlage über ein Skript scharf geschaltet wird, ersetze die Aktion:

```yaml
arm_action:
  - action: script.mein_alarm_modus_setzen
    data:
      mode: abwesend
```

Wenn deine Anlage zum Scharfschalten einen Code braucht, ergänze ihn in der Standardaktion:

```yaml
arm_action:
  - action: alarm_control_panel.alarm_arm_away
    target:
      entity_id: "{{ alarm_panel }}"
    data:
      code: !secret alarm_code
```

`!secret` funktioniert nur, wenn du die Automation in einer YAML-Datei schreibst. Im visuellen Editor wird der Code im Klartext gespeichert.

Deine Aktion wird im Simulationsmodus nicht ausgeführt. **Führe sie deshalb einmal von Hand aus, bevor du die Simulation ausschaltest.** Wenn sie eine Aktion aufruft, die es nicht gibt, oder ein `stop` enthält, endet die Automation dort ohne Meldung. Home Assistant zeigt den Fehler in den Traces der Automation und in seinem Protokoll. Lege komplexe Abläufe in ein Skript und rufe das Skript auf.

## Eine Woche ausprobieren

1. Erstelle die Automation mit eingeschalteter Simulation. Nutze deine Alarmanlage weiter wie bisher.
2. Lebe eine Woche lang ganz normal. Baue eine kurze Besorgung ein, einen Tag, an dem eine Person zu Hause bleibt, einen Gast und möglichst einen Neustart von Home Assistant, während alle weg sind.
3. Öffne die Aktivität (Logbuch) der Automation. Home Assistant bewahrt den Verlauf standardmäßig 10 Tage auf, sieh also vorher nach.
4. Vergleiche jede Zeile mit dem, was wirklich passiert ist:

<img src="images/activity-de.png" width="640" alt="Die Aktivität der Automation: vom Schalter blockiert, danach simuliertes Scharfschalten">

| Was du siehst | Was zu tun ist |
| --- | --- |
| „Die Alarmanlage wäre jetzt scharf geschaltet worden“, während das Haus leer war | Richtig. |
| „Die Alarmanlage wäre jetzt scharf geschaltet worden“, während jemand da war | Schalte die Simulation nicht aus. Finde heraus, wer nicht erkannt wurde, und repariere den Tracker, füge einen Bewegungssensor im Haus hinzu oder nutze den Schalter. |
| Keine Zeile, obwohl das Haus länger als die Verzögerung leer war | Wahrscheinlich galt ein Telefon noch als zu Hause. Sieh dir den Verlauf jeder `person` an. |
| „Der Standort ist nicht bekannt von: …“ | Dieser Tracker fällt aus. Repariere ihn, sonst wird die Anlage an solchen Tagen nicht scharf geschaltet. |
| „Der Zustand der Alarmanlage ist armed_home: unverändert gelassen“ | Wenn deine Anlage normalerweise im Zuhause-Modus ist, füge unter **Scharfschalten** „Aktiviert (Zuhause)“ hinzu. |

Schalte die Simulation erst nach einer Woche ohne eine Zeile aus dem zweiten Fall aus. In der Simulation wird die Anlage nie scharf geschaltet. Ein Tracker, der während deiner Abwesenheit ausfällt, kann deshalb mehrere Zeilen für dieselbe Abwesenheit erzeugen.

Um auch eine Benachrichtigung zu bekommen, füge unter **Meldungen** eine Aktion hinzu:

```yaml
report_action:
  - action: notify.mobile_app_mein_telefon
    data:
      message: "{{ message }}"
```

Die Variable `outcome` ist `simulated` (simuliert), `armed` (scharf), `failed` (fehlgeschlagen), `uncertain` (Standort unbekannt) oder `skipped` (nichts getan oder blockiert). Bei `skipped` wird die Aktion standardmäßig nicht ausgeführt.

## Gut zu wissen

- **Leeres Telefon zu Hause.** Die Person bleibt normalerweise `home`, die Anlage wird also nicht scharf geschaltet.
- **Telefon, das unterwegs ausgeht.** Die Person bleibt `not_home`, auch wenn sie zurückgekommen ist. Gehen dann alle anderen, kann die Anlage scharf geschaltet werden, obwohl diese Person im Haus ist. Keine Einstellung, die sich nur auf Telefone stützt, kann das erkennen. Bewegungssensoren im Haus verringern das Risiko, bemerken aber niemanden, der schläft oder still sitzt.
- **Personen ohne verfolgtes Telefon** sind unsichtbar. Nutze den Schalter.
- **Zonen in der Nähe deines Zuhauses.** Eine Person, die in einer anderen Zone angezeigt wird, zum Beispiel „Garten“, ist nicht `home` und gilt als abwesend.
- **Die App deiner Alarmanlage.** Schalte Geofencing und Zeitpläne in der App des Herstellers aus, oder lass nur ein System entscheiden. Ändert das andere System den Modus nach dem Scharfschalten, macht der Blueprint das nicht rückgängig.
- **Aus der Ferne unscharf schalten, während alle weg sind.** Die Anlage bleibt bis zum nächsten Weggehen unscharf. Ein Neustart von Home Assistant, eine Änderung an dieser Automation oder ein Tracker, der ausfällt und zurückkommt, startet die Verzögerung neu. Wenn du jemanden hereinlässt, schalte auch den Schalter „Jemand bleibt zu Hause“ ein.
- **Aktionen ausführen** von Hand in der Automation tut absichtlich nichts.
- **Haustiere** können Bewegungssensoren auslösen und das Scharfschalten verhindern. Lass diese Sensoren weg.
- **Das ist eine Erleichterung, keine Garantie.** Prüfe, ob deine Anlage scharf ist, wenn es darauf ankommt.

## Aktualisieren

Home Assistant aktualisiert Blueprints nicht von selbst. Öffne unter **Einstellungen > Automationen & Szenen > Blueprints** das Menü des Blueprints und wähle **Blueprint erneut importieren**. Wenn du ihn von Hand installiert hast, ersetze die Datei durch die in derselben Sprache aus der [neuesten Version](https://github.com/druelle-mobile/ha-last-one-out/releases/latest) und lade die Automationen neu. Deine Einstellungen bleiben erhalten. Die installierte Version steht als `blueprint_version` in den Traces der Automation unter **Geänderte Variablen**.

## Entwicklung

Die Tests und die Versionierung sind [auf Englisch](../README.md#development) beschrieben.

## Lizenz

[MIT](../LICENSE)
