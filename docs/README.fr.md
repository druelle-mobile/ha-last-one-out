# Last One Out

[English](../README.md) · **Français** · [Deutsch](README.de.md) · [Español](README.es.md)

*Le dernier qui sort arme l'alarme.*

Un blueprint d'automatisation Home Assistant qui arme votre alarme en mode absent quelques minutes après le départ de la dernière personne. Il fonctionne avec toute entité `alarm_control_panel`, ou avec votre propre script.

**Il démarre en mode simulation.** Tant que vous ne la désactivez pas, il note seulement ce qu'il aurait fait et ne touche jamais à l'alarme.

> [!NOTE]
> Pas encore essayé avec une vraie alarme. Les tests automatiques le font tourner dans un vrai Home Assistant, avec une alarme simulée. Les retours sont bienvenus, que ça marche ou non.

<img src="images/editor-fr.png" width="560" alt="Le blueprint dans l'éditeur d'automatisation, avec le mode simulation activé">

## Ce qu'il fait

- Arme l'alarme quand tout le monde est parti depuis un certain temps, sans interruption (10 minutes par défaut, de 1 à 60).
- **Ne désarme jamais.** Si quelqu'un rentre après l'armement, c'est à lui de désarmer l'alarme.
- Une personne dont la position est `unknown` ou `unavailable` n'est jamais considérée comme partie.
- Un interrupteur « quelqu'un reste à la maison » bloque l'armement.
- Des capteurs de mouvement ou de présence à l'intérieur peuvent relancer le délai (facultatif).
- Si Home Assistant redémarre alors que tout le monde est parti, il recommence le délai, puis arme.
- Ne touche pas à une alarme en cours d'armement, en attente ou déclenchée.
- Après l'armement, vérifie que l'alarme a vraiment changé d'état et signale un échec sinon.

D'autres blueprints couvrent une partie de ces besoins, et l'un d'eux vous conviendra peut-être mieux. Si vous utilisez Alarmo avec un clavier Ring, voyez le [blueprint Advanced Ring Keypad V2](https://community.home-assistant.io/t/advanced-ring-keypad-v2-blueprint-for-home-assistant-alarmo/1010017). Si vous voulez contrôler les portes ouvertes, ou un bouton pour armer quand même ou désarmer depuis votre téléphone, voyez [ChuckBuilds/ha-blueprints](https://github.com/ChuckBuilds/ha-blueprints). Les deux sont en anglais.

## Prérequis

- Home Assistant 2024.10 ou plus récent.
- Une entité `person` par membre du foyer, chacune avec un traceur qui fonctionne.
- Le journal de bord (`logbook`), présent dans la configuration par défaut. Si vous avez retiré `default_config`, ajoutez `logbook:` à votre configuration, sinon les rapports échouent.

## Installation

