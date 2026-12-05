import { en, type ShellStrings } from "./en/shell";
import { id } from "./id/shell";

export type Locale = "en" | "id";

export const strings: Record<Locale, ShellStrings> = { en, id };

/** Research content is never translated — only UI strings live here. */
export function translate(locale: Locale): ShellStrings {
  return strings[locale];
}
