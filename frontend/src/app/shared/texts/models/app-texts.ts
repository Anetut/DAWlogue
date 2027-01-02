import type { ActivityTexts } from "./activity-texts";
import type { CleanupDialogTexts } from "./cleanup-dialog-texts";
import type { CommonTexts } from "./common-texts";
import type { CopyDialogTexts } from "./copy-dialog-texts";
import type { DeleteHistoriesTexts } from "./delete-histories-texts";
import type { DetailsTexts } from "./details-texts";
import type { DiscardDialogTexts } from "./discard-dialog-texts";
import type { ExportFolderDialogTexts } from "./export-folder-dialog-texts";
import type { ExportTexts } from "./export-texts";
import type { FindProjectsTexts } from "./find-projects-texts";
import type { GuideTexts } from "./guide-texts";
import type { HeaderTexts } from "./header-texts";
import type { HistoryTexts } from "./history-texts";
import type { ProblemReportTexts } from "./problem-report-texts";
import type { ProjectFilesDialogTexts } from "./project-files-dialog-texts";
import type { ProjectTexts } from "./project-texts";
import type { RecentProblemsTexts } from "./recent-problems-texts";
import type { RestoreDialogTexts } from "./restore-dialog-texts";
import type { SettingsTexts } from "./settings-texts";
import type { SnapshotDialogTexts } from "./snapshot-dialog-texts";
import type { TourTexts } from "./tour-texts";
import type { WelcomeTexts } from "./welcome-texts";

/** Every text the window builds in code, by area. A translation fills each one. */
export interface AppTexts {
  common: CommonTexts;
  project: ProjectTexts;
  header: HeaderTexts;
  history: HistoryTexts;
  details: DetailsTexts;
  snapshotDialog: SnapshotDialogTexts;
  restoreDialog: RestoreDialogTexts;
  copyDialog: CopyDialogTexts;
  cleanupDialog: CleanupDialogTexts;
  deleteHistories: DeleteHistoriesTexts;
  projectFilesDialog: ProjectFilesDialogTexts;
  problemReport: ProblemReportTexts;
  recentProblems: RecentProblemsTexts;
  settings: SettingsTexts;
  activity: ActivityTexts;
  welcome: WelcomeTexts;
  findProjects: FindProjectsTexts;
  guide: GuideTexts;
  tour: TourTexts;
  exports: ExportTexts;
  discardDialog: DiscardDialogTexts;
  exportFolderDialog: ExportFolderDialogTexts;
}
