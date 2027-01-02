import type { ProjectPayload } from "../project/models/project-payload";

/** The Python calls for the tour (redawnance/api/tour_calls.py), as pywebview exposes them. */
export interface TourPythonApi {
  start_tour(): Promise<ProjectPayload>;
  end_tour(): Promise<ProjectPayload | null>;
}
