# Last One Out

[English](../README.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Español**

*El último que sale arma la alarma.*

Un blueprint de automatización para Home Assistant que arma tu alarma en modo ausente unos minutos después de que se vaya la última persona. Funciona con cualquier entidad `alarm_control_panel` o con tu propio script.

**Empieza en modo simulación.** Mientras no la desactives, solo anota lo que habría hecho y nunca toca la alarma.

> [!NOTE]
> Todavía no se ha probado con una alarma real. Las pruebas automáticas lo ejecutan en un Home Assistant real con una alarma simulada. Los comentarios son bienvenidos, funcione o no.

<img src="images/editor-es.png" width="560" alt="El blueprint en el editor de automatizaciones, con el modo simulación activado">

## Qué hace

- Arma la alarma cuando todos llevan fuera cierto tiempo sin interrupción (10 minutos por defecto, de 1 a 60).
- **Nunca desarma.** Si alguien vuelve después del armado, debe desarmar la alarma por su cuenta.
- Una persona cuya ubicación es `unknown` o `unavailable` nunca se considera ausente.
- Un interruptor «alguien se queda en casa» bloquea el armado.
- Los sensores de movimiento o presencia del interior pueden reiniciar la cuenta (opcional).
- Si Home Assistant se reinicia mientras todos están fuera, empieza la cuenta de nuevo y después arma.
- No toca una alarma que se está armando, está pendiente o se ha disparado.
- Después de armar, comprueba que la alarma ha cambiado realmente de estado y, si no, avisa del fallo.

Otros blueprints cubren una parte de esto, y quizá alguno te convenga más. Si usas Alarmo con un teclado Ring, mira el [blueprint Advanced Ring Keypad V2](https://community.home-assistant.io/t/advanced-ring-keypad-v2-blueprint-for-home-assistant-alarmo/1010017). Si quieres comprobar las puertas abiertas, o un botón en el teléfono para armar de todos modos o desarmar, mira [ChuckBuilds/ha-blueprints](https://github.com/ChuckBuilds/ha-blueprints). Los dos están en inglés.

## Requisitos

- Home Assistant 2024.10 o posterior.
- Una entidad `person` por cada miembro del hogar, cada una con un rastreador que funcione.
- El registro (`logbook`), que forma parte de la configuración por defecto. Si has quitado `default_config`, añade `logbook:` a tu configuración; si no, los avisos fallan.

## Instalación

1. Importa la versión en español del blueprint:

   [![Importar el blueprint en español](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fdruelle-mobile%2Fha-last-one-out%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Flast_one_out%2Flast_one_out_es.yaml)

2. Ve a **Configuración > Automatizaciones y escenas > Planos** y crea una automatización a partir de él.
3. Elige tu alarma y las personas. Deja la simulación activada.

Para instalarlo a mano, copia [`last_one_out_es.yaml`](../blueprints/automation/last_one_out/last_one_out_es.yaml) en `config/blueprints/automation/last_one_out/` y después recarga las automatizaciones en **Configuración > Herramientas > YAML** (**Herramientas para desarrolladores > YAML** en versiones anteriores).

Para los invitados, crea un interruptor (**Configuración > Dispositivos y servicios > Ayudantes**), por ejemplo «Alguien se queda en casa», y selecciónalo en el blueprint.

## Usar tu propia acción de armado

Por defecto, el blueprint llama a `alarm_control_panel.alarm_arm_away` sobre la alarma elegida. Si la tuya se arma con un script, sustituye la acción:

```yaml
arm_action:
  - action: script.mi_alarma_cambiar_modo
    data:
      mode: ausente
```

Si tu alarma necesita un código para armarse, añádelo a la acción por defecto:

```yaml
arm_action:
  - action: alarm_control_panel.alarm_arm_away
    target:
      entity_id: "{{ alarm_panel }}"
    data:
      code: !secret codigo_alarma
```

`!secret` solo funciona si escribes la automatización en un archivo YAML. En el editor visual, el código se guarda en texto plano.

Tu acción no se ejecuta en modo simulación, así que **ejecútala una vez a mano antes de desactivar la simulación**. Si llama a una acción que no existe, o contiene un `stop`, la automatización termina ahí sin avisar. Home Assistant muestra el error en las trazas de la automatización y en su registro del sistema. Pon la lógica compleja en un script y llama a ese script.

## Pruébalo durante una semana

1. Crea la automatización con la simulación activada. Sigue usando la alarma como siempre.
2. Haz vida normal durante una semana. Incluye un recado corto, un día en que una persona se quede en casa, un invitado y, si puedes, un reinicio de Home Assistant mientras todos están fuera.
3. Abre la actividad (registro) de la automatización. Home Assistant guarda 10 días de historial por defecto, así que mírala antes.
4. Compara cada línea con lo que pasó de verdad:

<img src="images/activity-es.png" width="640" alt="La actividad de la automatización: armado bloqueado por el interruptor y después un armado simulado">

| Lo que ves | Qué hacer |
| --- | --- |
| «la alarma se habría armado ahora» con la casa vacía | Correcto. |
| «la alarma se habría armado ahora» con alguien dentro | No desactives la simulación. Averigua a quién no se detectó y arregla su rastreador, añade un sensor de movimiento en el interior o usa el interruptor. |
| Ninguna línea aunque la casa estuvo vacía más tiempo que la espera | Probablemente un teléfono seguía figurando en casa. Mira el historial de cada `person`. |
| «se desconoce la ubicación de …» | Ese rastreador se desconecta. Arréglalo; si no, la alarma no se armará esos días. |
| «el estado de la alarma es armed_home: se deja como está» | Si normalmente dejas la alarma en modo en casa, añade «Armada en casa» en **Armado**. |

Desactiva la simulación solo después de una semana sin ninguna línea del segundo caso. En simulación la alarma nunca se arma, así que un rastreador que se desconecta durante tu ausencia puede producir varias líneas para la misma salida.

Para recibir también una notificación, añade una acción en **Avisos**:

```yaml
report_action:
  - action: notify.mobile_app_mi_telefono
    data:
      message: "{{ message }}"
```

La variable `outcome` vale `simulated` (simulado), `armed` (armada), `failed` (fallo), `uncertain` (ubicación desconocida) o `skipped` (nada hecho o bloqueado). Por defecto, la acción no se ejecuta para `skipped`.

## Conviene saber

- **Teléfono sin batería en casa.** Normalmente la persona sigue en `home`, así que la alarma no se arma.
- **Teléfono que se apaga mientras su dueño está fuera.** La persona sigue en `not_home`, incluso después de volver. Si luego se van todos los demás, la alarma puede armarse con esa persona dentro. Ningún ajuste basado solo en teléfonos puede detectarlo. Los sensores de movimiento del interior reducen el riesgo, pero no detectan a quien duerme o está quieto.
- **Las personas sin teléfono rastreado** son invisibles. Usa el interruptor.
- **Zonas cerca de tu casa.** Una persona que aparece en otra zona, por ejemplo «Jardín», no está en `home` y cuenta como ausente.
- **La aplicación de tu alarma.** Desactiva la geolocalización y los horarios en la aplicación del fabricante, o deja que decida un solo sistema. Si el otro sistema cambia el modo después del armado, el blueprint no lo corrige.
- **Desarmar a distancia mientras todos están fuera.** La alarma sigue desarmada hasta la próxima salida. Un reinicio de Home Assistant, un cambio en esta automatización o un rastreador que se desconecta y vuelve inicia una nueva cuenta. Si vas a dejar entrar a alguien, activa también el interruptor «alguien se queda en casa».
- **Ejecutar acciones** a mano desde la automatización no hace nada, a propósito.
- **Las mascotas** pueden activar los sensores de movimiento e impedir el armado. No incluyas esos sensores.
- **Es una comodidad, no una garantía.** Comprueba que la alarma está armada cuando sea importante.

## Actualización

Home Assistant no actualiza los blueprints por sí solo. En **Configuración > Automatizaciones y escenas > Planos**, abre el menú del plano y elige **Volver a importar el plano**. Si lo instalaste a mano, sustituye el archivo por el del mismo idioma de la [última versión](https://github.com/druelle-mobile/ha-last-one-out/releases/latest) y recarga las automatizaciones. Tus ajustes se conservan. La versión instalada es `blueprint_version`, en las trazas de la automatización, dentro de **Variables modificadas**.

## Desarrollo

Las pruebas y el sistema de versiones se describen [en inglés](../README.md#development).

## Licencia

[MIT](../LICENSE)
