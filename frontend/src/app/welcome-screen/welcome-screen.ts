import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { RecentProjectPayload } from "../backend/project/models/recent-project-payload";
import { Icon } from "../shared/icon/icon";
import type { IconName } from "../shared/icon/models/icon-name";
import { Texts } from "../shared/texts/texts";
import { KeyboardUtils } from "../shared/utils/keyboard.utils";
import type { WelcomeStep } from "./models/welcome-step";

/**
 * Shown when no project is open: what ReDAWnance is for, in three steps under a picture of a song's
 * history, and how to open a project. With recent projects, they sit beside it, to get back in.
 */
@Component({
  selector: "app-welcome-screen",
  imports: [Icon],
  templateUrl: "./welcome-screen.html",
  styleUrl: "./welcome-screen.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class WelcomeScreen {
  readonly recentProjects = input<RecentProjectPayload[]>([]);
  readonly openProject = output();
  readonly openRecentProject = output<string>(); // the project folder
  readonly removeRecentProject = output<string>(); // the project folder
  readonly findProjects = output();
  readonly isTourOffered = input(false);
  readonly startTour = output();
  readonly turnDownTour = output();

  protected readonly texts = Texts.current.welcome;
  protected readonly tourTexts = Texts.current.tour;
  protected readonly findLabel = Texts.current.findProjects.link;
  protected readonly hasRecentProjects = computed(() => this.recentProjects().length > 0);

  // The steps' icons, in the order of Texts.current.welcome.steps.
  private static readonly STEP_ICONS: readonly IconName[] = ["folder-open", "save", "git-branch"];

  protected readonly steps: readonly WelcomeStep[] = Texts.current.welcome.steps.map(
    (step, index) => ({
      number: index + 1,
      icon: WelcomeScreen.STEP_ICONS[index] ?? "help",
      title: step.title,
      description: step.description(KeyboardUtils.saveShortcut()),
    }),
  );
}
