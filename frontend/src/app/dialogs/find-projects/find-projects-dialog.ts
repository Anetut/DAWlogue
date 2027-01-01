import { NgTemplateOutlet } from "@angular/common";
import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { FoundProjectPayload } from "../../backend/project-search/models/found-project-payload";
import { Icon } from "../../shared/icon/icon";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { Texts } from "../../shared/texts/texts";
import type { FindProjectsDialogState } from "./models/find-projects-dialog-state";

/**
 * Find projects: where to look, how the search goes, and the projects to open. It can also tick
 * the projects with a history, to delete those histories in one go.
 */
@Component({
  selector: "app-find-projects-dialog",
  imports: [Icon, ModalDialog, NgTemplateOutlet],
  templateUrl: "./find-projects-dialog.html",
  styleUrl: "./find-projects-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class FindProjectsDialog {
  readonly state = input.required<FindProjectsDialogState>();
  readonly appName = input.required<string>();
  readonly searchFolder = output<string>();
  readonly chooseFolder = output();
  readonly stop = output();
  readonly openProject = output<{ folder: string; name: string }>();
  readonly startTicking = output();
  readonly tick = output<string>();
  readonly stopTicking = output();
  readonly deleteTicked = output<string[]>();
  readonly closed = output();

  protected readonly texts = Texts.current.findProjects;
  protected readonly cancelLabel = Texts.current.common.cancel;

  /** Projects with a history first, then folders that could start one; each in name order. A
   * history deleted here since the search found it is gone from the list too. */
  protected readonly found = computed((): FoundProjectPayload[] => {
    const deleted = new Set(this.state().deletedHistories);
    const found = (this.state().search?.found ?? []).map((project) =>
      deleted.has(project.folder) ? { ...project, hasHistory: false } : project,
    );
    return found.sort(
      (a, b) => Number(b.hasHistory) - Number(a.hasHistory) || a.name.localeCompare(b.name),
    );
  });

  /** The projects shown with a history: only those can be ticked. */
  protected readonly tickable = computed((): string[] => {
    const state = this.state();
    const projects = state.search
      ? this.found().filter((project) => project.hasHistory)
      : state.known.filter((project) => project.isAvailable);
    return projects.map((project) => project.folder);
  });

  /** The ticked projects still shown: another search leaves out the others. */
  protected readonly ticked = computed((): string[] => {
    const tickable = new Set(this.tickable());
    return this.state().ticked.filter((folder) => tickable.has(folder));
  });

  protected readonly searchedFolderName = computed(() => {
    const folder = this.state().search?.folder ?? "";
    return folder.split(/[\\/]/).filter(Boolean).at(-1) ?? folder;
  });

  protected open(project: { folder: string; name: string }): void {
    this.openProject.emit({ folder: project.folder, name: project.name });
  }

  protected isTicked(folder: string): boolean {
    return this.state().ticked.includes(folder);
  }
}
