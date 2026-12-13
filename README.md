# TAU Remote Add-on repository

This branch contains the separately installable **TAU Remote** Home Assistant add-on.
It connects to an existing TRC-AI installation and does not run another AI engine.

## Add to Home Assistant

In **Settings → Apps → App Store → ⋮ → Repositories**, add:

`https://github.com/firebreakHD/TRC-AI#tau-remote`

Then reload the app store and search for **TAU Remote** (with a space). The internal add-on slug is `tau_remote`.

## Configure

Install the add-on, set the TRC-AI base URL and its administrative token in the add-on configuration, then start it. The ingress panel opens the mobile control interface. The backend token remains server-side and is not sent to the browser.

The repository is for amd64 Home Assistant installations. It requires the TRC-AI backend to be running and reachable from the add-on container.
