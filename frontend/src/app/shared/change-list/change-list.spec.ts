import { TestBed } from "@angular/core/testing";

import { TestPayloads } from "../../testing/test-payloads";
import { ChangeList } from "./change-list";

describe("ChangeList", () => {
  it("shows the heading and every group with its lines", async () => {
    const fixture = TestBed.createComponent(ChangeList);
    fixture.componentRef.setInput("heading", "Changes since v1.0");
    fixture.componentRef.setInput("groups", [
      TestPayloads.changeGroup("song", "Song", ["Tempo 120 → 124 BPM"]),
      TestPayloads.changeGroup("files", "Samples and files", ["Files: 1 modified"]),
    ]);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    expect(page.querySelector(".field__label")?.textContent).toBe("Changes since v1.0");
    const titles = [...page.querySelectorAll(".group-title")].map((title) => title.textContent);
    expect(titles).toEqual(["Song", "Samples and files"]);
    const lines = [...page.querySelectorAll("li")].map((item) => item.textContent);
    expect(lines).toEqual(["Tempo 120 → 124 BPM", "Files: 1 modified"]);
  });
});
