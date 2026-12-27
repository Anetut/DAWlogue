import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { FoundProjectPayload } from "../../backend/project-search/models/found-project-payload";
import { Icon } from "../../shared/icon/icon";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { Texts } from "../../shared/texts/texts";
import type { FindProjectsDialogState } from "./models/find-projects-dialog-state";

/** Find projects: where to look, how the search goes, and the projects to open. */
@Component({
  selector: "app-find-projects-dialog",
  imports: [Icon, ModalDialog],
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
  readonly closed = output();

  protected readonly texts = Texts.current.findProjects;

  /** Projects with a history first, then folders that could start one; each in name order. */
  protected readonly found = computed((): FoundProjectPayload[] => {
    const found = [...(this.state().search?.found ?? [])];
    return found.sort(
      (a, b) => Number(b.hasHistory) - Number(a.hasHistory) || a.name.localeCompare(b.name),
    );
  });

  protected readonly searchedFolderName = computed(() => {
    const folder = this.state().search?.folder ?? "";
    return folder.split(/[\\/]/).filter(Boolean).at(-1) ?? folder;
  });

  protected open(project: { folder: string; name: string }): void {
    this.openProject.emit({ folder: project.folder, name: project.name });
  }
}
