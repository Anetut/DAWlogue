import type { GuideTexts } from "../models/guide-texts";
import { TextUtils } from "../utils/text.utils";

export const GUIDE_TEXTS_EN: GuideTexts = {
  searchLabel: "Search the guide",
  searchPlaceholder: "Search the guide…",
  clearSearch: "Clear the search",
  topicsLabel: "Topics",
  chooseTopic: "Topic",
  noResults: (query) => `No topic mentions "${query}".`,
  resultCount: (count) => TextUtils.plural(count, { one: "# topic", other: "# topics" }),
  previous: "Previous",
  next: "Next",
};
