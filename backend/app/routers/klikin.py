from fastapi import APIRouter

router = APIRouter(prefix="/api/labs/open-redirect/klikin", tags=["klikin"])

# The app's own origin — anything matching this is considered safe to
# redirect to without a warning. In a real app this would be your actual
# production domain(s); for this lab it's hardcoded to the Vite dev
# server's origin.
OWN_ORIGIN = "127.0.0.1:5173"


@router.get("/check")
def check_url(url: str):
    # Intentionally vulnerable: only the substring of `url` before the
    # first "@" is inspected for OWN_ORIGIN. In a URL of the form
    # scheme://userinfo@host/path, everything before "@" is userinfo —
    # not the host the browser will actually navigate to. So
    # "https://127.0.0.1:5173@attacker.com/phish" contains "127.0.0.1:5173"
    # right where this check looks and passes as trusted, while the
    # browser actually navigates to attacker.com. The fix (see Twider's
    # safe twin, LoginSafe.tsx) is to parse the URL properly and compare
    # the *origin*, e.g. `new URL(url).origin`, never a raw substring
    # match.
    prefix = url.split("@")[0]
    trusted = OWN_ORIGIN in prefix
    return {"trusted": trusted}
