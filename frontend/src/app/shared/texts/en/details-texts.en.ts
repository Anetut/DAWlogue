import type { DetailsTexts } from "../models/details-texts";
import { TextUtils } from "../utils/text.utils";

export const DETAILS_TEXTS_EN: DetailsTexts = {
  tempoTerm: "Tempo",
  tempo: (bpm) => `${bpm} BPM`,
  tracksTerm: "Tracks",
  filesTerm: "Files",
  files: (fileCount, totalSize) => `${fileCount}, ${totalSize}`,
  setTerm: "Set",
  outsideTerm: "Outside the project",
  outside: (sampleCount) => `${sampleCount}, not in the snapshot`,
  savedWithTerm: "Saved with",
  replacePreview: "Replace audio file…",
  downloadPreview: "Download preview…",
  removePreview: "Remove preview…",
  tracksChanged: (count) =>
    TextUtils.plural(count, { one: "# track changed", other: "# tracks changed" }),
  trackChangedFallback: "changed",
};
