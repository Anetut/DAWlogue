import { ErrorHandler, Injectable, inject } from "@angular/core";

import { AppBackendService } from "../../backend/app/app-backend.service";

/**
 * Angular's handler for errors nothing else caught (including the browser's global errors and
 * rejected promises): still shown in the console, and also written to the app's log file, so a
 * problem in the window can be looked at afterwards.
 */
@Injectable()
export class ReportingErrorHandler implements ErrorHandler {
  private readonly appBackend = inject(AppBackendService);

  handleError(error: unknown): void {
    console.error(error);
    const message = error instanceof Error ? `${error.name}: ${error.message}` : String(error);
    const details = error instanceof Error ? (error.stack ?? "") : "";
    // Logging must never cause another error: if Python can't be reached, the console has it.
    this.appBackend.logFrontendError(message, details).catch(() => undefined);
  }
}
