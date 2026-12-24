/** Texts of the details panel and the tree's cards: a version's facts, preview and changes. */
export interface DetailsTexts {
  // The facts listed under "Project".
  tempoTerm: string;
  tempo(bpm: number): string;
  tracksTerm: string;
  filesTerm: string;
  files(fileCount: string, totalSize: string): string;
  setTerm: string;
  outsideTerm: string;
  outside(sampleCount: string): string;
  savedWithTerm: string;
  // The preview's ⋮ menu.
  replacePreview: string;
  downloadPreview: string;
  removePreview: string;
  // A card's short summary of what changed.
  tracksChanged(count: number): string;
  trackChangedFallback: string; // a track whose change has no line of its own
}
