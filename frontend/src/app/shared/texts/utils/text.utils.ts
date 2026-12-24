import type { PluralForms } from "../models/plural-forms";

/** Building texts from parts: the right plural form for a number, and lists of names. */
export class TextUtils {
  private static readonly NUMBER_PLACEHOLDER = "#";
  private static locale = "en";
  private static pluralRules = new Intl.PluralRules(TextUtils.locale);

  /** The language plural forms are chosen for; English until the app is translated. */
  static useLocale(locale: string): void {
    TextUtils.locale = locale;
    TextUtils.pluralRules = new Intl.PluralRules(locale);
  }

  /** 1 → "1 file", 3 → "3 files", by the language's plural rules. */
  static plural(count: number, forms: PluralForms): string {
    const form = forms[TextUtils.pluralRules.select(count)] ?? forms.other;
    return form.replaceAll(TextUtils.NUMBER_PLACEHOLDER, count.toLocaleString(TextUtils.locale));
  }
}
