import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { RecentProjectPayload } from "../backend/models/recent-project-payload";

/** Shown when no project is open: open a folder, or one of the recent projects. */
@Component({
  selector: "app-welcome-screen",
  templateUrl: "./welcome-screen.html",
  styleUrl: "./welcome-screen.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class WelcomeScreen {
  readonly recentProjects = input<RecentProjectPayload[]>([]);
  readonly openProject = output();
  readonly openRecentProject = output<string>(); // the project folder
  readonly removeRecentProject = output<string>(); // the project folder

  protected readonly hasRecentProjects = computed(() => this.recentProjects().length > 0);
}
