import { Injectable, computed, inject, signal } from "@angular/core";

import { AppBackendService } from "../backend/app/app-backend.service";
import { ProjectBackendService } from "../backend/project/project-backend.service";
import { TourBackendService } from "../backend/tour/tour-backend.service";
import { ProjectStore } from "../project/project.store";
import { TaskQueue } from "../shared/task-queue/task-queue";
import { Texts } from "../shared/texts/texts";
import { ToastService } from "../shared/toasts/toast.service";
import { ErrorUtils } from "../shared/utils/error.utils";
import type { TourStep } from "./models/tour-step";
import { TourStepsUtils } from "./utils/tour-steps.utils";

/**
 * The tour: a few steps, each pointing at one part of the window, on a sample song Python makes
 * for it (redawnance/api/tour_calls.py). Skipping or finishing puts back the project open before.
 * The start screen offers it until it is taken or turned down; the Help menu always has it.
 */
@Injectable({ providedIn: "root" })
export class TourService {
  private readonly tourBackend = inject(TourBackendService);
  private readonly appBackend = inject(AppBackendService);
  private readonly projectBackend = inject(ProjectBackendService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly indexState = signal<number | null>(null); // null: no tour
  private readonly offeredState = signal(false);
  private wasDetailsPanelCollapsed = false;

  readonly steps = TourStepsUtils.STEPS;
  readonly index = this.indexState.asReadonly();
  readonly isRunning = computed(() => this.indexState() !== null);
  readonly step = computed((): TourStep | null => {
    const index = this.indexState();
    return index === null ? null : (this.steps[index] ?? null);
  });
  /** The start screen offers the tour. */
  readonly isOffered = this.offeredState.asReadonly();

  /** As Python remembers it, when the window starts. */
  setOffered(isOffered: boolean): void {
    this.offeredState.set(isOffered);
  }

  /** "Not now" on the start screen: the Help menu still has it. */
  async turnDownOffer(): Promise<void> {
    this.offeredState.set(false);
    await this.appBackend.closeTourOffer().catch(() => undefined); // offered once more at worst
  }

  /** Open the sample song and show the first step. Started again, it starts over. */
  async start(): Promise<void> {
    this.offeredState.set(false);
    try {
      const project = await this.queue.run(Texts.current.activity.startingTour, () =>
        this.tourBackend.startTour(),
      );
      if (!this.isRunning()) this.wasDetailsPanelCollapsed = this.store.isDetailsPanelCollapsed();
      this.store.setProject(project);
      this.store.setDetailsPanelCollapsed(false); // its steps point inside; not remembered
      this.show(0);
      // The project switcher's list: the project open until now isn't open any more.
      this.store.setRecentProjects(await this.projectBackend.getRecentProjects());
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  next(): void {
    const index = this.indexState();
    if (index === null) return;
    if (index + 1 >= this.steps.length) void this.end();
    else this.show(index + 1);
  }

  back(): void {
    const index = this.indexState();
    if (index !== null && index > 0) this.show(index - 1);
  }

  /** Skip or finish: the sample song goes, and the project open before comes back. */
  async end(): Promise<void> {
    if (!this.isRunning()) return;
    this.indexState.set(null);
    this.store.setDetailsPanelCollapsed(this.wasDetailsPanelCollapsed);
    try {
      const project = await this.queue.run(Texts.current.activity.endingTour, () =>
        this.tourBackend.endTour(),
      );
      if (project) this.store.setProject(project);
      else this.store.clearProject();
      this.store.setRecentProjects(await this.projectBackend.getRecentProjects());
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  private show(index: number): void {
    const label = this.steps[index]?.showsVersion;
    const version = this.store.project()?.snapshots.find((snapshot) => snapshot.label === label);
    if (label && version) this.store.select(version.id);
    this.indexState.set(index);
  }
}
