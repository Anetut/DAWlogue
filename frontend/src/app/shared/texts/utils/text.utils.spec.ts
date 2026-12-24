import { Texts } from "../texts";
import { TextUtils } from "./text.utils";

describe("TextUtils", () => {
  afterEach(() => TextUtils.useLocale("en"));

  it("picks the plural form the language uses for the number", () => {
    const forms = { one: "# file", other: "# files" };
    expect([0, 1, 2].map((count) => TextUtils.plural(count, forms))).toEqual([
      "0 files",
      "1 file",
      "2 files",
    ]);
  });

  it("follows the chosen language's plural rules", () => {
    TextUtils.useLocale("pl"); // Polish: 2–4 take the "few" form
    const forms = { one: "# plik", few: "# pliki", many: "# plików", other: "# pliku" };
    expect([1, 3, 5].map((count) => TextUtils.plural(count, forms))).toEqual([
      "1 plik",
      "3 pliki",
      "5 plików",
    ]);
  });
});

describe("Texts", () => {
  it("builds the English texts with their values", () => {
    const { common, cleanupDialog } = Texts.current;
    expect(common.files(1)).toBe("1 file");
    expect(cleanupDialog.deleted("v1.1", 2, "3.0 MB")).toBe(
      "Deleted v1.1 and 2 later versions, freed 3.0 MB",
    );
  });
});
