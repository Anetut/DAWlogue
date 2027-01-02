import type { Provider } from "@angular/core";

import { AppBackendService } from "../backend/app/app-backend.service";
import { ProjectBackendService } from "../backend/project/project-backend.service";
import { HistoryBackendService } from "../backend/history/history-backend.service";
import { CleanupBackendService } from "../backend/cleanup/cleanup-backend.service";
import { ProblemReportBackendService } from "../backend/problem-report/problem-report-backend.service";
import { ProjectSearchBackendService } from "../backend/project-search/project-search-backend.service";
import { TourBackendService } from "../backend/tour/tour-backend.service";

/** Every backend service answered by one fake: it needs only the methods a test calls. */
export class TestBackends {
  static provide(fake: object): Provider[] {
    return [
      AppBackendService,
      ProjectBackendService,
      HistoryBackendService,
      CleanupBackendService,
      ProblemReportBackendService,
      ProjectSearchBackendService,
      TourBackendService,
    ].map((service) => ({ provide: service, useValue: fake }));
  }
}
