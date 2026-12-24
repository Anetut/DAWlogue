/**
 * A text in each plural form a language needs, with # where the number goes:
 * { one: "# file", other: "# files" }. English needs only these two; other languages add the forms
 * Intl.PluralRules names for them (few, many…), and TextUtils.plural picks the right one.
 */
export interface PluralForms {
  one: string;
  other: string;
  zero?: string;
  two?: string;
  few?: string;
  many?: string;
}
