/** A project folder a search found. Mirrors FoundProjectPayload in redawnance/api/payloads/project_search.py. */
export interface FoundProjectPayload {
  folder: string;
  name: string;
  hasHistory: boolean; // false: a folder with a DAW's set but no history yet
}
