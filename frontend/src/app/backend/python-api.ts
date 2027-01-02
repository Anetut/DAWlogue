import type { AppPythonApi } from "./app/app-python-api";
import type { ProjectPythonApi } from "./project/project-python-api";
import type { HistoryPythonApi } from "./history/history-python-api";
import type { CleanupPythonApi } from "./cleanup/cleanup-python-api";
import type { ProblemReportPythonApi } from "./problem-report/problem-report-python-api";
import type { ProjectSearchPythonApi } from "./project-search/project-search-python-api";
import type { TourPythonApi } from "./tour/tour-python-api";

/** Every Python method pywebview exposes (snake_case), from each area's slice. */
export type PythonApi = AppPythonApi &
  ProjectPythonApi &
  HistoryPythonApi &
  CleanupPythonApi &
  ProblemReportPythonApi &
  ProjectSearchPythonApi &
  TourPythonApi;
