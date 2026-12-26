import { Config } from "@remotion/cli/config";
import { existsSync } from "node:fs";
Config.setChromiumOpenGlRenderer("angle");
// Bulut ortamında hazır tarayıcı; başka makinede Remotion kendi tarayıcısını indirir
const hazir = "/opt/pw-browsers/chromium_headless_shell";
if (existsSync(hazir)) Config.setBrowserExecutable(process.env.TARAYICI ?? hazir);