1. Importez la version française du blueprint :

   [![Importer le blueprint en français](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fdruelle-mobile%2Fha-last-one-out%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Flast_one_out%2Flast_one_out_fr.yaml)

2. Allez dans **Paramètres > Automatisations et scènes > Blueprints** et créez une automatisation à partir de celui-ci.
3. Choisissez votre alarme et les personnes. Laissez la simulation activée.

Pour l'installer à la main, copiez [`last_one_out_fr.yaml`](../blueprints/automation/last_one_out/last_one_out_fr.yaml) dans `config/blueprints/automation/last_one_out/`, puis rechargez les automatisations dans **Paramètres > Outils > YAML** (**Outils de développement > YAML** sur les anciennes versions).

Pour les invités, créez un interrupteur (**Paramètres > Appareils et services > Entrées**), par exemple « Quelqu'un reste à la maison », et sélectionnez-le dans le blueprint.

## Utiliser votre propre action d'armement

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

## L'essayer pendant une semaine

1. Créez l'automatisation avec la simulation activée. Ne changez rien à votre façon d'utiliser l'alarme.
2. Vivez normalement pendant une semaine. Prévoyez une course rapide, un jour où une personne reste à la maison, un invité et, si possible, un redémarrage de Home Assistant pendant que tout le monde est sorti.
3. Ouvrez l'activité (journal de bord) de l'automatisation. Home Assistant garde 10 jours d'historique par défaut : regardez avant.
4. Comparez chaque ligne avec ce qui s'est vraiment passé :

<img src="images/activity-fr.png" width="640" alt="L'activité de l'automatisation : armement bloqué par l'interrupteur, puis armement simulé">

| Ce que vous voyez | À faire |
| --- | --- |
| « l'alarme aurait été armée maintenant » alors que la maison était vide | C'est correct. |
| « l'alarme aurait été armée maintenant » alors que quelqu'un était là | Ne désactivez pas la simulation. Cherchez qui n'a pas été détecté, puis corrigez son traceur, ajoutez un capteur de mouvement à l'intérieur ou utilisez l'interrupteur. |
| Aucune ligne alors que la maison est restée vide plus longtemps que le délai | Un téléphone était sans doute encore vu à la maison. Regardez l'historique de chaque `person`. |
| « la position de … est inconnue » | Ce traceur décroche. Corrigez-le, sinon l'alarme ne sera pas armée ces jours-là. |
| « l'état de l'alarme est armed_home : laissée telle quelle » | Si vous laissez d'habitude l'alarme en mode maison, ajoutez « Activée (présence) » dans **Armement**. |

Ne désactivez la simulation qu'après une semaine sans aucune ligne du deuxième cas. En simulation, l'alarme n'est jamais armée : un traceur qui décroche pendant votre absence peut donc produire plusieurs lignes pour un même départ.

Pour recevoir aussi une notification, ajoutez une action dans **Rapports** :

```yaml
report_action:
  - action: notify.mobile_app_mon_telephone
    data:
      message: "{{ message }}"
```

La variable `outcome` vaut `simulated` (simulé), `armed` (armé), `failed` (échec), `uncertain` (position inconnue) ou `skipped` (rien à faire ou bloqué). Par défaut, l'action n'est pas exécutée pour `skipped`.

## Bon à savoir

- **Téléphone déchargé à la maison.** Son propriétaire reste normalement `home`, donc l'alarme n'est pas armée.
- **Téléphone qui s'éteint alors que son propriétaire est dehors.** La personne reste `not_home`, même une fois rentrée. Si tous les autres partent ensuite, l'alarme peut être armée avec cette personne à l'intérieur. Aucun réglage fondé sur les seuls téléphones ne peut le détecter. Des capteurs de mouvement à l'intérieur réduisent le risque, mais ne voient pas quelqu'un qui dort ou reste immobile.
- **Les personnes sans téléphone suivi** sont invisibles. Utilisez l'interrupteur.
- **Zones proches de chez vous.** Une personne affichée dans une autre zone, par exemple « Jardin », n'est pas `home` et compte comme partie.
- **L'application de votre alarme.** Désactivez la géolocalisation et les programmes horaires dans l'application du fabricant, ou laissez un seul système décider. Si l'autre système change le mode après l'armement, le blueprint ne le corrige pas.
- **Désarmer à distance alors que tout le monde est sorti.** L'alarme reste désarmée jusqu'au prochain départ. Un redémarrage de Home Assistant, une modification de cette automatisation ou un traceur qui décroche puis revient relance un délai. Si vous faites entrer quelqu'un, activez aussi l'interrupteur « quelqu'un reste à la maison ».
- **Exécuter les actions** à la main depuis l'automatisation ne fait rien, c'est voulu.
- **Les animaux** peuvent déclencher les capteurs de mouvement et empêcher l'armement. Ne sélectionnez pas ces capteurs.
- **C'est un confort, pas une garantie.** Vérifiez que l'alarme est armée quand c'est important.

## Mise à jour

Home Assistant ne met pas à jour les blueprints tout seul. Dans **Paramètres > Automatisations et scènes > Blueprints**, ouvrez le menu du blueprint et choisissez **Réimporter le Blueprint**. Si vous l'avez installé à la main, remplacez le fichier par celui de la même langue dans la [dernière version](https://github.com/druelle-mobile/ha-last-one-out/releases/latest), puis rechargez les automatisations. Vos réglages sont conservés. La version installée est `blueprint_version`, dans l'historique des exécutions de l'automatisation, onglet **Variables modifiées**.

## Développement

Les tests et le fonctionnement des versions sont décrits [en anglais](../README.md#development).

## Licence

[MIT](../LICENSE)
