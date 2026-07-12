import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import MainLayout from './layouts/MainLayout'
import Home from './pages/Home'
import VulnerabilityPage from './pages/vulnerabilities/VulnerabilityPage'
import TeklomLayout from './labs/html-injection/teklom/TeklomLayout'
import TeklomHome from './labs/html-injection/teklom/pages/Home'
import TeklomAbout from './labs/html-injection/teklom/pages/About'
import TeklomNews from './labs/html-injection/teklom/pages/News'
import TeklomNewsDetail from './labs/html-injection/teklom/pages/NewsDetail'
import TeklomSearch from './labs/html-injection/teklom/pages/Search'
import TeklomSearchSafe from './labs/html-injection/teklom/pages/SearchSafe'
import TeklomContact from './labs/html-injection/teklom/pages/Contact'
import UlasinLayout from './labs/html-injection/ulasin/UlasinLayout'
import UlasinProtected from './labs/html-injection/ulasin/UlasinProtected'
import UlasinLogin from './labs/html-injection/ulasin/pages/Login'
import UlasinHome from './labs/html-injection/ulasin/pages/Home'
import UlasinProductDetail from './labs/html-injection/ulasin/pages/ProductDetail'
import TwiderLayout from './labs/open-redirect/twider/TwiderLayout'
import TwiderLogin from './labs/open-redirect/twider/pages/Login'
import TwiderLoginSafe from './labs/open-redirect/twider/pages/LoginSafe'
import TwiderHome from './labs/open-redirect/twider/pages/Home'
import KlikinLayout from './labs/open-redirect/klikin/KlikinLayout'
import KlikinHome from './labs/open-redirect/klikin/pages/Home'
import KlikinSafeRedirect from './labs/open-redirect/klikin/pages/SafeRedirect'
import BinzetLayout from './labs/reflected-xss/binzet/BinzetLayout'
import BinzetProtected from './labs/reflected-xss/binzet/BinzetProtected'
import BinzetLogin from './labs/reflected-xss/binzet/pages/Login'
import BinzetHome from './labs/reflected-xss/binzet/pages/Home'
import BinzetNews from './labs/reflected-xss/binzet/pages/News'
import BinzetNewsDetail from './labs/reflected-xss/binzet/pages/NewsDetail'
import BinzetSearch from './labs/reflected-xss/binzet/pages/Search'
import BinzetSearchSafe from './labs/reflected-xss/binzet/pages/SearchSafe'
import BinzetProfile from './labs/reflected-xss/binzet/pages/Profile'
import PirentestLayout from './labs/stored-xss/pirentest/PirentestLayout'
import PirentestProtected from './labs/stored-xss/pirentest/PirentestProtected'
import PirentestLogin from './labs/stored-xss/pirentest/pages/Login'
import PirentestFeed from './labs/stored-xss/pirentest/pages/Feed'
import PirentestPinDetail from './labs/stored-xss/pirentest/pages/PinDetail'
import PirentestPinDetailSafe from './labs/stored-xss/pirentest/pages/PinDetailSafe'
import SematinLayout from './labs/stored-xss/sematin/SematinLayout'
import SematinProtected from './labs/stored-xss/sematin/SematinProtected'
import SematinLogin from './labs/stored-xss/sematin/pages/Login'
import SematinFeed from './labs/stored-xss/sematin/pages/Feed'
import SematinPinDetail from './labs/stored-xss/sematin/pages/PinDetail'
import SematinProfile from './labs/stored-xss/sematin/pages/Profile'
import TravekolaLayout from './labs/dom-xss/travekola/TravekolaLayout'
import TravekolaDashboard from './labs/dom-xss/travekola/pages/Dashboard'
import TravekolaTripDetail from './labs/dom-xss/travekola/pages/TripDetail'
import TravekolaTripDetailSafe from './labs/dom-xss/travekola/pages/TripDetailSafe'
import TiketinLayout from './labs/blind-xss/tiketin/TiketinLayout'
import TiketinLogin from './labs/blind-xss/tiketin/pages/Login'
import CustomerLayout from './labs/blind-xss/tiketin/customer/CustomerLayout'
import CustomerTicketList from './labs/blind-xss/tiketin/customer/pages/TicketList'
import CustomerTicketDetail from './labs/blind-xss/tiketin/customer/pages/TicketDetail'
import AdminLayout from './labs/blind-xss/tiketin/admin/AdminLayout'
import AdminDashboard from './labs/blind-xss/tiketin/admin/pages/Dashboard'
import AdminTicketList from './labs/blind-xss/tiketin/admin/pages/TicketList'
import AdminTicketDetail from './labs/blind-xss/tiketin/admin/pages/TicketDetail'
import AdminTicketDetailSafe from './labs/blind-xss/tiketin/admin/pages/TicketDetailSafe'
import MyRebuplikLayout from './labs/csp-playground/myrebuplik/MyRebuplikLayout'
import MyRebuplikHome from './labs/csp-playground/myrebuplik/pages/Home'
import MyRebuplikAbout from './labs/csp-playground/myrebuplik/pages/About'
import MyRebuplikSearch from './labs/csp-playground/myrebuplik/pages/Search'
import MyRebuplikContact from './labs/csp-playground/myrebuplik/pages/Contact'
import XosialLayout from './labs/csrf/xosial/XosialLayout'
import XosialProtected from './labs/csrf/xosial/XosialProtected'
import XosialLogin from './labs/csrf/xosial/pages/Login'
import XosialHome from './labs/csrf/xosial/pages/Home'
import XosialProfile from './labs/csrf/xosial/pages/Profile'
import XosialSafeLayout from './labs/csrf/xosial-safe/XosialSafeLayout'
import XosialSafeProtected from './labs/csrf/xosial-safe/XosialSafeProtected'
import XosialSafeLogin from './labs/csrf/xosial-safe/pages/Login'
import XosialSafeHome from './labs/csrf/xosial-safe/pages/Home'
import XosialSafeProfile from './labs/csrf/xosial-safe/pages/Profile'
import JodohinLayout from './labs/csrf/jodohin/JodohinLayout'
import JodohinProtected from './labs/csrf/jodohin/JodohinProtected'
import JodohinLogin from './labs/csrf/jodohin/pages/Login'
import JodohinHome from './labs/csrf/jodohin/pages/Home'
import EksisLayout from './labs/ssti/eksis/EksisLayout'
import EksisProtected from './labs/ssti/eksis/EksisProtected'
import EksisLogin from './labs/ssti/eksis/pages/Login'
import EksisHome from './labs/ssti/eksis/pages/Home'
import EksisProfile from './labs/ssti/eksis/pages/Profile'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<MainLayout />}>
          <Route path="/" element={<Home />} />
          <Route path="/vulnerabilities/:category/:slug" element={<VulnerabilityPage />} />
        </Route>

        <Route path="/labs/html-injection/teklom" element={<TeklomLayout />}>
          <Route index element={<TeklomHome />} />
          <Route path="about" element={<TeklomAbout />} />
          <Route path="news" element={<TeklomNews />} />
          <Route path="news/:id" element={<TeklomNewsDetail />} />
          <Route path="search" element={<TeklomSearch />} />
          <Route path="contact" element={<TeklomContact />} />
        </Route>

        <Route path="/labs/html-injection/ulasin" element={<UlasinLayout />}>
          <Route path="login" element={<UlasinLogin />} />
          <Route element={<UlasinProtected />}>
            <Route index element={<UlasinHome />} />
            <Route path="product/:id" element={<UlasinProductDetail />} />
          </Route>
        </Route>

        <Route path="/labs/open-redirect/twider" element={<TwiderLayout />}>
          <Route index element={<Navigate to="login" replace />} />
          <Route path="login" element={<TwiderLogin />} />
          <Route path="home" element={<TwiderHome />} />
        </Route>

        <Route path="/labs/open-redirect/klikin" element={<KlikinLayout />}>
          <Route index element={<KlikinHome />} />
          <Route path="safe-redirect" element={<KlikinSafeRedirect />} />
        </Route>

        <Route path="/labs/reflected-xss/binzet" element={<BinzetLayout />}>
          <Route path="login" element={<BinzetLogin />} />
          <Route element={<BinzetProtected />}>
            <Route index element={<BinzetHome />} />
            <Route path="news" element={<BinzetNews />} />
            <Route path="news/:id" element={<BinzetNewsDetail />} />
            <Route path="search" element={<BinzetSearch />} />
            <Route path="profile" element={<BinzetProfile />} />
          </Route>
        </Route>

        <Route path="/labs/stored-xss/pirentest" element={<PirentestLayout />}>
          <Route path="login" element={<PirentestLogin />} />
          <Route element={<PirentestProtected />}>
            <Route index element={<PirentestFeed />} />
            <Route path="pin/:id" element={<PirentestPinDetail />} />
          </Route>
        </Route>

        {/*
          Second Stored XSS lab, same category, same comment-thread sink as
          Pirentest -- but its session cookie is httponly+secure (unlike
          Pirentest's httponly=False) and it adds a PUT /profile endpoint
          with no anti-CSRF token, so the payload chains into a silent
          profile overwrite instead of document.cookie theft. Exposed via
          extraLabs on the stored-xss entry in vulnerabilities.ts.
        */}
        <Route path="/labs/stored-xss/sematin" element={<SematinLayout />}>
          <Route path="login" element={<SematinLogin />} />
          <Route element={<SematinProtected />}>
            <Route index element={<SematinFeed />} />
            <Route path="pin/:id" element={<SematinPinDetail />} />
            <Route path="profile" element={<SematinProfile />} />
          </Route>
        </Route>

        <Route path="/labs/dom-xss/travekola" element={<TravekolaLayout />}>
          <Route index element={<TravekolaDashboard />} />
          <Route path="trip/:id" element={<TravekolaTripDetail />} />
        </Route>

        <Route path="/labs/blind-xss/tiketin" element={<TiketinLayout />}>
          <Route path="login" element={<TiketinLogin />} />
          <Route path="customer" element={<CustomerLayout />}>
            <Route index element={<CustomerTicketList />} />
            <Route path=":id" element={<CustomerTicketDetail />} />
          </Route>
          <Route path="admin" element={<AdminLayout />}>
            <Route index element={<AdminDashboard />} />
            <Route path="tickets" element={<AdminTicketList />} />
            <Route path="tickets/:id" element={<AdminTicketDetail />} />
          </Route>
        </Route>

        <Route path="/labs/csp-playground/myrebuplik" element={<MyRebuplikLayout />}>
          <Route index element={<MyRebuplikHome />} />
          <Route path="about" element={<MyRebuplikAbout />} />
          <Route path="search" element={<MyRebuplikSearch />} />
          <Route path="contact" element={<MyRebuplikContact />} />
        </Route>

        <Route path="/labs/csrf/xosial" element={<XosialLayout />}>
          <Route path="login" element={<XosialLogin />} />
          <Route element={<XosialProtected />}>
            <Route index element={<XosialHome />} />
            <Route path="profile" element={<XosialProfile />} />
          </Route>
        </Route>

        {/*
          Second CSRF lab, same category, different app and a different
          flavor of the bug: Xosial's sink is a POST with no CSRF token
          (samesite=none), Jodohin's is a state change wired to GET
          (samesite=lax) — showing that method choice matters even when the
          "recommended" cookie setting is in place. Exposed via extraLabs on
          the csrf entry in vulnerabilities.ts, same pattern html-injection
          uses for Teklom + Ulasin.
        */}
        <Route path="/labs/csrf/jodohin" element={<JodohinLayout />}>
          <Route path="login" element={<JodohinLogin />} />
          <Route element={<JodohinProtected />}>
            <Route index element={<JodohinHome />} />
          </Route>
        </Route>

        <Route path="/labs/ssti/eksis" element={<EksisLayout />}>
          <Route path="login" element={<EksisLogin />} />
          <Route element={<EksisProtected />}>
            <Route index element={<EksisHome />} />
            <Route path="profile" element={<EksisProfile />} />
          </Route>
        </Route>

        {/*
          Safe twins: same apps as above (Layout/Protected/Login/Home/News/
          AuthContext all reused as-is — they resolve their own base path
          from the URL via resolveLabBase), with only the actual vulnerable
          page swapped for a patched one. Xosial is the one exception: its
          fix lives in the backend cookie, so it's a full standalone fork
          (xosial-safe) rather than a reused shell.
        */}
        <Route path="/labs-safe/html-injection/teklom" element={<TeklomLayout />}>
          <Route index element={<TeklomHome />} />
          <Route path="about" element={<TeklomAbout />} />
          <Route path="news" element={<TeklomNews />} />
          <Route path="news/:id" element={<TeklomNewsDetail />} />
          <Route path="search" element={<TeklomSearchSafe />} />
          <Route path="contact" element={<TeklomContact />} />
        </Route>

        <Route path="/labs-safe/open-redirect/twider" element={<TwiderLayout />}>
          <Route index element={<Navigate to="login" replace />} />
          <Route path="login" element={<TwiderLoginSafe />} />
          <Route path="home" element={<TwiderHome />} />
        </Route>

        <Route path="/labs-safe/reflected-xss/binzet" element={<BinzetLayout />}>
          <Route path="login" element={<BinzetLogin />} />
          <Route element={<BinzetProtected />}>
            <Route index element={<BinzetHome />} />
            <Route path="news" element={<BinzetNews />} />
            <Route path="news/:id" element={<BinzetNewsDetail />} />
            <Route path="search" element={<BinzetSearchSafe />} />
            <Route path="profile" element={<BinzetProfile />} />
          </Route>
        </Route>

        <Route path="/labs-safe/stored-xss/pirentest" element={<PirentestLayout />}>
          <Route path="login" element={<PirentestLogin />} />
          <Route element={<PirentestProtected />}>
            <Route index element={<PirentestFeed />} />
            <Route path="pin/:id" element={<PirentestPinDetailSafe />} />
          </Route>
        </Route>

        <Route path="/labs-safe/dom-xss/travekola" element={<TravekolaLayout />}>
          <Route index element={<TravekolaDashboard />} />
          <Route path="trip/:id" element={<TravekolaTripDetailSafe />} />
        </Route>

        <Route path="/labs-safe/blind-xss/tiketin" element={<TiketinLayout />}>
          <Route path="login" element={<TiketinLogin />} />
          <Route path="customer" element={<CustomerLayout />}>
            <Route index element={<CustomerTicketList />} />
            <Route path=":id" element={<CustomerTicketDetail />} />
          </Route>
          <Route path="admin" element={<AdminLayout />}>
            <Route index element={<AdminDashboard />} />
            <Route path="tickets" element={<AdminTicketList />} />
            <Route path="tickets/:id" element={<AdminTicketDetailSafe />} />
          </Route>
        </Route>

        <Route path="/labs-safe/csrf/xosial" element={<XosialSafeLayout />}>
          <Route path="login" element={<XosialSafeLogin />} />
          <Route element={<XosialSafeProtected />}>
            <Route index element={<XosialSafeHome />} />
            <Route path="profile" element={<XosialSafeProfile />} />
          </Route>
        </Route>

        {/*
          SSTI's safe twin reuses the exact same Eksis components as the
          vulnerable tree (EksisProtected fetches /sidebar-greeting-safe
          instead of /sidebar-greeting once it detects the /labs-safe/
          prefix) — no fork needed here, unlike Xosial.
        */}
        <Route path="/labs-safe/ssti/eksis" element={<EksisLayout />}>
          <Route path="login" element={<EksisLogin />} />
          <Route element={<EksisProtected />}>
            <Route index element={<EksisHome />} />
            <Route path="profile" element={<EksisProfile />} />
          </Route>
        </Route>

        {/*
          SQL Injection / Blind SQL Injection / Command Injection / SSRF are
          standalone Flask monoliths — their /labs-safe/... routes are
          proxied entirely by nginx to the SAME containers as their
          vulnerable twins (see frontend/nginx.conf), not handled by this
          React router at all.
        */}
      </Routes>
    </BrowserRouter>
  )
}

export default App
