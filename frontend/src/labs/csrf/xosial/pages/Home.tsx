import { useTranslation } from 'react-i18next'

interface Post {
  name: string
  handle: string
  time: string
  text: string
  replies: number
  reposts: number
  likes: number
}

function initials(name: string): string {
  return name
    .split(' ')
    .map((part) => part[0])
    .slice(0, 2)
    .join('')
    .toUpperCase()
}

export default function XosialHome() {
  const { t } = useTranslation('xosial')
  const posts = t('home.posts', { returnObjects: true }) as Post[]

  return (
    <div className="mx-auto max-w-xl">
      <header className="sticky top-0 z-10 border-b border-neutral-200 bg-white/95 px-4 py-3 backdrop-blur">
        <h1 className="text-lg font-bold text-neutral-900">{t('home.title')}</h1>
      </header>

      {/*
        The composer looks real but is entirely inert (no state, no submit
        handler) — same "believable but dead" technique used by the other
        labs' gimmick content, here applied to the classic X/Twitter compose
        box so the feed reads as a real app.
      */}
      <div className="flex gap-3 border-b border-neutral-200 px-4 py-3">
        <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-neutral-200 text-sm font-semibold text-neutral-600">
          {t('home.composerAvatar')}
        </span>
        <div className="min-w-0 flex-1">
          <p className="py-2 text-lg text-neutral-400">{t('home.composerPlaceholder')}</p>
          <div className="mt-2 flex justify-end border-t border-neutral-100 pt-2">
            <button
              type="button"
              disabled
              title={t('home.composerDisabledHint')}
              className="cursor-not-allowed rounded-full bg-neutral-300 px-4 py-1.5 text-sm font-bold text-neutral-500"
            >
              {t('home.composerSubmit')}
            </button>
          </div>
        </div>
      </div>

      {/*
        Every post below is inert (no links, buttons, or click handlers) —
        a static feed mock so this Home page reads as a believable X/Twitter
        clone even though it has nothing to do with the CSRF lab itself.
      */}
      <main className="divide-y divide-neutral-200">
        {posts.map((post, i) => (
          <article key={i} className="flex gap-3 px-4 py-4">
            <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-neutral-200 text-sm font-semibold text-neutral-600">
              {initials(post.name)}
            </span>
            <div className="min-w-0 flex-1">
              <div className="flex items-baseline gap-1.5 text-sm">
                <span className="font-semibold text-neutral-900">{post.name}</span>
                <span className="text-neutral-500">{post.handle}</span>
                <span className="text-neutral-400">&middot;</span>
                <span className="text-neutral-400">{post.time}</span>
              </div>
              <p className="mt-1 text-[15px] leading-snug text-neutral-800">{post.text}</p>
              <div className="mt-3 flex gap-8 text-xs text-neutral-400">
                <span>💬 {post.replies}</span>
                <span>🔁 {post.reposts}</span>
                <span>❤ {post.likes}</span>
              </div>
            </div>
          </article>
        ))}
      </main>
    </div>
  )
}
