import type { AppTexts } from "../models/app-texts";
import { ACTIVITY_TEXTS_EN } from "./activity-texts.en";
import { CLEANUP_DIALOG_TEXTS_EN } from "./cleanup-dialog-texts.en";
import { COMMON_TEXTS_EN } from "./common-texts.en";
import { COPY_DIALOG_TEXTS_EN } from "./copy-dialog-texts.en";
import { DELETE_HISTORIES_TEXTS_EN } from "./delete-histories-texts.en";
import { DETAILS_TEXTS_EN } from "./details-texts.en";
import { DISCARD_DIALOG_TEXTS_EN } from "./discard-dialog-texts.en";
import { EXPORT_FOLDER_DIALOG_TEXTS_EN } from "./export-folder-dialog-texts.en";
import { EXPORT_TEXTS_EN } from "./export-texts.en";
import { FIND_PROJECTS_TEXTS_EN } from "./find-projects-texts.en";
import { GUIDE_TEXTS_EN } from "./guide-texts.en";
import { HEADER_TEXTS_EN } from "./header-texts.en";
import { HISTORY_TEXTS_EN } from "./history-texts.en";
import { PROBLEM_REPORT_TEXTS_EN } from "./problem-report-texts.en";
import { PROJECT_FILES_DIALOG_TEXTS_EN } from "./project-files-dialog-texts.en";
import { PROJECT_TEXTS_EN } from "./project-texts.en";
import { RECENT_PROBLEMS_TEXTS_EN } from "./recent-problems-texts.en";
import { RESTORE_DIALOG_TEXTS_EN } from "./restore-dialog-texts.en";
import { SETTINGS_TEXTS_EN } from "./settings-texts.en";
import { SNAPSHOT_DIALOG_TEXTS_EN } from "./snapshot-dialog-texts.en";
import { TOUR_TEXTS_EN } from "./tour-texts.en";
import { WELCOME_TEXTS_EN } from "./welcome-texts.en";

/** The English texts: the app's wording. Change a text here and nowhere else. */
export const APP_TEXTS_EN: AppTexts = {
  common: COMMON_TEXTS_EN,
  project: PROJECT_TEXTS_EN,
  header: HEADER_TEXTS_EN,
  history: HISTORY_TEXTS_EN,
  details: DETAILS_TEXTS_EN,
  snapshotDialog: SNAPSHOT_DIALOG_TEXTS_EN,
  restoreDialog: RESTORE_DIALOG_TEXTS_EN,
  copyDialog: COPY_DIALOG_TEXTS_EN,
  cleanupDialog: CLEANUP_DIALOG_TEXTS_EN,
  deleteHistories: DELETE_HISTORIES_TEXTS_EN,
  projectFilesDialog: PROJECT_FILES_DIALOG_TEXTS_EN,
  problemReport: PROBLEM_REPORT_TEXTS_EN,
  recentProblems: RECENT_PROBLEMS_TEXTS_EN,
  settings: SETTINGS_TEXTS_EN,
  activity: ACTIVITY_TEXTS_EN,
  welcome: WELCOME_TEXTS_EN,
  findProjects: FIND_PROJECTS_TEXTS_EN,
  guide: GUIDE_TEXTS_EN,
  tour: TOUR_TEXTS_EN,
  exports: EXPORT_TEXTS_EN,
  discardDialog: DISCARD_DIALOG_TEXTS_EN,
  exportFolderDialog: EXPORT_FOLDER_DIALOG_TEXTS_EN,
};
