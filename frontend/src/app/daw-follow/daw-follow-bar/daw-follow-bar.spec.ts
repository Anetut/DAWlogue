import { TestBed } from "@angular/core/testing";

import type { OpenedProjectPayload } from "../../backend/project/models/opened-project-payload";
import { DawFollowBar } from "./daw-follow-bar";

async function renderBar(opened: OpenedProjectPayload): Promise<{
  page: HTMLElement;
  accepted: ReturnType<typeof vi.fn>;
  dismissed: ReturnType<typeof vi.fn>;
}> {
  const fixture = TestBed.createComponent(DawFollowBar);
  fixture.componentRef.setInput("opened", opened);
  const accepted = vi.fn();
  const dismissed = vi.fn();
  fixture.componentInstance.accepted.subscribe(accepted);
  fixture.componentInstance.dismissed.subscribe(dismissed);
  await fixture.whenStable();
  return { page: fixture.nativeElement as HTMLElement, accepted, dismissed };
}

describe("DawFollowBar", () => {
  const beat: OpenedProjectPayload = {
    folder: "D:/Music/Beat Project",
    name: "Beat Project",
    hasHistory: true,
    dawShortName: "Ableton",
  };

  it("names the song the DAW opened and offers to switch, or to stay", async () => {
    const { page, accepted, dismissed } = await renderBar(beat);
    expect(page.querySelector(".message")?.textContent.trim()).toBe("Ableton opened Beat Project.");
    page.querySelector<HTMLElement>(".accept")?.click();
    page.querySelector<HTMLElement>(".dismiss")?.click();
    expect(accepted).toHaveBeenCalledOnce();
    expect(dismissed).toHaveBeenCalledOnce();
  });

  it("offers to start the history of a song ReDAWnance doesn't keep yet", async () => {
    const { page } = await renderBar({ ...beat, hasHistory: false });
    expect(page.querySelector(".detail")?.textContent).toBe(
      "ReDAWnance doesn't keep versions of it yet.",
    );
    expect(page.querySelector(".accept")?.textContent.trim()).toBe("Start its history");
  });
});
