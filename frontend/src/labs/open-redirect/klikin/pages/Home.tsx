import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'

interface Post {
  name: string
  handle: string
  time: string
  text: string
}

function initials(name: string): string {
  return name
    .split(' ')
    .map((part) => part[0])
    .slice(0, 2)
    .join('')
    .toUpperCase()
}

const URL_PATTERN = /https:\/\/\S+/g

// Any "https://..." token in a post's text is auto-linkified into a link
// through this lab's own redirect gate — same idea as a URL shortener
// unfurling links in a tweet, or a forum auto-linking URLs in a post.
function renderPostText(text: string) {
  const nodes: React.ReactNode[] = []
  let lastIndex = 0

  for (const match of text.matchAll(URL_PATTERN)) {
    const url = match[0]
    const start = match.index ?? 0
    if (start > lastIndex) nodes.push(text.slice(lastIndex, start))
    nodes.push(
      <Link
        key={start}
        to={`/labs/open-redirect/klikin/safe-redirect?url=${encodeURIComponent(url)}`}
        className="text-sky-600 hover:underline"
      >
        {url}
      </Link>,
    )
    lastIndex = start + url.length
  }
  if (lastIndex < text.length) nodes.push(text.slice(lastIndex))

  return nodes
}

export default function KlikinHome() {
  const { t } = useTranslation('klikin')
  const seedPosts = t('home.posts', { returnObjects: true }) as Post[]
  const [draft, setDraft] = useState('')
  const [myPosts, setMyPosts] = useState<Post[]>([])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!draft.trim()) return
    setMyPosts((prev) => [
      {
        name: t('home.youName'),
        handle: t('home.youHandle'),
        time: t('home.justNow'),
        text: draft,
      },
      ...prev,
    ])
    setDraft('')
  }

  const posts = [...myPosts, ...seedPosts]

  return (
    <div className="min-h-[calc(100vh-30px)] bg-neutral-50">
      <header className="sticky top-0 z-10 flex items-center gap-3 border-b border-neutral-200 bg-white/95 px-6 py-3 backdrop-blur">
        <span className="flex h-8 w-8 items-center justify-center rounded-full bg-sky-500 text-white">
          🔗
        </span>
        <span className="text-lg font-bold text-neutral-900">{t('appName')}</span>
      </header>

      <main className="mx-auto max-w-xl border-x border-neutral-200 bg-white">
        {/*
          Compose box — the one real, functional feature (mirrors Twider's
          "everything else is inert" pattern). Post something containing a
          "https://" link and it gets auto-linkified below through
          /safe-redirect, exactly like the seed posts.
        */}
        <form onSubmit={handleSubmit} className="border-b border-neutral-200 px-5 py-4">
          <textarea
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            placeholder={t('home.composePlaceholder')}
            rows={2}
            className="w-full resize-none rounded-md border border-neutral-300 px-3 py-2 text-sm focus:border-sky-500 focus:outline-none"
          />
          <div className="mt-2 flex justify-end">
            <button
              type="submit"
              className="rounded-full bg-sky-500 px-4 py-1.5 text-sm font-semibold text-white hover:bg-sky-600"
            >
              {t('home.postButton')}
            </button>
          </div>
        </form>

        <div className="divide-y divide-neutral-200">
          {posts.map((post, i) => (
            <article key={i} className="flex gap-3 px-5 py-4">
              <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-sky-100 text-sm font-semibold text-sky-700">
                {initials(post.name)}
              </span>
              <div className="min-w-0 flex-1">
                <div className="flex items-baseline gap-1.5 text-sm">
                  <span className="font-semibold text-neutral-900">{post.name}</span>
                  <span className="text-neutral-500">{post.handle}</span>
                  <span className="text-neutral-400">&middot;</span>
                  <span className="text-neutral-400">{post.time}</span>
                </div>
                <p className="mt-1 whitespace-pre-wrap break-words text-[15px] leading-snug text-neutral-800">
                  {renderPostText(post.text)}
                </p>
              </div>
            </article>
          ))}
        </div>
      </main>
    </div>
  )
}
