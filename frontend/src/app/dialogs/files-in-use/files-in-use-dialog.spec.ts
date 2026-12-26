import { TestBed } from "@angular/core/testing";

import { FilesInUseDialog } from "./files-in-use-dialog";

async function renderDialog(files: string[]): Promise<{
  page: HTMLElement;
  shown: ReturnType<typeof vi.fn>;
}> {
  const fixture = TestBed.createComponent(FilesInUseDialog);
  fixture.componentRef.setInput("files", files);
  fixture.componentRef.setInput("dawShortName", "Ableton");
  fixture.componentRef.setInput("fileManagerName", "Explorer");
  const shown = vi.fn();
  fixture.componentInstance.showFile.subscribe(shown);
  await fixture.whenStable();
  return { page: fixture.nativeElement as HTMLElement, shown };
}

describe("FilesInUseDialog", () => {
  it("lists each file in use with a way to show it in the file manager", async () => {
    const { page, shown } = await renderDialog([
      "Samples/Recorded/take 1.wav",
      "Samples/Processed/Consolidate/bass.wav",
    ]);
    expect(page.querySelector(".title")?.textContent).toBe("2 files in use");
    expect(page.textContent).toContain("Ableton holds these files open");
    const rows = [...page.querySelectorAll(".files li")];
    expect(rows.map((row) => row.querySelector(".file-path")?.textContent)).toEqual([
      "Samples/Recorded/take 1.wav",
      "Samples/Processed/Consolidate/bass.wav",
    ]);
    const showButtons = page.querySelectorAll<HTMLElement>(".show-file");
    expect(showButtons[1]?.textContent.trim()).toBe("Show in Explorer");
    showButtons[1]?.click();
    expect(shown).toHaveBeenCalledWith("Samples/Processed/Consolidate/bass.wav");
  });

  it("says every file can be read once the DAW let go of them all", async () => {
    const { page } = await renderDialog([]);
    expect(page.querySelector(".files")).toBeNull();
    expect(page.querySelector(".all-free")?.textContent).toContain("Every file can be read now");
  });
});
