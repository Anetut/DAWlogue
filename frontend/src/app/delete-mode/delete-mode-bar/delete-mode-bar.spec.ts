import { TestBed } from "@angular/core/testing";

import { DeleteModeBar } from "./delete-mode-bar";

async function renderBar(
  ticked: string | null,
  freedBytes: number | null,
): Promise<{ page: HTMLElement; deleteButton: HTMLButtonElement | null }> {
  const fixture = TestBed.createComponent(DeleteModeBar);
  fixture.componentRef.setInput("ticked", ticked);
  fixture.componentRef.setInput("freedBytes", freedBytes);
  await fixture.whenStable();
  const page = fixture.nativeElement as HTMLElement;
  return { page, deleteButton: page.querySelector<HTMLButtonElement>(".delete") };
}

describe("DeleteModeBar", () => {
  it("asks to tick something, and can't delete yet", async () => {
    const { page, deleteButton } = await renderBar(null, 0);
    expect(page.querySelector(".what")?.textContent.trim()).toBe(
      "Tick the versions and saves to delete",
    );
    expect(deleteButton?.disabled).toBe(true);
  });

  it("says what is ticked and the space it frees", async () => {
    const { page, deleteButton } = await renderBar("2 versions and 5 saves", 30 * 1024 * 1024);
    expect(page.querySelector(".summary")?.textContent).toBe("2 versions and 5 saves");
    expect(page.querySelector(".freed")?.textContent).toBe("· frees about 30 MB");
    expect(deleteButton?.disabled).toBe(false);
  });

  it("leaves the space out while it is worked out", async () => {
    const { page } = await renderBar("1 save", null);
    expect(page.querySelector(".freed")).toBeNull();
  });
});
