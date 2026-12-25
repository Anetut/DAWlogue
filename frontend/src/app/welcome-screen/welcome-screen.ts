import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { RecentProjectPayload } from "../backend/project/models/recent-project-payload";
import { Icon } from "../shared/icon/icon";
import { KeyboardUtils } from "../shared/utils/keyboard.utils";

/** Shown when no project is open: open a folder, or one of the recent projects. */
@Component({
  selector: "app-welcome-screen",
  imports: [Icon],
  templateUrl: "./welcome-screen.html",
  styleUrl: "./welcome-screen.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class WelcomeScreen {
  protected readonly saveShortcut = KeyboardUtils.saveShortcut();
  readonly recentProjects = input<RecentProjectPayload[]>([]);
  readonly openProject = output();
  readonly openRecentProject = output<string>(); // the project folder
  readonly removeRecentProject = output<string>(); // the project folder

  protected readonly hasRecentProjects = computed(() => this.recentProjects().length > 0);
}
