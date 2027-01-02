import { DOCUMENT } from "@angular/common";
import { ChangeDetectionStrategy, Component, DestroyRef, computed, inject } from "@angular/core";

import { DeleteModeBar } from "./delete-mode/delete-mode-bar/delete-mode-bar";
import { DeleteModeService } from "./delete-mode/delete-mode.service";
import { TaskQueue } from "./shared/task-queue/task-queue";
import { DawFollowBar } from "./daw-follow/daw-follow-bar/daw-follow-bar";
import { DawFollowService } from "./daw-follow/daw-follow.service";
import { ExportFolderDialogService } from "./dialogs/export-folder/export-folder-dialog.service";
import { ExportNoticeService } from "./exports/export-notice.service";
import type { OpenedProjectPayload } from "./backend/project/models/opened-project-payload";
import { TidyUpDialogService } from "./dialogs/tidy-up/tidy-up-dialog.service";
import { NameSaveDialogService } from "./dialogs/name-save/name-save-dialog.service";
import { SettingsDialogService } from "./dialogs/settings/settings-dialog.service";

import { CleanupDialogService } from "./dialogs/cleanup/cleanup-dialog.service";
import { CopyDialogService } from "./dialogs/copy/copy-dialog.service";
import { DeleteHistoryDialogService } from "./dialogs/delete-history/delete-history-dialog.service";
import { UnusedAudioDialogService } from "./dialogs/unused-audio/unused-audio-dialog.service";
import { DeleteVersionDialogService } from "./dialogs/delete-version/delete-version-dialog.service";
import { Dialogs } from "./dialogs/dialogs";
import { ExternalSamplesDialogService } from "./dialogs/external-samples/external-samples-dialog.service";
import { FilesInUseDialogService } from "./dialogs/files-in-use/files-in-use-dialog.service";
import { StatusProblemDialogService } from "./dialogs/status-problem/status-problem-dialog.service";
import { FindProjectsDialogService } from "./dialogs/find-projects/find-projects-dialog.service";
import { DocumentDialogService } from "./dialogs/document/document-dialog.service";
import { AppDocumentsUtils } from "./dialogs/document/utils/app-documents.utils";
import { GuideDialogService } from "./dialogs/guide/guide-dialog.service";
import { ProblemReportDialogService } from "./dialogs/problem-report/problem-report-dialog.service";
import { RecentProblemsDialogService } from "./dialogs/recent-problems/recent-problems-dialog.service";
import { RecentProblemsService } from "./shared/recent-problems/recent-problems.service";
import { RenameBranchDialogService } from "./dialogs/rename-branch/rename-branch-dialog.service";
import { RestoreDialogService } from "./dialogs/restore/restore-dialog.service";
import { SnapshotDialogService } from "./dialogs/snapshot/snapshot-dialog.service";
import { UnsavedChangesDialogService } from "./dialogs/unsaved-changes/unsaved-changes-dialog.service";
import { HeaderBar } from "./header-bar/header-bar";
import { HistoryTree } from "./history-tree/history-tree";
import { PreviewPlaybackService } from "./preview-playback/preview-playback.service";
import { PreviewActions } from "./project/preview-actions";
import { ProjectActions } from "./project/project-actions";
import { ProjectOpening } from "./project/project-opening";
import { VersionActions } from "./project/version-actions";
import { ProjectStore } from "./project/project.store";
import { WorkingStatusWatcher } from "./project/working-status-watcher.service";
import { Icon } from "./shared/icon/icon";
import { ProjectUnavailable } from "./project-unavailable/project-unavailable";
import { Texts } from "./shared/texts/texts";
import { LoadingIndicator } from "./shared/loading-indicator/loading-indicator";
import { Toasts } from "./shared/toasts/toasts";
import { KeyboardUtils } from "./shared/utils/keyboard.utils";
import { SnapshotNameUtils } from "./shared/utils/snapshot-name.utils";
import { SnapshotDetails } from "./snapshot-details/snapshot-details";
import { TourOverlay } from "./tour/tour-overlay/tour-overlay";
import { TourService } from "./tour/tour.service";
import { WelcomeScreen } from "./welcome-screen/welcome-screen";

/**
 * The page: header on top, then either the welcome screen or the tree with its details panel,
 * plus the open dialog. Clicks on the page open dialogs through their services.
 */
