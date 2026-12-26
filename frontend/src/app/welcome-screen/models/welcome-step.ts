import type { IconName } from "../../shared/icon/models/icon-name";

/** A step of the first start's three, ready to show. */
export interface WelcomeStep {
  number: number;
  icon: IconName;
  title: string;
  description: string;
}
