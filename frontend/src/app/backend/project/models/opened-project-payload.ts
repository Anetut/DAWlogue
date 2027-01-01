/**
 * A project whose set the DAW just opened: what Python's background thread sends with the
 * `redawnance-project-opened-in-daw` event. Mirrors OpenedProjectPayload in redawnance/api/payloads/project.py.
 */
export interface OpenedProjectPayload {
  folder: string;
  name: string;
  hasHistory: boolean; // ReDAWnance keeps versions of it already
  dawShortName: string; // the program that opened it: "Ableton"
}
