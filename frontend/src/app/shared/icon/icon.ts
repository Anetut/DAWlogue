import { ChangeDetectionStrategy, Component, computed, input } from "@angular/core";

import type { IconName } from "./models/icon-name";

/**
 * An icon from public/icons/, 1em square, in the text colour around it: the SVG is a mask over
 * `currentColor`, so hover and accent colours apply as they do to text. Size it with font-size,
 * or width and height. Decorative: the button around it carries the label.
 */
@Component({
  selector: "app-icon",
  template: "",
  styleUrl: "./icon.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
  host: {
    "aria-hidden": "true",
    "[attr.data-icon]": "name()",
    "[style.--icon-url]": "url()",
  },
})
export class Icon {
  readonly name = input.required<IconName>();

  protected readonly url = computed(() => `url("icons/${this.name()}.svg")`);
}
