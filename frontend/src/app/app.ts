import { ChangeDetectionStrategy, Component } from "@angular/core";

/** The root component. A placeholder until the app shell is built. */
@Component({
  selector: "app-root",
  template: `<h1>Ableton VCS</h1>`,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class App {}
