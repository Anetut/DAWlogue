import { Injectable, inject } from "@angular/core";

import type { HistoriesDeletedPayload } from "../../backend/cleanup/models/histories-deleted-payload";
import { ProjectBackendService } from "../../backend/project/project-backend.service";
import { ProjectSearchBackendService } from "../../backend/project-search/project-search-backend.service";
import { ProjectOpening } from "../../project/project-opening";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { DeleteHistoriesDialogService } from "../delete-histories/delete-histories-dialog.service";
import type { FindProjectsDialogState } from "./models/find-projects-dialog-state";

/**
 * Find projects: shows the projects opened here before and suggested folders; a search runs in
 * Python's background and is followed here every moment while it runs. Closing stops it.
 */
@Injectable({ providedIn: "root" })
export class FindProjectsDialogService {
  private readonly searchBackend = inject(ProjectSearchBackendService);
  private readonly projectBackend = inject(ProjectBackendService);
  private readonly opening = inject(ProjectOpening);
  private readonly toasts = inject(ToastService);
  private readonly deleteHistoriesDialog = inject(DeleteHistoriesDialogService);
  private readonly dialog = new DialogState<FindProjectsDialogState>();
  private static readonly FOLLOW_EVERY_MS = 300;
  private followTimer: ReturnType<typeof setTimeout> | null = null;

  readonly state = this.dialog.state;

  async open(): Promise<void> {
    if (this.dialog.isOpen) return;
    try {
      const [known, folders] = await Promise.all([
        this.searchBackend.getKnownProjects(),
        this.searchBackend.getSearchFolders(),
      ]);
      this.dialog.open({
        known,
        folders,
        search: null,
        errorMessage: null,
        isTicking: false,
        ticked: [],
        deletedHistories: [],
        outcome: null,
      });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  /** Search a folder for projects; a search already running gives way. */
  async search(folder: string): Promise<void> {
    if (!this.dialog.isOpen) return;
    try {
      const search = await this.searchBackend.startProjectSearch(folder);
      this.dialog.update({ search, errorMessage: null });
      this.followLater();
    } catch (error) {
      this.dialog.update({ errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  /** Pick any folder or drive to search. */
  async chooseFolder(): Promise<void> {
    const folder = await this.projectBackend.chooseProjectFolder().catch(() => null);
    if (folder !== null) await this.search(folder);
  }

  async stop(): Promise<void> {
    const search = await this.searchBackend.cancelProjectSearch().catch(() => null);
    if (search && this.dialog.isOpen) this.dialog.update({ search });
  }

  /** Open a found or known project (a folder without a history asks first, as usual). */
  async openProject(folder: string, name: string): Promise<void> {
    this.close();
    await this.opening.openRecentProject(folder, name);
  }

  /** Tick box beside each project with a history, to delete those histories in one go. */
  startTicking(): void {
    this.dialog.update({ isTicking: true, ticked: [], outcome: null });
  }

  tick(folder: string): void {
    const ticked = this.state()?.ticked ?? [];
    this.dialog.update({
      ticked: ticked.includes(folder) ? ticked.filter((f) => f !== folder) : [...ticked, folder],
    });
  }

  stopTicking(): void {
    this.dialog.update({ isTicking: false, ticked: [] });
  }

  /** Ask about deleting the ticked histories (in a dialog over this one); then the lists follow,
   * and this window says what was done. */
  async deleteTicked(folders: string[]): Promise<void> {
    let result: HistoriesDeletedPayload | null;
    try {
      result = await this.deleteHistoriesDialog.open(folders);
    } catch (error) {
      this.dialog.update({ errorMessage: ErrorUtils.messageOf(error) });
      return;
    }
    const state = this.state();
    if (!result || !state) return;
    this.dialog.update({
      known: result.known,
      isTicking: false,
      ticked: [],
      deletedHistories: [...state.deletedHistories, ...result.deletedFolders],
      outcome: DeleteHistoriesDialogService.outcome(result),
      errorMessage: null,
    });
  }

  close(): void {
    if (this.state()?.search?.isRunning) void this.searchBackend.cancelProjectSearch();
    this.stopFollowing();
    this.dialog.close();
  }

  private followLater(): void {
    this.stopFollowing();
    this.followTimer = setTimeout(
      () => void this.follow(),
      FindProjectsDialogService.FOLLOW_EVERY_MS,
    );
  }

  private async follow(): Promise<void> {
    this.followTimer = null;
    if (!this.dialog.isOpen) return;
    const search = await this.searchBackend.getProjectSearch().catch(() => null);
    if (!search || this.state() === null) return; // closed while Python answered
    this.dialog.update({ search });
    if (search.isRunning) this.followLater();
  }

  private stopFollowing(): void {
    if (this.followTimer !== null) clearTimeout(this.followTimer);
    this.followTimer = null;
  }
}