@Component({
  selector: "app-root",
  imports: [
    DawFollowBar,
    DeleteModeBar,
    Dialogs,
    HeaderBar,
    HistoryTree,
    Icon,
    LoadingIndicator,
    ProjectUnavailable,
    SnapshotDetails,
    Toasts,
    TourOverlay,
    WelcomeScreen,
  ],
  templateUrl: "./app.html",
  styleUrl: "./app.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
  host: {
    "[class.is-working]": "queue.activity() !== null",
    "(document:keydown)": "onKeydown($event)",
    // Python's background thread kept a save: the set was saved in the DAW.
    "(window:redawnance-save-kept)": "actions.showKeptSave()",
    // The DAW opened a set from another project folder (Python reads the DAW's log).
    "(window:redawnance-project-opened-in-daw)": "onProjectOpenedInDaw($event)",
    // A mix was exported from the DAW into the project folder: attached, or a question.
    "(window:redawnance-export-found)": "exportNotices.exportFound($event)",
  },
})
export class App {
  protected readonly store = inject(ProjectStore);
  protected readonly actions = inject(ProjectActions);
  protected readonly opening = inject(ProjectOpening);
  protected readonly versions = inject(VersionActions);
  protected readonly previews = inject(PreviewActions);
  protected readonly snapshotDialog = inject(SnapshotDialogService);
  protected readonly restoreDialog = inject(RestoreDialogService);
  protected readonly copyDialog = inject(CopyDialogService);
  protected readonly externalSamplesDialog = inject(ExternalSamplesDialogService);
  protected readonly filesInUseDialog = inject(FilesInUseDialogService);
  protected readonly statusProblemDialog = inject(StatusProblemDialogService);
  protected readonly findProjectsDialog = inject(FindProjectsDialogService);
  protected readonly unsavedChangesDialog = inject(UnsavedChangesDialogService);
  protected readonly renameBranchDialog = inject(RenameBranchDialogService);
  protected readonly cleanupDialog = inject(CleanupDialogService);
  protected readonly deleteHistoryDialog = inject(DeleteHistoryDialogService);
  protected readonly unusedAudioDialog = inject(UnusedAudioDialogService);
  protected readonly deleteVersionDialog = inject(DeleteVersionDialogService);
  protected readonly previewPlayback = inject(PreviewPlaybackService);
  protected readonly documentDialog = inject(DocumentDialogService);
  protected readonly problemReportDialog = inject(ProblemReportDialogService);
  protected readonly recentProblemsDialog = inject(RecentProblemsDialogService);
  protected readonly recentProblems = inject(RecentProblemsService);
  protected readonly deleteMode = inject(DeleteModeService);
  protected readonly queue = inject(TaskQueue);
  protected readonly fileManagerFallbackName = Texts.current.header.fileManagerFallbackName;
  protected readonly dawFollow = inject(DawFollowService);
  protected readonly tour = inject(TourService);
  protected readonly exportNotices = inject(ExportNoticeService);
  protected readonly exportFolderDialog = inject(ExportFolderDialogService);
  protected readonly tidyUpDialog = inject(TidyUpDialogService);
  protected readonly nameSaveDialog = inject(NameSaveDialogService);
  protected readonly settingsDialog = inject(SettingsDialogService);
  protected readonly documents = AppDocumentsUtils;
  protected readonly guideDialog = inject(GuideDialogService);
  private readonly document = inject(DOCUMENT);
  /** Something besides the snapshot the project is on, so "Select" has something to delete. */
  protected readonly canDeleteAny = computed(() => {
    const project = this.store.project();
    return project?.snapshots.some((s) => s.id !== project.status.headSnapshotId) ?? false;
  });
  /** For the collapsed details strip: which version or save is selected. */
  protected readonly selectedName = computed(() => {
    const snapshot = this.store.selectedSnapshot();
    return snapshot ? SnapshotNameUtils.nameOf(snapshot) : null;
  });

  constructor() {
    void this.opening.start();
    inject(WorkingStatusWatcher).start(inject(DestroyRef));
  }

  /** Switch right away when that interrupts nothing; else the bar under the header offers it. */
  protected onProjectOpenedInDaw(event: Event): void {
    const opened = (event as CustomEvent<OpenedProjectPayload>).detail;
    const isDialogOpen = this.document.querySelector("dialog[open]") !== null;
    this.dawFollow.projectOpened(opened, !isDialogOpen && !this.deleteMode.isActive());
  }

  /** Ctrl+S (⌘S on a Mac) saves a snapshot, like saving the set in Ableton. Escape leaves delete
   * mode, unless a dialog is open: then Escape is the dialog's. */
  protected onKeydown(event: KeyboardEvent): void {
    if (this.tour.isRunning()) return; // the tour has its own keys, and nothing to save
    if (event.key === "Escape" && this.deleteMode.isActive()) {
      if (!this.document.querySelector("dialog[open]")) this.deleteMode.stop();
      return;
    }
    if (!KeyboardUtils.hasCommandKey(event) || event.key.toLowerCase() !== "s") return;
    event.preventDefault();
    void this.snapshotDialog.open();
  }
}
