/**
 * Resolves a lab's base route depending on whether the current page is
 * under the vulnerable (/labs/...) or safe (/labs-safe/...) route tree.
 * Lets shared components (Layout/Protected/Login) work unmodified under
 * both trees instead of being duplicated per variant.
 */
export function resolveLabBase(pathname: string, labPath: string): string {
  const prefix = pathname.startsWith('/labs-safe/') ? '/labs-safe' : '/labs'
  return `${prefix}/${labPath}`
}
