import { TestBed } from "@angular/core/testing";

import type { ExternalSamplePayload } from "../../backend/project/models/external-sample-payload";
import { ExternalSamplesDialog } from "./external-samples-dialog";

async function renderDialog(samples: ExternalSamplePayload[]): Promise<HTMLElement> {
  const fixture = TestBed.createComponent(ExternalSamplesDialog);
  fixture.componentRef.setInput("samples", samples);
  await fixture.whenStable();
  return fixture.nativeElement as HTMLElement;
}

describe("ExternalSamplesDialog", () => {
  it("lists the samples and how to collect them", async () => {
    const page = await renderDialog([
      { path: "D:/Samples/snare.wav", isMissing: false },
      { path: "D:/Gone/hat.wav", isMissing: true },
    ]);
    expect(page.querySelector(".title")?.textContent).toBe("2 samples outside the project");
    expect(page.querySelectorAll(".samples li")).toHaveLength(2);
    expect(page.querySelector(".samples__missing")?.textContent).toContain("D:/Gone/hat.wav");
    expect(page.querySelector(".warning")?.textContent).toContain("1 of them is already missing");
    expect(page.querySelector(".steps")?.textContent).toContain("Collect All and Save");
    const buttons = [...page.querySelectorAll("button")].map((button) =>
      button.getAttribute("aria-label"),
    );
    expect(buttons).toEqual(["Close"]); // only the close button: nothing to confirm
  });

  it("has no missing warning when every file is still there", async () => {
    const page = await renderDialog([{ path: "D:/Samples/snare.wav", isMissing: false }]);
    expect(page.querySelector(".warning")).toBeNull();
  });
});
