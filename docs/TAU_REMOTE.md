# TAU Remote

TAU Remote is a separate Home Assistant add-on repository: <https://github.com/firebreakHD/TAU-Remote>. Its source, add-on identity, release workflow, and container image are maintained independently from TRC-AI. It contains no second AI engine or knowledge database and connects to the existing TRC-AI administration API.

## Install in Home Assistant

1. Open **Settings → Add-ons → Add-on Store → ⋮ → Repositories**.
2. Add the complete URL `https://github.com/firebreakHD/TAU-Remote`.
3. Reload the store and install **TAU Remote** from its own repository.
4. Configure the reachable TRC-AI API URL and the TRC-AI administrator token in the Remote add-on, then restart it.

For TRC-AI DEV, use the Supervisor app DNS URL `http://trc-ai-next.local.hass.io:8099`. For Stable, use `http://trc-ai.local.hass.io:8099`. The token stays in Supervisor configuration and is forwarded from the Remote server to TRC-AI; it is not sent to the browser. Do not expose an unencrypted TRC-AI API to the public Internet.

## Functions and limits

TAU Remote is a single screen with two buttons: green **Belohnen** writes one persistent administrator reward event per press; red **Bestrafen** immediately requests one Reward-Wissen deletion and requests another confirmed deletion every three seconds while held. Release stops repeats. Confirmed knowledge changes animate the triangle and display a short text reaction in Remote and TRC-AI. Emotional reactions are simulated. The corrected shared stream and deletion path require TRC-AI DEV 0.5.20 and TAU Remote 0.1.14 or newer.

Home Assistant Supervisor derives app DNS names from the add-on slug, replacing underscores with hyphens, and uses the `local.hass.io` DNS suffix. Port `8099` is the internal TRC-AI listener port, not a HAOS host-port mapping. See the [Supervisor app DNS implementation](https://github.com/home-assistant/supervisor/blob/main/supervisor/apps/app.py) and [DNS suffix](https://github.com/home-assistant/supervisor/blob/main/supervisor/const.py).

The red action deletes only selected Reward-Wissen and records an audit reason. It does not modify protected memories or deduct invented points. Emotion and visual reactions are simulated and make no claim of actual subjective experience. Current TRC-AI DEV does not yet implement a knowledge-budget grant or a running Dream worker. Missing resource measurements remain unknown rather than being shown as healthy.

## Live display and speech

TAU Remote and the separate TRC-AI `#tau-view` subscribe to the same authenticated server-sent event stream. A button press on the phone therefore updates the TAU view open on a PC without opening a second AI session. A loss session ID binds release to the matching press; stale release events cannot end another session. The event payload contains only the simulated visual state, a short reaction line, intensity, and session ID—no chat or memory contents.

For spoken reactions, enable the existing Home Assistant integration in TRC-AI's network settings, then open **Settings → Apps → TRC-AI DEV → Configuration** and set **TAU Voice Script** to an existing HA script entity, for example `script.tau_spricht`. Configure the script to accept a `message` field and send it to the TTS service and one chosen `media_player`. For example:

```yaml
alias: TAU spricht
mode: queued
fields:
  message:
    name: Nachricht
    required: true
sequence:
  - action: tts.speak
    target:
      entity_id: tts.piper
    data:
      media_player_entity_id: media_player.wohnzimmer
      message: "{{ message }}"
```

Replace the example TTS and media-player entity IDs with entities that actually exist in your Home Assistant. If you use Voice Incubator, select its configured TTS entity in that script. The Remote does not choose a speaker and does not use browser speech, preventing PC and phone audio from speaking the same reaction twice. Without a script, live visual and text reactions remain active.

This browser/server integration has not been exercised on the user's actual HAOS installation. After installing both updates, open the Remote on the phone and `TRC-AI DEV → TAU` on the PC, press and release the red button, and verify immediate synchronized loss, text reaction, one Reward-Wissen deletion, then recovery. Hold across three seconds to verify another confirmed deletion and intensified animation. Verify audio only after setting the optional script.

See the standalone repository README for setup details and the current release version. Install and update TAU Remote independently from the TRC-AI add-on.
