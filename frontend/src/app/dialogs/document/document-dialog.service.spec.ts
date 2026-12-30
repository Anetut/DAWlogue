import { TestBed } from "@angular/core/testing";

import { DocumentDialogService } from "./document-dialog.service";

describe("DocumentDialogService", () => {
  it("leaves out a single file's own title, which the dialog already shows", () => {
    const service = TestBed.inject(DocumentDialogService);
    service.open({ title: "How to use ReDAWnance", markdownFiles: ["# User guide\n\nHello."] });
    expect(service.state()?.title).toBe("How to use ReDAWnance");
    expect(service.state()?.blocks.map((block) => block.kind)).toEqual(["paragraph"]);
  });

  it("keeps each title when it shows several files, so they stay apart", () => {
    const service = TestBed.inject(DocumentDialogService);
    service.open({
      title: "License and privacy",
      markdownFiles: ["# License\n\nA.", "# Privacy\n\nB."],
    });
    expect(service.state()?.blocks.map((block) => block.kind)).toEqual([
      "heading",
      "paragraph",
      "heading",
      "paragraph",
    ]);
    service.close();
    expect(service.state()).toBeNull();
  });
});
