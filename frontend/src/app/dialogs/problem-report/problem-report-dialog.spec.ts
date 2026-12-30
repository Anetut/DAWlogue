import { TestBed } from "@angular/core/testing";

import type { ProblemReportDialogState } from "./models/problem-report-dialog-state";
import { ProblemReportDialog } from "./problem-report-dialog";

describe("ProblemReportDialog", () => {
  const state: ProblemReportDialogState = {
    step: "describe",
    emailAddress: "reports@example.com",
    setup: "ReDAWnance 0.31.0\nSystem: Windows-11",
    description: "",
    screenshotPaths: ["C:\\Users\\me\\Pictures\\broken tree.png"],
    isWorking: false,
    errorMessage: null,
    preparedReport: null,
  };

  async function render(dialogState: ProblemReportDialogState) {
    const fixture = TestBed.createComponent(ProblemReportDialog);
    fixture.componentRef.setInput("state", dialogState);
    await fixture.whenStable();
    return { fixture, page: fixture.nativeElement as HTMLElement };
  }

  it("shows the screenshots by name and what is added for you", async () => {
    const { page } = await render(state);
    expect(page.querySelector(".screenshots__name")?.textContent).toBe("broken tree.png");
    const included = [...page.querySelectorAll(".included li")].map((item) => item.textContent);
    expect(included[1]).toBe("System: Windows-11");
    expect(included[2]).toContain("Log files");
  });

  it("passes on what was typed and the buttons pressed", async () => {
    const { fixture, page } = await render(state);
    const described = vi.fn();
    const plainEmail = vi.fn();
    const prepared = vi.fn();
    fixture.componentInstance.describe.subscribe(described);
    fixture.componentInstance.choosePlainEmail.subscribe(plainEmail);
    fixture.componentInstance.prepareReport.subscribe(prepared);
    const textarea = page.querySelector("textarea");
    if (!textarea) throw new Error("dialog has no description field");
    textarea.value = "It crashed";
    textarea.dispatchEvent(new Event("input"));
    page.querySelector<HTMLElement>(".write-plain-email")?.click();
    page.querySelector("form")?.dispatchEvent(new Event("submit", { cancelable: true }));
    expect(described).toHaveBeenCalledWith("It crashed");
    expect(plainEmail).toHaveBeenCalledOnce();
    expect(prepared).toHaveBeenCalledOnce();
  });

  it("once saved, names the file, warns when it is too big and offers where to write", async () => {
    const { fixture, page } = await render({
      ...state,
      step: "send",
      preparedReport: {
        fileName: "ReDAWnance-report.zip",
        sizeBytes: 30 * 1024 * 1024,
        isTooBigForEmail: true,
      },
    });
    const written = vi.fn();
    fixture.componentInstance.writeEmail.subscribe(written);
    expect(page.querySelector(".file-name")?.textContent).toBe("ReDAWnance-report.zip");
    expect(page.querySelector(".warning")).not.toBeNull();
    expect(page.textContent).toContain("reports@example.com");
    page.querySelector<HTMLElement>(".write-gmail")?.click();
    page.querySelector<HTMLElement>(".write-email-program")?.click();
    expect(written.mock.calls).toEqual([["gmail"], ["email-program"]]);
  });
});
