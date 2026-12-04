import { ChangeDetectionStrategy, Component, output } from "@angular/core";

/** Shown when no project is open. */
@Component({
  selector: "app-welcome-screen",
  templateUrl: "./welcome-screen.html",
  styleUrl: "./welcome-screen.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class WelcomeScreen {
  readonly openProject = output();
}
