import { readFileSync } from "node:fs";
import { decodeSettingsFromSetupURI } from "@vrtmrz/livesync-commonlib/compat/API/processSetting";

(async () => {
  const { uri, passphrase } = JSON.parse(readFileSync(0,"utf8"));
  const decoded = await decodeSettingsFromSetupURI(uri,passphrase);
  if (!decoded || typeof decoded !== "object") process.exit(1);
  process.stdout.write(JSON.stringify(decoded));
})().catch(() => { process.exitCode = 1; });
