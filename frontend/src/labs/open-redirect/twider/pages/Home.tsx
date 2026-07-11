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

export default function TwiderHome() {
  const { t } = useTranslation('twider')
  const navItems = t('home.navItems', { returnObjects: true }) as string[]
  const posts = t('home.posts', { returnObjects: true }) as Post[]

  return (
    <div className="min-h-[calc(100vh-30px)] bg-neutral-50">
      {/*
        Everything below is inert (no links, buttons, or click handlers) —
        this is a static feed mock, only reachable post-"login", used purely
        to give the Open Redirect lab a believable destination to redirect to.
      */}
      <header className="sticky top-0 z-10 flex items-center gap-6 border-b border-neutral-200 bg-white/95 px-6 py-3 backdrop-blur">
        <span className="flex h-8 w-8 items-center justify-center rounded-full bg-sky-500 text-white">
          🐦
        </span>
        <nav className="flex items-center gap-5">
          {navItems.map((item, i) => (
            <span
              key={i}
              className={`text-sm font-medium ${i === 0 ? 'text-sky-600' : 'text-neutral-500'}`}
            >
              {item}
            </span>
          ))}
        </nav>
      </header>

      <main className="mx-auto max-w-xl divide-y divide-neutral-200 border-x border-neutral-200 bg-white">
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
