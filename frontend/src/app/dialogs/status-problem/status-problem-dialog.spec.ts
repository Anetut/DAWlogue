import { TestBed } from "@angular/core/testing";

import { StatusProblemDialog } from "./status-problem-dialog";

async function renderDialog(problem: string | null): Promise<{
  page: HTMLElement;
  shown: ReturnType<typeof vi.fn>;
}> {
  const fixture = TestBed.createComponent(StatusProblemDialog);
  fixture.componentRef.setInput("problem", problem);
  fixture.componentRef.setInput("dawShortName", "Ableton");
  fixture.componentRef.setInput("fileManagerName", "Explorer");
  const shown = vi.fn();
  fixture.componentInstance.showProjectFolder.subscribe(shown);
  await fixture.whenStable();
  return { page: fixture.nativeElement as HTMLElement, shown };
}

describe("StatusProblemDialog", () => {
  it("gives the reason, what it means, and the folder to fix it in", async () => {
    const { page, shown } = await renderDialog(
      "ReDAWnance can't read the folder 'Samples/Locked' in this project (Access is denied).",
    );
    expect(page.querySelector(".title")?.textContent).toBe(
      "ReDAWnance can't check this project right now",
    );
    expect(page.querySelector(".reason")?.textContent).toBe(
      "ReDAWnance can't read the folder 'Samples/Locked' in this project (Access is denied).",
    );
    expect(page.textContent).toContain(
      "Once ReDAWnance can read the project again, it keeps the latest save you made in Ableton.",
    );
    expect(page.textContent).toContain("once the cause is fixed, this goes away");
    expect(page.textContent).not.toContain("try again");
    const button = page.querySelector<HTMLElement>(".show-project-folder");
    expect(button?.textContent.trim()).toBe("Show the project in Explorer");
    button?.click();
    expect(shown).toHaveBeenCalledOnce();
  });

  it("says so once a check works again while it is open", async () => {
    const { page } = await renderDialog(null);
    expect(page.querySelector(".reason")).toBeNull();
    expect(page.querySelector(".title")?.textContent).toBe(
      "ReDAWnance can check this project again",
    );
    expect(page.querySelector(".solved")?.textContent).toContain(
      "shows where the project stands again",
    );
  });
});
