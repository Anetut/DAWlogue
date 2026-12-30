import { Injectable, inject } from "@angular/core";

import { ProblemReportBackendService } from "../../backend/problem-report/problem-report-backend.service";
import type { EmailService } from "../../backend/problem-report/models/email-service";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import type { ProblemReportDialogState } from "./models/problem-report-dialog-state";
import { Texts } from "../../shared/texts/texts";

/**
 * The "Report a problem" flow: describe it and add screenshots, save a report zip with the logs
 * (or skip it for a plain email), then open a new email in Gmail, Outlook.com or the email
 * program. Nothing is sent from the app; the user attaches the zip and presses Send.
 */
@Injectable({ providedIn: "root" })
export class ProblemReportDialogService {
  private static readonly SERVICE_NAMES = Texts.current.problemReport.emailServiceNames;

  private readonly problemReportBackend = inject(ProblemReportBackendService);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<ProblemReportDialogState>();

  readonly state = this.dialog.state;

  /** `description`: filled in already, as when reporting one of the recent problems. */
  async open(description = ""): Promise<void> {
    if (this.dialog.isOpen) return;
    this.dialog.open({
      step: "describe",
      emailAddress: null,
      setup: null,
      description,
      screenshotPaths: [],
      isWorking: false,
      errorMessage: null,
      preparedReport: null,
    });
    try {
      const info = await this.problemReportBackend.getProblemReportInfo();
      this.dialog.update({ emailAddress: info.emailAddress, setup: info.setup });
    } catch (error) {
      this.dialog.update({ errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  describe(description: string): void {
    this.dialog.update({ description });
  }

  async addScreenshots(): Promise<void> {
    await this.whileWorking(async () => {
      const chosen = await this.problemReportBackend.chooseReportScreenshots();
      const current = this.state()?.screenshotPaths ?? [];
      const added = chosen.filter((path) => !current.includes(path));
      this.dialog.update({ screenshotPaths: [...current, ...added] });
    });
  }

  removeScreenshot(path: string): void {
    const current = this.state()?.screenshotPaths ?? [];
    this.dialog.update({ screenshotPaths: current.filter((candidate) => candidate !== path) });
  }

  /** Save the zip, then ask where to write the email it goes with. */
  async prepareReport(): Promise<void> {
    const state = this.state();
    if (!state) return;
    await this.whileWorking(async () => {
      const preparedReport = await this.problemReportBackend.prepareProblemReport(
        state.description,
        state.screenshotPaths,
      );
      this.dialog.update({ step: "send", preparedReport });
    });
  }

  /** Skip the zip: straight to where to write the email. */
  choosePlainEmail(): void {
    if (this.state()?.isWorking) return;
    this.dialog.update({ step: "send", preparedReport: null, errorMessage: null });
  }

  back(): void {
    if (this.state()?.isWorking) return;
    this.dialog.update({ step: "describe", preparedReport: null, errorMessage: null });
  }

  async writeEmail(service: EmailService): Promise<void> {
    const state = this.state();
    if (!state) return;
    const name = ProblemReportDialogService.SERVICE_NAMES[service];
    await this.whileWorking(async () => {
      const isOpened = await this.problemReportBackend.writeProblemEmail(
        service,
        state.description,
        state.preparedReport?.fileName ?? null,
      );
      if (isOpened) {
        this.toasts.show(Texts.current.problemReport.emailOpening(name), "success");
      } else {
        this.dialog.update({
          errorMessage: Texts.current.problemReport.emailCouldNotOpen(name),
        });
      }
    });
  }

  async copyAddress(): Promise<void> {
    const address = this.state()?.emailAddress;
    if (!address) return;
    try {
      await navigator.clipboard.writeText(address);
      this.toasts.show(Texts.current.problemReport.copied(address), "success");
    } catch {
      this.toasts.show(Texts.current.problemReport.copyFailed(address), "warning");
    }
  }

  close(): void {
    if (!this.state()?.isWorking) this.dialog.close();
  }

  private async whileWorking(work: () => Promise<void>): Promise<void> {
    if (!this.state() || this.state()?.isWorking) return;
    this.dialog.update({ isWorking: true, errorMessage: null });
    try {
      await work();
    } catch (error) {
      this.dialog.update({ errorMessage: ErrorUtils.messageOf(error) });
    } finally {
      this.dialog.update({ isWorking: false });
    }
  }
}
