# TAU Remote

TAU Remote is a separate, lightweight Home Assistant add-on in the existing TRC-AI repository. It provides a responsive administrative PWA for the existing TRC-AI DEV instance. It does not run an AI model and has no separate memory store.

## Install in Home Assistant

Add the DEV catalog URL `https://github.com/firebreakHD/TRC-AI#dev` in Home Assistant under **Settings → Add-ons → Add-on Store → ⋮ → Repositories**. It appears as **TRC-AI DEV**, separately from the Stable **TRC-AI** catalog. If it is already listed, reload the **TRC-AI DEV** repository. Search there for the display name **TAU Remote**. It is a sibling add-on entry beside **TRC-AI DEV**, not a page or option inside that add-on. The DEV catalog publishes TAU Remote from its own image (`ghcr.io/firebreakhd/tau-remote-amd64`) and publishes the assistant backend from a separate image. The add-on opens through Home Assistant Ingress. It does not expose a host port, mount HAOS paths, use the Supervisor API, or receive a Docker socket.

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

Update TRC-AI DEV and TAU Remote from the same DEV catalog when each has a new version. Remote has its own add-on version (`0.1.1`) and its own image package, separate from the TRC-AI DEV image. If a Remote update fails, reinstall the previous Remote image release while keeping the existing TRC-AI DEV configuration and database. Remote stores no independent user memory.

Automated proxy tests cover Ingress base paths, server-side token use, route allowlisting, same-origin write markers, and grant forwarding. A real HAOS installation and iPhone Add to Home Screen flow still require operator verification.
