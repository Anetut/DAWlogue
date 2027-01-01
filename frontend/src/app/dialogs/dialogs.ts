import { ChangeDetectionStrategy, Component, computed, inject } from "@angular/core";

import { BigFirstCopyDialog } from "./big-first-copy/big-first-copy-dialog";
import { BigFirstCopyDialogService } from "./big-first-copy/big-first-copy-dialog.service";
import { CleanupDialog } from "./cleanup/cleanup-dialog";
import { CleanupDialogService } from "./cleanup/cleanup-dialog.service";
import { CopyDialog } from "./copy/copy-dialog";
import { CopyDialogService } from "./copy/copy-dialog.service";
import { DeleteModeService } from "../delete-mode/delete-mode.service";
import { DiscardChangesDialog } from "./discard-changes/discard-changes-dialog";
import { DiscardChangesDialogService } from "./discard-changes/discard-changes-dialog.service";
import { DeleteHistoriesDialog } from "./delete-histories/delete-histories-dialog";
import { DeleteHistoriesDialogService } from "./delete-histories/delete-histories-dialog.service";
import { DeleteHistoryDialog } from "./delete-history/delete-history-dialog";
import { DeleteHistoryDialogService } from "./delete-history/delete-history-dialog.service";
import { DeleteSelectionDialog } from "./delete-selection/delete-selection-dialog";
import { DeleteVersionDialog } from "./delete-version/delete-version-dialog";
import { DeleteVersionDialogService } from "./delete-version/delete-version-dialog.service";
import { ExportFolderDialog } from "./export-folder/export-folder-dialog";
import { ExportFolderDialogService } from "./export-folder/export-folder-dialog.service";
import { ExternalSamplesDialog } from "./external-samples/external-samples-dialog";
import { ExternalSamplesDialogService } from "./external-samples/external-samples-dialog.service";
import { DocumentDialog } from "./document/document-dialog";
import { FilesInUseDialog } from "./files-in-use/files-in-use-dialog";
import { FindProjectsDialog } from "./find-projects/find-projects-dialog";
import { FindProjectsDialogService } from "./find-projects/find-projects-dialog.service";
import { FilesInUseDialogService } from "./files-in-use/files-in-use-dialog.service";
import { StatusProblemDialog } from "./status-problem/status-problem-dialog";
import { StatusProblemDialogService } from "./status-problem/status-problem-dialog.service";
import { DocumentDialogService } from "./document/document-dialog.service";
import { NameSaveDialog } from "./name-save/name-save-dialog";
import { NameSaveDialogService } from "./name-save/name-save-dialog.service";
import { GuideDialog } from "./guide/guide-dialog";
import { GuideDialogService } from "./guide/guide-dialog.service";
import { MissingProjectDialog } from "./missing-project/missing-project-dialog";
import { MissingProjectDialogService } from "./missing-project/missing-project-dialog.service";
import { ProblemReportDialog } from "./problem-report/problem-report-dialog";
import { ProblemReportDialogService } from "./problem-report/problem-report-dialog.service";
import { RecentProblemsDialog } from "./recent-problems/recent-problems-dialog";
import { RecentProblemsDialogService } from "./recent-problems/recent-problems-dialog.service";
import { RecentProblemsService } from "../shared/recent-problems/recent-problems.service";
import { RenameBranchDialog } from "./rename-branch/rename-branch-dialog";
import { RenameBranchDialogService } from "./rename-branch/rename-branch-dialog.service";
import { RestoreDialog } from "./restore/restore-dialog";
import { RestoreDialogService } from "./restore/restore-dialog.service";
import { SettingsDialog } from "./settings/settings-dialog";
import { SettingsDialogService } from "./settings/settings-dialog.service";
import { SnapshotDialog } from "./snapshot/snapshot-dialog";
import { TidyUpDialog } from "./tidy-up/tidy-up-dialog";
import { TidyUpDialogService } from "./tidy-up/tidy-up-dialog.service";
import { SnapshotDialogService } from "./snapshot/snapshot-dialog.service";
import { UnusedAudioDialog } from "./unused-audio/unused-audio-dialog";
import { UnusedAudioDialogService } from "./unused-audio/unused-audio-dialog.service";
import { UnsavedChangesDialog } from "./unsaved-changes/unsaved-changes-dialog";
import { UnsavedChangesDialogService } from "./unsaved-changes/unsaved-changes-dialog.service";
import { ProjectStore } from "../project/project.store";
import { Texts } from "../shared/texts/texts";

