# TAU Remote

TAU Remote is a separate Home Assistant add-on repository: <https://github.com/firebreakHD/TAU-Remote>. Its source, add-on identity, release workflow, and container image are maintained independently from TRC-AI. It contains no second AI engine or knowledge database and connects to the existing TRC-AI administration API.

## Install in Home Assistant

1. Open **Settings → Add-ons → Add-on Store → ⋮ → Repositories**.
2. Add the complete URL `https://github.com/firebreakHD/TAU-Remote`.
3. Reload the store and install **TAU Remote** from its own repository.
4. Configure the reachable TRC-AI API URL and the TRC-AI administrator token in the Remote add-on, then restart it.

For TRC-AI DEV, the default backend URL is `http://addon_trc_ai_next:8099`. Use the configured internal address if the Supervisor network cannot resolve that hostname. Use the existing Stable API address when connecting to Stable. The token stays in Supervisor configuration and is forwarded from the Remote server to TRC-AI; it is not sent to the browser. Do not expose an unencrypted TRC-AI API to the public Internet.

## Functions and limits

TAU Remote is a single screen with two hold buttons: green **Belohnen** writes a persistent administrator reward event; red **Bestrafen** deletes one Reward-Wissen entry every three seconds until release. Confirmed knowledge changes animate the triangle and display a short text reaction in Remote and TRC-AI. Emotional reactions are simulated.

The default address `http://addon_trc_ai_next:8099` is an internal Home Assistant add-on-network address. `addon_trc_ai_next` identifies the TRC-AI DEV container; `8099` is its internal listener port, not a host port. It does not conflict with a host or another add-on using port 8099 in its own network namespace. The Stable alias is `http://addon_trc_ai:8099`.

The red action deletes only selected Reward-Wissen and records an audit reason. It does not modify protected memories or deduct invented points. Emotion and visual reactions are simulated and make no claim of actual subjective experience. Current TRC-AI DEV does not yet implement a knowledge-budget grant or a running Dream worker. Missing resource measurements remain unknown rather than being shown as healthy.

See the standalone repository README for setup details and the current release version. Install and update TAU Remote independently from the TRC-AI add-on.
