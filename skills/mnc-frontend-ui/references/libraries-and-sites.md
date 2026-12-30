# Libraries and sites for frontend work

Checked on 2026-12-29 against the npm registry, GitHub and each site. Versions move: run `mnc-maintainer` before you install, and `mnc-llms-txt` before you write code. Installing anything needs the user's yes to that exact package and version.

"When not" matters as much as "good for". Most screens need three or four of these, not all.

## Parts and styling

| Library | Version, licence | Good for | When not |
|---|---|---|---|
| [shadcn/ui](https://ui.shadcn.com) ([llms.txt](https://ui.shadcn.com/llms.txt)) | `shadcn` 4.24.1, MIT | Component code you own and restyle with tokens | You want a package that updates itself |
| [Base UI](https://base-ui.com) ([llms.txt](https://base-ui.com/llms.txt)) | `@base-ui/react` 1.10.0, MIT | Unstyled, accessible dialogs, menus, popovers | A native element already does it |
| [Tailwind CSS](https://tailwindcss.com) | `tailwindcss` 4.3.5, MIT | Token-based styling | The repo has another styling system |
| [cmdk](https://www.npmjs.com/package/cmdk) | 1.1.1, MIT | Command menu and quick search | Fewer than about ten places to go |
| [input-otp](https://input-otp.rodz.dev) | 1.5.0, MIT | One-time code entry in one real input | Ordinary number fields |
| [react-loading-skeleton](https://github.com/dvtng/react-loading-skeleton) | 3.5.0, MIT | Quick loading outlines | You need many releases a year: the last one was in September 2024. A small CSS outline of your own also does it |
| [react-resizable-panels](https://www.npmjs.com/package/react-resizable-panels) | 4.28.2, MIT | Split panes people can resize | Free-form boards |
| [Embla](https://www.npmjs.com/package/embla-carousel-react) | `embla-carousel-react` 8.6.0, MIT | Swipeable rows | Hiding important content behind a swipe |
| [Style Dictionary](https://www.npmjs.com/package/style-dictionary) | 5.8.1, Apache-2.0 | One token source for web, iOS and Android | One web app: CSS variables are enough |

## Data on screen

| Library | Version, licence | Good for | When not |
|---|---|---|---|
| [Recharts](https://recharts.github.io) | 3.11.3, MIT | Common charts in React | Thousands of points, or unusual forms |
| [TanStack Table](https://tanstack.com/table) | `@tanstack/react-table` 9.3.8, MIT | Sorting, filtering and grouping, with your own markup | A short list that never sorts |
| [react-zeugma](https://www.npmjs.com/package/react-zeugma) | 9.2.0, MIT | Boards people can drag and resize | Without an adapter: it had about 400 downloads a week when checked, so keep it behind one file you can replace |
| [Zustand](https://zustand.docs.pmnd.rs) | 5.1.1, MIT | Small shared state, saved to the device | State one component owns, or data from the server |
| [Zod](https://zod.dev) | 4.6.7, MIT | Checking saved layouts, forms and answers from an API | Types alone are enough |
| [US Census boundary files](https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.html) | Public domain | Real shapes for US maps | Other countries: use their own official source |

## Movement, icons, fonts

| Library | Version, licence | Good for | When not |
|---|---|---|---|
| [Motion](https://motion.dev) ([llms.txt](https://motion.dev/llms.txt)) | `motion` 15.0.3, MIT | Springs, exits, layout changes | A fade or a hover: use CSS. Some parts, such as `AnimateNumber`, `Carousel` and `Typewriter`, belong to the paid Motion+ |
| [tw-animate-css](https://www.npmjs.com/package/tw-animate-css) | 1.5.0, MIT | Ready enter and exit classes for Tailwind | You already have your own motion tokens |
| [Lucide](https://lucide.dev) | `lucide-react` 1.96.0, ISC | Common signs in one clean style | The product's own ideas: draw those with `mnc-icons` |
| [Geist](https://www.npmjs.com/package/@fontsource-variable/geist) | `@fontsource-variable/geist` 6.0.1, OFL-1.1 | A clear interface font you host yourself | The brand has a font |
| [OpenDyslexic](https://www.npmjs.com/package/@fontsource/opendyslexic) | `@fontsource/opendyslexic` 6.0.0, OFL-1.1 | A personal preference in the settings | As a proven reading aid: studies found no reliable effect, see `mnc-frontend-a11y` |

## Checks

| Library | Version, licence | Good for | When not |
|---|---|---|---|
| [axe-core](https://github.com/dequelabs/axe-core) | 4.14.1, MPL-2.0 | Finding accessibility problems a tool can find | As the only check |
| [Vitest](https://vitest.dev) | 5.1.2, MIT | Unit and component tests with Vite | The repo already has a runner |
| [Testing Library](https://testing-library.com) | `@testing-library/react` 16.3.3, MIT | Tests that use the page as people do | Pixel checks |
| [Oxlint](https://oxc.rs) | `oxlint` 1.100.0, MIT | Fast linting | You depend on a plugin it lacks |
| [dependency-cruiser](https://github.com/sverweij/dependency-cruiser) | 18.9.1, MIT | Rules about which folder may import which | Very small apps |
| [OSV](https://osv.dev) | Public database | Known security holes, by package and version | On its own: also read the package's advisories |

## Look here for ideas

Take a principle or a part, never another product's brand.

| Site | What it is good for | Careful |
|---|---|---|
| [Cult UI](https://www.cult-ui.com) ([llms.txt](https://www.cult-ui.com/llms.txt)) | Animated shadcn-style parts. The repo is MIT | Pick one or two; restyle with your tokens |
| [Beautiful UI](https://beautifului.dev) | Parts for AI screens: agent chats, thinking steps, approvals. The site says MIT | Check the licence of what you copy |
| [affectUI](https://github.com/flohoeller/affectui) | Parts for screens that show what agents do: tool calls, approvals, thinking. MIT | Parts marked Pro are paid and not in the repo |
| [OpenUI](https://openui.com) ([llms.txt](https://openui.com/llms.txt)) | Letting a model answer with parts from your own library. MIT | `@openuidev/lang-core` 1.4.3 runs a script after install that sends usage data. Read it, and block install scripts |
| [vgpu](https://vgpu.sh) | WebGPU drawing. `vgpu` 0.7.1, MIT | Still 0.x. Ordinary dashboards do not need the GPU |
| [Vercel Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines) | A checklist for details people feel. MIT | |
| [Polaris](https://shopify.dev/docs/api/polaris) | How a large product writes and lays out work screens | The React package `@shopify/polaris` is deprecated. Read it for ideas only |
| [Carbon](https://carbondesignsystem.com) | Data-heavy screens and chart advice. `@carbon/react` 1.123.0, Apache-2.0 | Its look is IBM's |
| [Material 3](https://m3.material.io), [Apple HIG](https://developer.apple.com/design/human-interface-guidelines/) | What people expect on each platform | |
| [Laws of UX](https://lawsofux.com) | Short names for well-known effects | |
| [WCAG 2.2](https://www.w3.org/TR/WCAG22/), [ARIA patterns](https://www.w3.org/WAI/ARIA/apg/) | The rules, and how each widget should behave | |

Outside design **skills**, with the phase each one helps in, are in [design-sequence.md](design-sequence.md).

## Before you add one

1. Does the platform or an installed library already do it?
2. `mnc-library-first`, then `mnc-vet`: who maintains it, how many people use it, is the licence fine, does it run an install script?
3. Put it behind one file of your own when it is young, small or hard to replace.
4. Add it to this list in your project with the date and why.
