# TAU Remote

TAU Remote is a separate, lightweight Home Assistant add-on in the existing TRC-AI repository. It provides a responsive administrative PWA for the existing TRC-AI DEV instance. It does not run an AI model and has no separate memory store.

## Install in Home Assistant

After the repository catalog includes this DEV commit and the `ghcr.io/firebreakhd/tau-remote-amd64` image is published, refresh the TRC-AI add-on store and install **TAU Remote**. The add-on is visible to Home Assistant administrators and opens through Home Assistant Ingress. It does not expose a host port, mount HAOS paths, use the Supervisor API, or receive a Docker socket.

On the Remote add-on Configuration page, set:

- `trc_ai_url`: the reachable base URL of the TRC-AI DEV API. The default is `http://addon_trc_ai_next:8099`; if that hostname is not resolvable in the local Supervisor network, use the configured TRC-AI internal URL or a trusted HTTPS reverse-proxy URL.
- `trc_ai_admin_token`: the admin token configured on the TRC-AI DEV add-on. It is stored by Supervisor in the Remote add-on's options and sent only from the Remote server to TRC-AI. It is never included in the web page, JavaScript, or browser storage. Apply the configuration and restart TAU Remote after changing either value.

The upstream needs to be reachable from the Remote add-on. For remote access, publish Home Assistant over HTTPS with its normal authentication; do not expose the unencrypted TRC-AI API to the public Internet.

## Use on phone or tablet

Open **TAU Remote** from the Home Assistant sidebar. On iPhone, open the Remote page in Safari and use **Share → Add to Home Screen**. The responsive page reports current backend state and values; it does not invent fallback measurements. The app shell may be cached, while API responses are always fetched live.

The Remote page currently supports:

- simulated emotion and motivation values returned by TRC-AI;
- granting, searching and confirmed deletion of Reward-Wissen entries;
- pausing/resuming the stored autonomy flag and changing the stored Dream Mode flag;
- listing current TRC-AI jobs and requesting cancellation;
- showing the available system-resource values and TAU event history.

Deletion requests require a browser confirmation and audit reason. TRC-AI verifies the deletion and retains its content-free restore tombstone. The regular protected memory areas are not listed or modified by this interface.

## Implemented limits

The current DEV backend does not implement a knowledge-budget grant, a punishment/point-deduction API, or a running Dream worker. TAU Remote therefore exposes no fake budget or punishment controls. Deleting reward knowledge is a real destructive operation; it produces the backend's simulated loss signal, without claiming subjective experience. The Dream Mode switch saves the backend flag, but it does not itself start an unfinished worker. The API currently exposes only the resource measurements described by TRC-AI; Minecraft TPS/MSPT, Ollama activity and Home Assistant latency remain unavailable unless a future backend adapter provides them.

## Updating and rollback

Update TRC-AI DEV and TAU Remote from the same repository catalog when each has a new version. Remote has its own add-on version and an isolated image tag (`0.1.0-tau.0.1.0` initially) in the already authorized TRC-AI DEV registry package. If a Remote update fails, use Home Assistant's add-on backup/restore or reinstall the previous Remote image release while keeping the existing TRC-AI DEV configuration and database. Remote stores no independent user memory.

Automated proxy tests cover Ingress base paths, server-side token use, route allowlisting, same-origin write markers, and grant forwarding. A real HAOS installation and iPhone Add to Home Screen flow still require operator verification.
