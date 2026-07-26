export type VulnCategorySlug =
  | 'client-side'
  | 'injection-attacks'
  | 'file-server-side'
  | 'auth-access-control'
  | 'modern-web-exploitation'

export interface VulnCategory {
  slug: VulnCategorySlug
  i18nKey: string
}

export interface VulnEntry {
  slug: string
  category: VulnCategorySlug
  i18nKey: string
  hasLab: boolean
  labRoute?: string
  /** True for labs that are a separate, non-SPA application (e.g. a
   * server-rendered monolith proxied under /labs/...) — GoToLabButton does
   * a real full-page navigation instead of an in-app route change. */
  external?: boolean
  /** Route to the patched twin of this lab (same app, vulnerability
   * fixed), shown as a second, blue "Go to the safe lab" button. */
  safeLabRoute?: string
  /** Name of the primary lab's app (e.g. "Teklom"). Only shown when
   * extraLabs is set, to distinguish it from the other vulnerable labs. */
  labName?: string
  /** Additional vulnerable labs demonstrating the same vulnerability
   * through a different app/mechanism (e.g. stored vs. reflected),
   * rendered as extra "Go to the <name> lab" buttons alongside the
   * primary one. */
  extraLabs?: { name: string; route: string }[]
}

export const categories: VulnCategory[] = [
  { slug: 'client-side', i18nKey: 'clientSide' },
  { slug: 'injection-attacks', i18nKey: 'injectionAttacks' },
  { slug: 'file-server-side', i18nKey: 'fileServerSide' },
  { slug: 'auth-access-control', i18nKey: 'authAccessControl' },
  { slug: 'modern-web-exploitation', i18nKey: 'modernWebExploitation' },
]

