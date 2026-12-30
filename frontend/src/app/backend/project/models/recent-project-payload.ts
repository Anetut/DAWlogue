/** A recently opened project. Mirrors RecentProjectPayload in redawnance/api/payloads.py. */
export interface RecentProjectPayload {
  name: string;
  folder: string;
  isOpen: boolean;
  isAvailable: boolean; // false when moved, renamed, deleted or on an unplugged drive
}
