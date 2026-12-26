import i18n, { type Resource } from "i18next";
import { initReactI18next } from "react-i18next";

import * as textbooks from "@/features/school-learning/textbooks/messages";
import * as assignments from "@/features/school-learning/assignments/messages";
import * as family from "@/features/school-learning/parent/messages";
import enApp from "@/locales/en/app.json";
import { normalizeLanguage, type AppLanguage } from "./languages";

export { APP_LANGUAGES, isAppLanguage, normalizeLanguage } from "./languages";
export type { AppLanguage } from "./languages";

let _initialized = false;

export function initI18n(language?: unknown) {
  if (_initialized) return i18n;

  const resources: Resource = {
    en: {
      app: enApp,
      "school-family": family.en,
      "school-assignments": assignments.en,
      "school-textbooks": textbooks.en,
      school: {
        title: "School Learning",
        today: "Today",
        empty: "You have no assignments yet.",
        language: "Suomi",
        loading: "Loading…",
        unavailable: "School Learning is unavailable.",
      },
    },
    fi: {
      "school-family": family.fi,
      "school-assignments": assignments.fi,
      "school-textbooks": textbooks.fi,
      school: {
        title: "Koulutehtävät",
        today: "Tänään",
        empty: "Sinulla ei ole vielä tehtäviä.",
        language: "English",
        loading: "Ladataan…",
        unavailable: "Koulutehtävät eivät ole käytettävissä.",
      },
    },
  };

  i18n.use(initReactI18next).init({
    resources,
    lng: normalizeLanguage(language),
    fallbackLng: "en",
    // The school namespace supports Finnish without changing the workspace locale.
    // We intentionally keep keySeparator disabled so keys like "Generating..." remain valid.
    // nsSeparator too: keys like "Query:" or "http://localhost:8080" would otherwise split as ns:key.
    defaultNS: "app",
    ns: ["app"],
    keySeparator: false,
    nsSeparator: false,
    interpolation: {
      escapeValue: false,
    },
    returnEmptyString: false,
    returnNull: false,
  });

  _initialized = true;
  return i18n;
}

export async function ensureLanguage(language: AppLanguage) {
  if (i18n.hasResourceBundle(language, "app")) return;

  if (language === "zh") {
    const zhApp = (await import("@/locales/zh/app.json")).default;
    i18n.addResourceBundle("zh", "app", zhApp, true, true);
  }

  if (language === "zh-tw") {
    const zhTwApp = (await import("@/locales/zh-tw/app.json")).default;
    i18n.addResourceBundle("zh-tw", "app", zhTwApp, true, true);
  }

  if (language === "fr") {
    const frApp = (await import("@/locales/fr/app.json")).default;
    i18n.addResourceBundle("fr", "app", frApp, true, true);
  }

  if (language === "de") {
    const deApp = (await import("@/locales/de/app.json")).default;
    i18n.addResourceBundle("de", "app", deApp, true, true);
  }

  if (language === "uk") {
    const ukApp = (await import("@/locales/uk/app.json")).default;
    i18n.addResourceBundle("uk", "app", ukApp, true, true);
  }

  if (language === "pl") {
    const plApp = (await import("@/locales/pl/app.json")).default;
    i18n.addResourceBundle("pl", "app", plApp, true, true);
  }

  if (language === "pt") {
    const ptApp = (await import("@/locales/pt/app.json")).default;
    i18n.addResourceBundle("pt", "app", ptApp, true, true);
  }

  if (language === "vi") {
    const viApp = (await import("@/locales/vi/app.json")).default;
    i18n.addResourceBundle("vi", "app", viApp, true, true);
  }

  if (language === "ja") {
    const jaApp = (await import("@/locales/ja/app.json")).default;
    i18n.addResourceBundle("ja", "app", jaApp, true, true);
  }
  if (language === "tr") {
    const trApp = (await import("@/locales/tr/app.json")).default;
    i18n.addResourceBundle("tr", "app", trApp, true, true);
  }
  if (language === "ko") {
    const koApp = (await import("@/locales/ko/app.json")).default;
    i18n.addResourceBundle("ko", "app", koApp, true, true);
  }
  if (language === "it") {
    const itApp = (await import("@/locales/it/app.json")).default;
    i18n.addResourceBundle("it", "app", itApp, true, true);
  }
  if (language === "hu") {
    const huApp = (await import("@/locales/hu/app.json")).default;
    i18n.addResourceBundle("hu", "app", huApp, true, true);
  }

}
