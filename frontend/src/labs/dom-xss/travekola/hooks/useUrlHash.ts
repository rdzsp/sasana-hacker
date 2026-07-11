import { useEffect, useState } from 'react'

function parseHash(hash: string): URLSearchParams {
  return new URLSearchParams(hash.replace(/^#/, ''))
}

// Reads the current URL fragment (location.hash) and re-reads it whenever it
// changes — including changes made by directly assigning window.location.hash,
// which fires a native "hashchange" event without a full page reload. This is
// the DOM XSS source for this lab: whatever is in the hash never touches the
// server at all.
export function useUrlHash(): URLSearchParams {
  const [params, setParams] = useState(() => parseHash(window.location.hash))

  useEffect(() => {
    const onHashChange = () => setParams(parseHash(window.location.hash))
    window.addEventListener('hashchange', onHashChange)
    return () => window.removeEventListener('hashchange', onHashChange)
  }, [])

  return params
}
