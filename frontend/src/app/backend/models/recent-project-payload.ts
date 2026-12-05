/** A recently opened project. Mirrors RecentProjectPayload in ableton_vcs/api/payloads.py. */
export interface RecentProjectPayload {
  name: string;
  folder: string;
  isOpen: boolean;
  isAvailable: boolean; // false when moved, renamed, deleted or on an unplugged drive
}
