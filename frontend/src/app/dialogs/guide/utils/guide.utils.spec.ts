import userGuide from "../../../../../../docs/USER_GUIDE.md";
import { GuideUtils } from "./guide.utils";

const GUIDE = `# The guide

For GitHub readers only.

## Getting started

### In short

Save your set in **Live**.

### Save a version

1. Click **Save version**.
2. Add a note.

## If something goes wrong

### Not enough space

ReDAWnance always leaves 1 GB free. See [Save a version](#save-a-version).
`;

describe("GuideUtils", () => {
  it("makes ## headings groups and ### headings topics, leaving out what comes before", () => {
    const groups = GuideUtils.groups(GUIDE);
    expect(groups.map((group) => group.title)).toEqual([
      "Getting started",
      "If something goes wrong",
    ]);
    expect(groups[0]?.topics.map((topic) => topic.title)).toEqual(["In short", "Save a version"]);
    const inShort = groups[0]?.topics[0];
    expect(inShort).toMatchObject({ slug: "in-short", group: "Getting started" });
    expect(inShort?.text).toBe("Save your set in Live.");
    expect(JSON.stringify(groups)).not.toContain("GitHub readers");
  });

  it("names topics as GitHub names heading anchors", () => {
    expect(GuideUtils.slug("Changes you haven't saved yet")).toBe("changes-you-havent-saved-yet");
    expect(GuideUtils.slug("Your song's past, from Live's backups")).toBe(
      "your-songs-past-from-lives-backups",
    );
    expect(GuideUtils.slug("A path that's too long")).toBe("a-path-thats-too-long");
  });

  it("finds topics with every word searched, titles first, with a line around the match", () => {
    const groups = GuideUtils.groups(GUIDE);
    const results = GuideUtils.search(groups, "save");
    expect(results.map((result) => result.topic.title)).toEqual([
      "Save a version",
      "In short",
      "Not enough space",
    ]);
    expect(results[1]?.snippet).toBe("Save your set in Live.");
    expect(GuideUtils.search(groups, "1 GB free")[0]?.topic.title).toBe("Not enough space");
    expect(GuideUtils.search(groups, "save gigabyte")).toEqual([]);
    expect(GuideUtils.search(groups, "   ")).toEqual([]);
  });

  it("cuts a long text to a short line around the first match", () => {
    const long = `## Group\n\n### Topic\n\n${"word ".repeat(40)}needle ${"after ".repeat(40)}`;
    const [result] = GuideUtils.search(GuideUtils.groups(long), "needle");
    expect(result?.snippet?.startsWith("…")).toBe(true);
    expect(result?.snippet?.endsWith("…")).toBe(true);
    expect(result?.snippet).toContain("needle");
    expect(result?.snippet?.length).toBeLessThan(150);
  });

  it("reads the real guide: basics first, every link pointing at a topic", () => {
    const groups = GuideUtils.groups(userGuide, "docs/");
    expect(groups[0]?.title).toBe("Getting started");
    const topics = groups.flatMap((group) => group.topics);
    expect(topics.map((topic) => topic.slug)).toContain("settings");
    expect(topics.some((topic) => topic.blocks.some((block) => block.kind === "image"))).toBe(true);
    const slugs = new Set(topics.map((topic) => topic.slug));
    const links = [...userGuide.matchAll(/\]\(#([^)]+)\)/g)].map((match) => match[1]);
    expect(links.length).toBeGreaterThan(0);
    expect(links.filter((link) => !slugs.has(link ?? ""))).toEqual([]);
    expect(new Set(slugs).size).toBe(topics.length); // no two topics share a name
  });
});
