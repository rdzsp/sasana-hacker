import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import LanguageDetector from 'i18next-browser-languagedetector'

import enCommon from './locales/en/common.json'
import enSidebar from './locales/en/sidebar.json'
import enVulns from './locales/en/vulns.json'
import enTeklom from './locales/en/teklom.json'
import enUlasin from './locales/en/ulasin.json'
import enTwider from './locales/en/twider.json'
import enKlikin from './locales/en/klikin.json'
import enBinzet from './locales/en/binzet.json'
import enLokerin from './locales/en/lokerin.json'
import enPirentest from './locales/en/pirentest.json'
import enTravekola from './locales/en/travekola.json'
import enTiketin from './locales/en/tiketin.json'
import enMyRebuplik from './locales/en/myrebuplik.json'
import enXosial from './locales/en/xosial.json'
import enJodohin from './locales/en/jodohin.json'
import enEksis from './locales/en/eksis.json'

import idCommon from './locales/id/common.json'
import idSidebar from './locales/id/sidebar.json'
import idVulns from './locales/id/vulns.json'
import idTeklom from './locales/id/teklom.json'
import idUlasin from './locales/id/ulasin.json'
import idTwider from './locales/id/twider.json'
import idKlikin from './locales/id/klikin.json'
import idBinzet from './locales/id/binzet.json'
import idLokerin from './locales/id/lokerin.json'
import idPirentest from './locales/id/pirentest.json'
import idTravekola from './locales/id/travekola.json'
import idTiketin from './locales/id/tiketin.json'
import idMyRebuplik from './locales/id/myrebuplik.json'
import idXosial from './locales/id/xosial.json'
import idJodohin from './locales/id/jodohin.json'
import idEksis from './locales/id/eksis.json'

export const defaultNS = 'common'

export const resources = {
  en: {
    common: enCommon,
    sidebar: enSidebar,
    vulns: enVulns,
    teklom: enTeklom,
    ulasin: enUlasin,
    twider: enTwider,
    klikin: enKlikin,
    binzet: enBinzet,
    lokerin: enLokerin,
    pirentest: enPirentest,
    travekola: enTravekola,
    tiketin: enTiketin,
    myrebuplik: enMyRebuplik,
    xosial: enXosial,
    jodohin: enJodohin,
    eksis: enEksis,
  },
  id: {
    common: idCommon,
    sidebar: idSidebar,
    vulns: idVulns,
    teklom: idTeklom,
    ulasin: idUlasin,
    twider: idTwider,
    klikin: idKlikin,
    binzet: idBinzet,
    lokerin: idLokerin,
    pirentest: idPirentest,
    travekola: idTravekola,
    tiketin: idTiketin,
    myrebuplik: idMyRebuplik,
    xosial: idXosial,
    jodohin: idJodohin,
    eksis: idEksis,
  },
} as const

i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    resources,
    defaultNS,
    ns: [
      'common',
      'sidebar',
      'vulns',
      'teklom',
      'ulasin',
      'twider',
      'klikin',
      'binzet',
      'lokerin',
      'pirentest',
      'travekola',
      'tiketin',
      'myrebuplik',
      'xosial',
      'jodohin',
      'eksis',
    ],
    fallbackLng: 'en',
    supportedLngs: ['en', 'id'],
    interpolation: {
      escapeValue: false,
    },
    detection: {
      order: ['localStorage', 'navigator'],
      lookupLocalStorage: 'sasanahacker-lang',
      caches: ['localStorage'],
    },
  })

// The SQL Injection lab ("Risetama") is a separate, server-rendered Flask
// app (not part of this React tree), proxied under the same origin. It has
// no access to this app's i18next/localStorage state, so mirror the active
// language into a cookie (path=/) it can read on every request and render
// pre-translated HTML with, the same way every other (React) lab already
// reacts to this instance's language automatically.
i18n.on('languageChanged', (lng) => {
  document.cookie = `sasanahacker_lang=${lng}; path=/; max-age=31536000; samesite=lax`
})

export default i18n
