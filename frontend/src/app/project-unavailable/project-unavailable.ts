import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { ProjectPayload } from "../backend/project/models/project-payload";
import { Icon } from "../shared/icon/icon";
import { Texts } from "../shared/texts/texts";

/**
 * In place of the history while the open project can't be reached: its folder is gone (a
 * drive disconnected, a move or rename) or only its history folder is. What the window showed
 * was out of date and every action would fail, so it says what happened and the ways on. It
 * gives way to the history by itself once the folder is back (the next status check).
 */
@Component({
  selector: "app-project-unavailable",
  imports: [Icon],
  templateUrl: "./project-unavailable.html",
  styleUrl: "./project-unavailable.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ProjectUnavailable {
  readonly project = input.required<ProjectPayload>();
  /** Python's message: what happened and that nothing was changed. */
  readonly reason = input.required<string>();
  /** Only the history folder is gone: the project folder is still there. */
  readonly isOnlyHistoryGone = input(false);
  readonly fileManagerName = input.required<string>();
  readonly relink = output();
  readonly startNewHistory = output();
  readonly showProjectFolder = output();
  readonly closeProject = output();
  readonly removeFromList = output();

  protected readonly texts = Texts.current.project;
  protected readonly title = computed(() =>
    this.isOnlyHistoryGone()
      ? this.texts.historyGoneTitle(this.project().name)
      : this.texts.unavailableTitle(this.project().name),
  );
  protected readonly showLabel = computed(() =>
    Texts.current.projectFilesDialog.showProjectFolderIn(this.fileManagerName()),
  );
}
