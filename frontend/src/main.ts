import { bootstrapApplication } from "@angular/platform-browser";

import { App } from "./app/app";
import { appConfig } from "./app/app.config";

bootstrapApplication(App, appConfig).catch((error: unknown) => {
  // Nothing on screen can report this: the app itself failed to start.
  console.error(error);
});
