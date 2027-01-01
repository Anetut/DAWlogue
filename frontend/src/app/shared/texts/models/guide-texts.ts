/** Texts of the user guide's window (the guide itself is docs/USER_GUIDE.md). */
export interface GuideTexts {
  searchLabel: string;
  searchPlaceholder: string;
  clearSearch: string;
  topicsLabel: string; // the list of topics, for screen readers
  chooseTopic: string; // the topic picker in a narrow window
  noResults(query: string): string;
  resultCount(count: number): string;
  previous: string;
  next: string;
}
