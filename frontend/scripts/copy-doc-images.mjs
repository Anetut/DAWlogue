// Copies the user guide's pictures (docs/images/) into public/docs/images/ before each build, so
// the guide shown in the app finds them where GitHub does: written once, in docs/ only.
import { cpSync, rmSync } from "node:fs";

const from = new URL("../../docs/images/", import.meta.url);
const to = new URL("../public/docs/images/", import.meta.url);
rmSync(to, { recursive: true, force: true }); // a picture removed from docs/ goes here too
cpSync(from, to, { recursive: true });