export const vulnerabilities: VulnEntry[] = [
  {
    slug: 'html-injection',
    category: 'client-side',
    i18nKey: 'htmlInjection',
    hasLab: true,
    labRoute: '/labs/html-injection/teklom',
    safeLabRoute: '/labs-safe/html-injection/teklom',
    labName: 'Teklom',
    extraLabs: [{ name: 'Ulasin', route: '/labs/html-injection/ulasin/login' }],
  },
  {
    slug: 'open-redirect',
    category: 'client-side',
    i18nKey: 'openRedirect',
    hasLab: true,
    labRoute: '/labs/open-redirect/twider/login?next=/labs/open-redirect/twider/home',
    safeLabRoute: '/labs-safe/open-redirect/twider/login?next=/labs-safe/open-redirect/twider/home',
    labName: 'Twider',
    extraLabs: [{ name: 'Klikin', route: '/labs/open-redirect/klikin' }],
  },
  {
    slug: 'reflected-xss',
    category: 'client-side',
    i18nKey: 'reflectedXss',
    hasLab: true,
    labRoute: '/labs/reflected-xss/binzet/login',
    safeLabRoute: '/labs-safe/reflected-xss/binzet/login',
    labName: 'Binzet',
  },
  {
    slug: 'stored-xss',
    category: 'client-side',
    i18nKey: 'storedXss',
    hasLab: true,
    labRoute: '/labs/stored-xss/pirentest/login',
    safeLabRoute: '/labs-safe/stored-xss/pirentest/login',
    labName: 'Pirentest',
    extraLabs: [{ name: 'Sematin', route: '/labs/stored-xss/sematin/login' }],
  },
  {
    slug: 'dom-xss',
    category: 'client-side',
    i18nKey: 'domXss',
    hasLab: true,
    labRoute: '/labs/dom-xss/travekola',
    safeLabRoute: '/labs-safe/dom-xss/travekola',
  },
  {
    slug: 'blind-xss',
    category: 'client-side',
    i18nKey: 'blindXss',
    hasLab: true,
    labRoute: '/labs/blind-xss/tiketin/login',
    safeLabRoute: '/labs-safe/blind-xss/tiketin/login',
  },
  {
    slug: 'csp-playground',
    category: 'client-side',
    i18nKey: 'cspPlayground',
    hasLab: true,
    labRoute: '/labs/csp-playground/myrebuplik',
  },
  {
    slug: 'csrf',
    category: 'client-side',
    i18nKey: 'csrf',
    hasLab: true,
    labRoute: '/labs/csrf/xosial/login',
    safeLabRoute: '/labs-safe/csrf/xosial/login',
    labName: 'Xosial',
    extraLabs: [{ name: 'Jodohin', route: '/labs/csrf/jodohin/login' }],
  },
  {
    slug: 'sql-injection',
    category: 'injection-attacks',
    i18nKey: 'sqlInjection',
    hasLab: true,
    labRoute: '/labs/sql-injection/risetama/',
    external: true,
    safeLabRoute: '/labs-safe/sql-injection/risetama/',
  },
  {
    slug: 'blind-sql-injection',
    category: 'injection-attacks',
    i18nKey: 'blindSqlInjection',
    hasLab: true,
    labRoute: '/labs/blind-sql-injection/advokatama/',
    external: true,
    safeLabRoute: '/labs-safe/blind-sql-injection/advokatama/',
  },
  {
    slug: 'ssti',
    category: 'injection-attacks',
    i18nKey: 'ssti',
    hasLab: true,
    labRoute: '/labs/ssti/eksis/login',
    safeLabRoute: '/labs-safe/ssti/eksis/login',
  },
  {
    slug: 'command-injection',
    category: 'injection-attacks',
    i18nKey: 'commandInjection',
    hasLab: true,
    labRoute: '/labs/command-injection/konekta/',
    external: true,
    safeLabRoute: '/labs-safe/command-injection/konekta/',
  },
  {
    slug: 'ssrf',
    category: 'injection-attacks',
    i18nKey: 'ssrf',
    hasLab: true,
    labRoute: '/labs/ssrf/alurin/',
    external: true,
    safeLabRoute: '/labs-safe/ssrf/alurin/',
  },
  {
    slug: 'file-upload',
    category: 'file-server-side',
    i18nKey: 'fileUpload',
    hasLab: true,
    labRoute: '/labs/file-upload/fotoin/',
    external: true,
    safeLabRoute: '/labs-safe/file-upload/verifin/',
    labName: 'Fotoin',
    extraLabs: [
      { name: 'Simpanin', route: '/labs/file-upload/simpanin/' },
      { name: 'Karirin', route: '/labs/file-upload/karirin/' },
      { name: 'Pajangin', route: '/labs/file-upload/pajangin/' },
      { name: 'Verifin', route: '/labs/file-upload/verifin/' },
    ],
  },
  {
    slug: 'path-traversal',
    category: 'file-server-side',
    i18nKey: 'pathTraversal',
    hasLab: true,
    labRoute: '/labs/path-traversal/notain/',
    safeLabRoute: '/labs-safe/path-traversal/notain/',
    external: true,
    labName: 'Notain',
    extraLabs: [{ name: 'Sertifikatin', route: '/labs/path-traversal/sertifikatin/' }],
  },
  {
    slug: 'lfi',
    category: 'file-server-side',
    i18nKey: 'lfi',
    hasLab: true,
    labRoute: '/labs/lfi/bacain/',
    safeLabRoute: '/labs-safe/lfi/bacain/',
    external: true,
    labName: 'Bacain',
    extraLabs: [
      { name: 'Majalahin', route: '/labs/lfi/majalahin/' },
      { name: 'Catatin', route: '/labs/lfi/catatin/' },
    ],
  },
  {
    slug: 'rfi',
    category: 'file-server-side',
    i18nKey: 'rfi',
    hasLab: true,
    labRoute: '/labs/rfi/temain/',
    safeLabRoute: '/labs-safe/rfi/temain/',
    external: true,
    labName: 'Temain',
  },
  {
    slug: 'bruteforce',
    category: 'auth-access-control',
    i18nKey: 'bruteforce',
    hasLab: true,
    labRoute: '/labs/bruteforce/kelolain/login',
    external: true,
    labName: 'Kelolain',
    extraLabs: [
      { name: 'Amanin', route: '/labs/bruteforce/amanin/login' },
      { name: 'Waspadain', route: '/labs/bruteforce/waspadain/login' },
      { name: 'Transferin', route: '/labs/bruteforce/transferin/login' },
    ],
  },
  {
    slug: 'idor',
    category: 'auth-access-control',
    i18nKey: 'idor',
    hasLab: true,
    labRoute: '/labs/idor/tagihin/login',
    external: true,
    labName: 'Tagihin',
    extraLabs: [
      { name: 'Alamatin', route: '/labs/idor/alamatin/login' },
      { name: 'Ubahin', route: '/labs/idor/ubahin/login' },
      { name: 'Aturin', route: '/labs/idor/aturin/login' },
      { name: 'Iklanin', route: '/labs/idor/iklanin/login' },
      { name: 'Bantuin', route: '/labs/idor/bantuin/login' },
    ],
  },
  {
    slug: 'privilege-escalation',
    category: 'auth-access-control',
    i18nKey: 'privilegeEscalation',
    hasLab: true,
    labRoute: '/labs/privilege-escalation/naikin/login',
    external: true,
    labName: 'Naikin',
    extraLabs: [
      { name: 'Lokerin', route: '/labs/privilege-escalation/lokerin/login' },
      { name: 'Pasangin', route: '/labs/privilege-escalation/pasangin/login' },
    ],
  },
  {
    slug: 'business-logic-flaws',
    category: 'auth-access-control',
    i18nKey: 'businessLogicFlaws',
    hasLab: true,
    labRoute: '/labs/business-logic-flaws/belanjain/login',
    external: true,
    labName: 'Belanjain',
    extraLabs: [
      { name: 'Bagiin', route: '/labs/business-logic-flaws/bagiin/login' },
      { name: 'Masukin', route: '/labs/business-logic-flaws/masukin/login' },
      { name: 'Langganin', route: '/labs/business-logic-flaws/langganin/login' },
    ],
  },
  {
    slug: 'jwt',
    category: 'auth-access-control',
    i18nKey: 'jwt',
    hasLab: true,
    labRoute: '/labs/jwt/aksesin/',
    external: true,
    labName: 'Aksesin',
  },
  {
    slug: 'host-header-injection',
    category: 'modern-web-exploitation',
    i18nKey: 'hostHeaderInjection',
    hasLab: true,
    labRoute: '/labs/host-header-injection/pulihin/login',
    external: true,
    labName: 'Pulihin',
  },
  {
    slug: 'race-condition',
    category: 'modern-web-exploitation',
    i18nKey: 'raceCondition',
    hasLab: true,
    labRoute: '/labs/race-condition/tarikin/login',
    external: true,
    labName: 'Tarikin',
    extraLabs: [
      { name: 'Cobain', route: '/labs/race-condition/cobain/login' },
      { name: 'Ikutin', route: '/labs/race-condition/ikutin/login' },
    ],
  },
  {
    slug: 'web-cache-poisoning',
    category: 'modern-web-exploitation',
    i18nKey: 'webCachePoisoning',
    hasLab: true,
    labRoute: '/labs/web-cache-poisoning/ngobrolin/login',
    external: true,
    labName: 'Ngobrolin',
    extraLabs: [{ name: 'Kabarin', route: '/labs/web-cache-poisoning/kabarin/' }],
  },
  {
    slug: 'web-cache-deception',
    category: 'modern-web-exploitation',
    i18nKey: 'webCacheDeception',
    hasLab: true,
    labRoute: '/labs/web-cache-deception/datain/login',
    external: true,
    labName: 'Datain',
  },
  {
    slug: 'graphql',
    category: 'modern-web-exploitation',
    i18nKey: 'graphql',
    hasLab: true,
    labRoute: '/labs/graphql/slipin/login',
    external: true,
    labName: 'Slipin',
  },
  {
    slug: 'ai-agentic-application',
    category: 'modern-web-exploitation',
    i18nKey: 'aiAgenticApplication',
    hasLab: true,
    labRoute: '/labs/ai-agentic-application/bayarin/',
    external: true,
    labName: 'Bayarin',
    extraLabs: [
      { name: 'Lacakin', route: '/labs/ai-agentic-application/lacakin/' },
      { name: 'Gantiin', route: '/labs/ai-agentic-application/gantiin/' },
      { name: 'Colekin', route: '/labs/ai-agentic-application/colekin/' },
    ],
  },
]

export function getVulnerabilitiesByCategory(category: VulnCategorySlug): VulnEntry[] {
  return vulnerabilities.filter((v) => v.category === category)
}

export function getVulnerability(category: VulnCategorySlug, slug: string): VulnEntry | undefined {
  return vulnerabilities.find((v) => v.category === category && v.slug === slug)
}
