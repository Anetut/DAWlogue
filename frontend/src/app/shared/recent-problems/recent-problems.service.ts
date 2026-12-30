import { Injectable, signal } from "@angular/core";

import type { RecentProblem } from "./models/recent-problem";

/**
 * Every error shown in a toast this session, newest first, so one that was closed or missed can
 * be read again, copied or reported (Help › Recent problems). Kept in memory only: the log file
 * keeps older ones.
 */
@Injectable({ providedIn: "root" })
export class RecentProblemsService {
  private static readonly KEPT = 20;

  private readonly kept = signal<readonly RecentProblem[]>([]);
  private nextId = 0;

  readonly problems = this.kept.asReadonly();

  record(message: string, happenedAt: Date = new Date()): void {
    const problem: RecentProblem = {
      id: this.nextId++,
      message,
      happenedAt: happenedAt.toISOString(),
    };
    this.kept.update((problems) => [problem, ...problems].slice(0, RecentProblemsService.KEPT));
  }
}
