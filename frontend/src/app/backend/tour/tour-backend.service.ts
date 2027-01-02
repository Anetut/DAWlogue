import { Injectable, inject } from "@angular/core";

import type { ProjectPayload } from "../project/models/project-payload";
import { PythonBridge } from "../python-bridge";

/** Python calls for the tour, which runs on a sample song of its own. */
@Injectable({ providedIn: "root" })
export class TourBackendService {
  private readonly python = inject(PythonBridge);

  /** Open the sample song, made anew; the project open until now opens again at `endTour`. */
  startTour(): Promise<ProjectPayload> {
    return this.python.call((api) => api.start_tour());
  }

  /** Delete the sample song and open the project open before; null: the start screen. */
  endTour(): Promise<ProjectPayload | null> {
    return this.python.call((api) => api.end_tour());
  }
}
