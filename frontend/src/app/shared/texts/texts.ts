import { APP_TEXTS_EN } from "./en/app-texts.en";
import type { AppTexts } from "./models/app-texts";

/**
 * The texts the window builds in code, in the app's language: `Texts.current.header.cleanUp`.
 *
 * The wording lives in en/ (one file per area); models/ says what each area must contain, so a
 * translation that misses a text does not build. Dynamic texts are small functions whose
 * arguments name the values they show; plurals go through TextUtils.plural. To translate the app,
 * add a folder like en/ and choose it here at startup (with TextUtils.useLocale for plurals).
 * Texts Python writes (error messages) live in redawnance/texts/, built the same way.
 */
export class Texts {
  static readonly current: AppTexts = APP_TEXTS_EN;
}
