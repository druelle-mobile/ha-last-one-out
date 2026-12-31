# Last One Out

[![CI](https://github.com/druelle-mobile/ha-last-one-out/actions/workflows/ci.yml/badge.svg)](https://github.com/druelle-mobile/ha-last-one-out/actions/workflows/ci.yml)

**English** · [Français](#français)

*Last one out arms the alarm.*

A Home Assistant automation blueprint that arms your alarm in away mode a few minutes after the last person has gone. It works with any `alarm_control_panel` entity, or with your own script.

**It starts in simulation mode.** Until you turn that off, it only writes what it would have done and never touches the alarm.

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

1. Copy [`last_one_out.yaml`](blueprints/automation/last_one_out/last_one_out.yaml) to `config/blueprints/automation/last_one_out/`.
2. In **Developer tools > YAML**, reload the automations.
3. Go to **Settings > Automations & scenes > Blueprints** and create an automation from it.
4. Choose your panel and the people. Leave simulation on.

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

Home Assistant does not update blueprints on its own. Replace the file with the one attached to the [latest release](https://github.com/druelle-mobile/ha-last-one-out/releases/latest), then reload the automations. Your settings are kept. The installed version is `blueprint_version` in the automation's traces, under **Changed variables**.

## Development

The scenarios in [`tests/scenarios.py`](tests/scenarios.py) run the blueprint in a real, throwaway Home Assistant core with shortened delays. They cover departures, returns, lost trackers, restarts, guests and panel problems. They do not connect to your Home Assistant and need no hardware.

You need the Python version written in [`tests/.python-version`](tests/.python-version), preferably in a virtual environment:

```
pip install -r tests/requirements.txt
python tests/run.py
```

This takes a little over a minute. Add a word to run only some scenarios, for example `python tests/run.py restart`. If scenarios fail on a slow computer, try `--jobs 2`.

The logbook is replaced by a stand-in, and the visual editor is not tested.

The CI runs the scenarios with the oldest version of Home Assistant that the blueprint accepts and with the current one. Every Monday, a workflow opens a pull request if a new version of Home Assistant is out, and tries the beta if there is one. Dependabot looks after the rest. Nothing is merged without a review.

Versions follow [semantic versioning](https://semver.org) and are computed from the titles of merged pull requests: `fix:` leads to 1.2.**4**, `feat:` to 1.**3**.0 and `feat!:` to **2**.0.0. `docs:`, `ci:`, `test:`, `refactor:` and `chore:` do not lead to a new version. A release pull request gathers the changes; merging it publishes the version. GitHub holds the checks of pull requests opened by a workflow: start them with **Approve workflows to run**.

## License

[MIT](LICENSE)

## Français

[English](#last-one-out) · **Français**

*Le dernier qui sort arme l'alarme.*

Un blueprint d'automatisation Home Assistant qui arme votre alarme en mode absent quelques minutes après le départ de la dernière personne. Il fonctionne avec toute entité `alarm_control_panel`, ou avec votre propre script.

**Il démarre en mode simulation.** Tant que vous ne la désactivez pas, il note seulement ce qu'il aurait fait et ne touche jamais à l'alarme.

Les réglages du blueprint et ses messages sont en anglais.

### Ce qu'il fait

- Arme l'alarme quand tout le monde est parti depuis un certain temps, sans interruption (10 minutes par défaut, de 1 à 60).
- **Ne désarme jamais.** Si quelqu'un rentre après l'armement, c'est à lui de désarmer l'alarme.
- Une personne dont la position est `unknown` ou `unavailable` n'est jamais considérée comme partie.
- Un interrupteur « quelqu'un reste à la maison » bloque l'armement.
- Des capteurs de mouvement ou de présence à l'intérieur peuvent relancer le délai (facultatif).
- Si Home Assistant redémarre alors que tout le monde est parti, il recommence le délai, puis arme.
- Ne touche pas à une alarme en cours d'armement, en attente ou déclenchée.
- Après l'armement, vérifie que l'alarme a vraiment changé d'état et signale un échec sinon.

D'autres blueprints couvrent une partie de ces besoins, et l'un d'eux vous conviendra peut-être mieux. Si vous utilisez Alarmo avec un clavier Ring, voyez le [blueprint Advanced Ring Keypad V2](https://community.home-assistant.io/t/advanced-ring-keypad-v2-blueprint-for-home-assistant-alarmo/1010017). Si vous voulez contrôler les portes ouvertes, ou un bouton pour armer quand même ou désarmer depuis votre téléphone, voyez [ChuckBuilds/ha-blueprints](https://github.com/ChuckBuilds/ha-blueprints). Les deux sont en anglais.

### Prérequis

- Home Assistant 2024.10 ou plus récent.
- Une entité `person` par membre du foyer, chacune avec un traceur qui fonctionne.
- Le journal de bord (`logbook`), présent dans la configuration par défaut. Si vous avez retiré `default_config`, ajoutez `logbook:` à votre configuration, sinon les rapports échouent.

### Installation

1. Copiez [`last_one_out.yaml`](blueprints/automation/last_one_out/last_one_out.yaml) dans `config/blueprints/automation/last_one_out/`.
2. Dans **Outils de développement > YAML**, rechargez les automatisations.
3. Allez dans **Paramètres > Automatisations et scènes > Blueprints** et créez une automatisation à partir de celui-ci.
4. Choisissez votre alarme et les personnes. Laissez la simulation activée.

Pour les invités, créez un interrupteur (**Paramètres > Appareils et services > Entrées**), par exemple « Quelqu'un reste à la maison », et sélectionnez-le dans le blueprint.

### Utiliser votre propre action d'armement

Par défaut, le blueprint appelle `alarm_control_panel.alarm_arm_away` sur l'alarme choisie. Si la vôtre s'arme par un script, remplacez l'action :

```yaml
arm_action:
  - action: script.mon_alarme_changer_mode
    data:
      mode: absent
```

Si votre alarme demande un code pour s'armer, ajoutez-le à l'action par défaut :

```yaml
arm_action:
  - action: alarm_control_panel.alarm_arm_away
    target:
      entity_id: "{{ alarm_panel }}"
    data:
      code: !secret code_alarme
```

`!secret` ne fonctionne que si vous écrivez l'automatisation dans un fichier YAML. Dans l'éditeur visuel, le code est enregistré en clair.

Votre action n'est pas exécutée en simulation : **lancez-la une fois à la main avant de désactiver la simulation**. Si elle appelle une action qui n'existe pas, ou contient un `stop`, l'automatisation s'arrête là, sans rapport. Home Assistant montre l'erreur dans l'historique des exécutions de l'automatisation et dans son journal. Mettez toute logique complexe dans un script, et appelez ce script.

### L'essayer pendant une semaine

1. Créez l'automatisation avec la simulation activée. Ne changez rien à votre façon d'utiliser l'alarme.
2. Vivez normalement pendant une semaine. Prévoyez une course rapide, un jour où une personne reste à la maison, un invité et, si possible, un redémarrage de Home Assistant pendant que tout le monde est sorti.
3. Ouvrez l'activité (journal de bord) de l'automatisation. Home Assistant garde 10 jours d'historique par défaut : regardez avant.
4. Comparez chaque ligne avec ce qui s'est vraiment passé :

| Ce que vous voyez | À faire |
| --- | --- |
| `would have been armed now` (aurait été armée) alors que la maison était vide | C'est correct. |
| `would have been armed now` alors que quelqu'un était là | Ne désactivez pas la simulation. Cherchez qui n'a pas été détecté, puis corrigez son traceur, ajoutez un capteur de mouvement à l'intérieur ou utilisez l'interrupteur. |
| Aucune ligne alors que la maison est restée vide plus longtemps que le délai | Un téléphone était sans doute encore vu à la maison. Regardez l'historique de chaque `person`. |
| `the location of ... is not known` (position inconnue) | Ce traceur décroche. Corrigez-le, sinon l'alarme ne sera pas armée ces jours-là. |
| `the alarm is armed_home: left alone` (laissée telle quelle) | Si vous laissez d'habitude l'alarme en mode maison, ajoutez « Armed home » dans **Arming**. |

Ne désactivez la simulation qu'après une semaine sans aucune ligne du deuxième cas. En simulation, l'alarme n'est jamais armée : un traceur qui décroche pendant votre absence peut donc produire plusieurs lignes pour un même départ.

Pour recevoir aussi une notification, ajoutez une action dans **Reports** :

```yaml
report_action:
  - action: notify.mobile_app_mon_telephone
    data:
      message: "{{ message }}"
```

La variable `outcome` vaut `simulated` (simulé), `armed` (armé), `failed` (échec), `uncertain` (position inconnue) ou `skipped` (rien à faire ou bloqué). Par défaut, l'action n'est pas exécutée pour `skipped`.

### Bon à savoir

- **Téléphone déchargé à la maison.** Son propriétaire reste normalement `home`, donc l'alarme n'est pas armée.
- **Téléphone qui s'éteint alors que son propriétaire est dehors.** La personne reste `not_home`, même une fois rentrée. Si tous les autres partent ensuite, l'alarme peut être armée avec cette personne à l'intérieur. Aucun réglage fondé sur les seuls téléphones ne peut le détecter. Des capteurs de mouvement à l'intérieur réduisent le risque, mais ne voient pas quelqu'un qui dort ou reste immobile.
- **Les personnes sans téléphone suivi** sont invisibles. Utilisez l'interrupteur.
- **Zones proches de chez vous.** Une personne affichée dans une autre zone, par exemple « Jardin », n'est pas `home` et compte comme partie.
- **L'application de votre alarme.** Désactivez la géolocalisation et les programmes horaires dans l'application du fabricant, ou laissez un seul système décider. Si l'autre système change le mode après l'armement, le blueprint ne le corrige pas.
- **Désarmer à distance alors que tout le monde est sorti.** L'alarme reste désarmée jusqu'au prochain départ. Un redémarrage de Home Assistant, une modification de cette automatisation ou un traceur qui décroche puis revient relance un délai. Si vous faites entrer quelqu'un, activez aussi l'interrupteur « quelqu'un reste à la maison ».
- **Exécuter les actions** à la main depuis l'automatisation ne fait rien, c'est voulu.
- **Les animaux** peuvent déclencher les capteurs de mouvement et empêcher l'armement. Ne sélectionnez pas ces capteurs.
- **C'est un confort, pas une garantie.** Vérifiez que l'alarme est armée quand c'est important.

### Mise à jour

Home Assistant ne met pas à jour les blueprints tout seul. Remplacez le fichier par celui de la [dernière version](https://github.com/druelle-mobile/ha-last-one-out/releases/latest), puis rechargez les automatisations. Vos réglages sont conservés. La version installée est `blueprint_version`, dans l'historique des exécutions de l'automatisation, onglet **Variables modifiées**.

### Développement

Les tests et le fonctionnement des versions sont décrits [en anglais](#development).

### Licence

[MIT](LICENSE)
