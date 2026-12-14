# TAU Remote

TAU Remote is a separate Home Assistant add-on repository: <https://github.com/firebreakHD/TAU-Remote>. Its source, add-on identity, release workflow, and container image are maintained independently from TRC-AI. It contains no second AI engine or knowledge database and connects to the existing TRC-AI administration API.

## Install in Home Assistant

1. Open **Settings → Add-ons → Add-on Store → ⋮ → Repositories**.
2. Add the complete URL `https://github.com/firebreakHD/TAU-Remote`.
3. Reload the store and install **TAU Remote** from its own repository.
4. Configure the reachable TRC-AI API URL and the TRC-AI administrator token in the Remote add-on, then restart it.

For TRC-AI DEV, the default backend URL is `http://addon_trc_ai_next:8099`. Use the configured internal address if the Supervisor network cannot resolve that hostname. Use the existing Stable API address when connecting to Stable. The token stays in Supervisor configuration and is forwarded from the Remote server to TRC-AI; it is not sent to the browser. Do not expose an unencrypted TRC-AI API to the public Internet.

## Functions and limits

TAU Remote shows backend state, motivation, tasks, events, and available system measurements. It can grant, search, and delete Reward-Wissen entries; deletion requires holding the control for 3 seconds per entry and stops when released. Confirmed grant and deletion events animate the triangle with green and red simulated feedback. The TRC-AI chat and TAU visual also show a short text reaction when the event feed observes those changes.

The red action deletes only selected Reward-Wissen and records an audit reason. It does not modify protected memories or deduct invented points. Emotion and visual reactions are simulated and make no claim of actual subjective experience. Current TRC-AI DEV does not yet implement a knowledge-budget grant or a running Dream worker. Missing resource measurements remain unknown rather than being shown as healthy.

See the standalone repository README for setup details and the current release version. Install and update TAU Remote independently from the TRC-AI add-on.