/**
 * Shows whichever dialog is open. Each dialog's service decides when it opens and what it shows;
 * this only connects the dialog components to their services.
 */
@Component({
  selector: "app-dialogs",
  imports: [
    BigFirstCopyDialog,
    CleanupDialog,
    CopyDialog,
    DeleteHistoriesDialog,
    DeleteHistoryDialog,
    DeleteSelectionDialog,
    DeleteVersionDialog,
    DiscardChangesDialog,
    DocumentDialog,
    ExportFolderDialog,
    FilesInUseDialog,
    StatusProblemDialog,
    FindProjectsDialog,
    GuideDialog,
    MissingProjectDialog,
    NameSaveDialog,
    ExternalSamplesDialog,
    ProblemReportDialog,
    RecentProblemsDialog,
    RenameBranchDialog,
    RestoreDialog,
    SettingsDialog,
    SnapshotDialog,
    TidyUpDialog,
    UnsavedChangesDialog,
    UnusedAudioDialog,
  ],
  templateUrl: "./dialogs.html",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Dialogs {
  protected readonly bigFirstCopyDialog = inject(BigFirstCopyDialogService);
  protected readonly missingProjectDialog = inject(MissingProjectDialogService);
  protected readonly guideDialog = inject(GuideDialogService);
  protected readonly guideTitle = Texts.current.header.userGuide.label;
  protected readonly snapshotDialog = inject(SnapshotDialogService);
  protected readonly documentDialog = inject(DocumentDialogService);
  protected readonly unsavedChangesDialog = inject(UnsavedChangesDialogService);
  protected readonly discardChangesDialog = inject(DiscardChangesDialogService);
  protected readonly exportFolderDialog = inject(ExportFolderDialogService);
  protected readonly restoreDialog = inject(RestoreDialogService);
  protected readonly copyDialog = inject(CopyDialogService);
  protected readonly externalSamplesDialog = inject(ExternalSamplesDialogService);
  protected readonly renameBranchDialog = inject(RenameBranchDialogService);
  protected readonly cleanupDialog = inject(CleanupDialogService);
  protected readonly deleteHistoryDialog = inject(DeleteHistoryDialogService);
  protected readonly unusedAudioDialog = inject(UnusedAudioDialogService);
  protected readonly deleteVersionDialog = inject(DeleteVersionDialogService);
  protected readonly problemReportDialog = inject(ProblemReportDialogService);
  protected readonly recentProblemsDialog = inject(RecentProblemsDialogService);
  protected readonly recentProblems = inject(RecentProblemsService);
  protected readonly deleteMode = inject(DeleteModeService);
  protected readonly tidyUpDialog = inject(TidyUpDialogService);
  protected readonly nameSaveDialog = inject(NameSaveDialogService);
  protected readonly settingsDialog = inject(SettingsDialogService);
  protected readonly filesInUseDialog = inject(FilesInUseDialogService);
  protected readonly statusProblemDialog = inject(StatusProblemDialogService);
  protected readonly findProjectsDialog = inject(FindProjectsDialogService);
  protected readonly deleteHistoriesDialog = inject(DeleteHistoriesDialogService);
  protected readonly fileManagerFallbackName = Texts.current.header.fileManagerFallbackName;
  protected readonly store = inject(ProjectStore);
  /** Settings name the open project's DAW; without a project, a general name. */
  protected readonly dawShortName = computed(
    () => this.store.project()?.daw.shortName ?? Texts.current.header.musicProgramFallbackName,
  );
}
