import { TestBed } from "@angular/core/testing";

import { GuideDialogService } from "./guide-dialog.service";

describe("GuideDialogService", () => {
  let guide: GuideDialogService;

  beforeEach(() => {
    guide = TestBed.inject(GuideDialogService);
  });

  it("opens on the first topic of Getting started", () => {
    guide.open();
    expect(guide.isOpen()).toBe(true);
    expect(guide.topic()?.group).toBe("Getting started");
    expect(guide.previous()).toBeNull();
    expect(guide.next()).not.toBeNull();
  });

  it("shows a topic by its name or by a link to it, and ignores a link to nowhere", () => {
    guide.show("settings");
    expect(guide.topic()?.title).toBe("Settings");
    guide.show("#branches");
    expect(guide.topic()?.title).toBe("Branches");
    guide.show("#no-such-topic");
    expect(guide.topic()?.title).toBe("Branches");
  });

  it("goes through the topics in order, across groups", () => {
    const firstOfSecondGroup = guide.groups[1]?.topics[0];
    const lastOfFirstGroup = guide.groups[0]?.topics.at(-1);
    guide.show(lastOfFirstGroup?.slug ?? "");
    expect(guide.next()?.slug).toBe(firstOfSecondGroup?.slug);
    guide.show(firstOfSecondGroup?.slug ?? "");
    expect(guide.previous()?.slug).toBe(lastOfFirstGroup?.slug);
  });

  it("opens again on the topic read last, with the search cleared", () => {
    guide.open();
    guide.show("settings");
    guide.search("tray");
    guide.close();
    guide.open();
    expect(guide.topic()?.title).toBe("Settings");
    expect(guide.query()).toBe("");
  });

  it("searches the guide's topics", () => {
    guide.search("recycle bin");
    expect(guide.results().length).toBeGreaterThan(0);
    expect(guide.results().every((result) => result.snippet !== null || result.topic.title)).toBe(
      true,
    );
  });
});
