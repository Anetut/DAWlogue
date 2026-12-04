/** An earlier version the project folder is back at. Mirrors MatchingVersionPayload in payloads.py. */
export interface MatchingVersionPayload {
  label: string;
  isExact: boolean; // true: identical files; false: only the music matches
}
