import { UnusedAudioUtils } from "./unused-audio.utils";

describe("UnusedAudioUtils", () => {
  const files = [
    { path: "Samples/Processed/Consolidate/a.wav", sizeBytes: 10 },
    { path: "Samples/Processed/Consolidate/b.wav", sizeBytes: 5 },
    { path: "Samples/Recorded/take.wav", sizeBytes: 7 },
  ];

  it("groups files by folder with their total size", () => {
    expect(
      UnusedAudioUtils.byFolder(files).map((group) => [
        group.folder,
        group.files.length,
        group.sizeBytes,
      ]),
    ).toEqual([
      ["Samples/Processed/Consolidate", 2, 15],
      ["Samples/Recorded", 1, 7],
    ]);
  });

  it("leaves out the files of unticked folders", () => {
    expect(UnusedAudioUtils.chosenFiles(files, ["Samples/Processed/Consolidate"])).toEqual([
      files[2],
    ]);
  });
});
