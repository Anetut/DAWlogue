import type { CommonTexts } from "../models/common-texts";
import { TextUtils } from "../utils/text.utils";

export const COMMON_TEXTS_EN: CommonTexts = {
  justNow: "just now",
  minutesAgo: (minutes) => `${minutes} min ago`,
  hoursAgo: (hours) => `${hours} h ago`,
  yesterday: "yesterday",
  daysAgo: (days) => TextUtils.plural(days, { one: "# day ago", other: "# days ago" }),
  files: (count) => TextUtils.plural(count, { one: "# file", other: "# files" }),
  samples: (count) => TextUtils.plural(count, { one: "# sample", other: "# samples" }),
  versions: (count) => TextUtils.plural(count, { one: "# version", other: "# versions" }),
  ok: "OK",
  close: "Close",
  cancel: "Cancel",
  clickToClose: "Click to close",
};
