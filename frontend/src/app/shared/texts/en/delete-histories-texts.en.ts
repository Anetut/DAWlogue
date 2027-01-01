import type { DeleteHistoriesTexts } from "../models/delete-histories-texts";
import { TextUtils } from "../utils/text.utils";

export const DELETE_HISTORIES_TEXTS_EN: DeleteHistoriesTexts = {
  title: "Delete histories",
  confirm: (count) =>
    TextUtils.plural(count, { one: "Delete # history", other: "Delete # histories" }),
  deleting: "Deleting…",
  whatGoes:
    "Every version of these projects, with its notes and audio previews, moves to the Recycle " +
    "Bin (the Trash on a Mac).",
  whatStays: "The project folders don't change: sets, samples and recordings stay.",
  sizeOf: (versions, size) => `${versions} · ${size}`,
  openHere: "Open now: it closes first",
  total: (size) => `Frees ${size} in all.`,
  noneCanGo: "None of these histories can be deleted now.",
  typeBefore: "Type",
  typeAfter: "to confirm",
  deleted: (count) =>
    TextUtils.plural(count, {
      one: "Deleted 1 history. It's in the Recycle Bin; the project folder didn't change.",
      other: "Deleted # histories. They're in the Recycle Bin; the project folders didn't change.",
    }),
  kept: (count, names) =>
    TextUtils.plural(count, {
      one: `1 history stayed: ${names}`,
      other: `# histories stayed: ${names}`,
    }),
  keptItem: (name, reason) => `${name} (${reason.replace(/\.$/, "")})`,
};
