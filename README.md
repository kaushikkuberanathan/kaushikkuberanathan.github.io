# Kaushik Kuberanathan — Product Portfolio

Live site: <https://kaushikkuberanathan.github.io/>

This repository hosts my personal product portfolio on GitHub Pages. The site is intentionally lightweight: a single `index.html`, dedicated product-activity assets, and minimal vanilla JavaScript for tab and section navigation. No build step, no framework, no dependencies.

## Positioning

**Lead Product Manager, Customer Experience**

The first screen leads with what the work does for customers, then published proof — Cox apps at 5M+ monthly active users, +32% YoY app eCommerce revenue (2023–2025), 4× order volume since the app-native launch, and a $35M cloud modernization — plus Get in touch and LinkedIn. The GitHub profile README’s “At a Glance” table is a separate repo and is not updated here. No résumé PDF is published from this repository, and the site does not link to one.

## Site structure

```
index.html                              # primary site markup and navigation
assets/product-activity.js              # activity feed loader; Building in Public markup is not on the page
assets/product-activity.css             # unused while Building in Public is removed (kept for reinstatement)
assets/fonts/                           # self-hosted Inter (latin, OFL)
scripts/live-smoke.py                   # desktop/mobile browser validation
scripts/a11y-check.mjs                  # axe-core check for every tab, the skip link, and the mobile tab row
scripts/test_analytics.py               # static guard that GoatCounter and named click events stay in index.html
docs/ANALYTICS.md                       # visitor engagement framework, event names, and review cadence
.github/workflows/live-smoke.yml        # local PR smoke + deployed main smoke
.github/workflows/a11y.yml              # PR axe-core gate (fail on serious/critical)
kaushik-headshot.jpg                    # hero headshot
og-image.png                            # 1024×538 share image
sitemap.xml                             # single-url sitemap for the homepage
robots.txt                              # allows crawling and points at the sitemap
icons/                                  # project, employer, and education logos
  dugout-lineup-logo.png                  # Dugout Lineup project card logo
  anna-university-logo.png                # Anna University education card logo
  university-of-florida-logo.png          # University of Florida education card logo (unused, kept for future use)
  charter-communications-logo.png         # Charter Communications experience card logo
  cox-communications-logo.png             # Cox Communications experience card logo
  cox-automotive-logo.svg                 # Cox Automotive experience card logo
  equifax-logo.png                        # Equifax experience card logo
README.md
```

Optional image slots referenced in `index.html` (add the file to the repo root to activate; the site degrades gracefully if absent):

```
dugout-screenshot.png      # Dugout Lineup app screenshot (self-hides if missing)
coaching-photo.jpg         # optional coaching photo (commented out by default)
```

## Main sections

The primary nav is five tabs. The name, title, and Get in touch / LinkedIn actions stay visible on every tab. Old hashes still resolve: `#tab-metrics` opens Impact at the headline proof, `#tab-learning` opens Experience at education, and `#tab-confidential` opens Contact.

- **Overview** — point of view (the AI operating principle, essay cards, and a personal practice of about 60% less research and documentation prep), a short About, an explore grid, and operating principles. Dotted-line leadership of product managers and analysts sits in About, unattached to an employer and without a headcount.
- **Impact** (button id `tab-enterprise`) — headline proof (Cox apps 5M+ monthly active users, app-wide +32% YoY eCommerce revenue for 2023–2025, app-wide 4× order volume since the app-native launch, ~96% digital self-service in 2023, a 75% reduction in title turnaround time, $35M), supporting stats, flagship stories structured as problem / decision / outcome / role, the remaining impact stories, and colleague recommendations.
- **Experience** — role cards, then education and certifications (formerly the Learning tab). Current title: Lead Product Manager, Customer Experience.
- **Lab** (button id `tab-builder`, still the Product Lab panel) — builder signal and the projects grid. Each card has a Live, Live sign-in, or Paused chip.
- **Contact** — Email and LinkedIn; Follow the work; Where I add the most; Beyond the work. The password-gated confidential brief has been retired.

## Automated product activity (currently removed)

Product Lab previously had a **Building in Public** tab installed at runtime, showing a rolling view of shipped work combining Dugout Lineup delivery with this portfolio repo's own commit activity. It's removed for now — the presentation (metric tiles and trend chart, then later a stripped-down "north star" callout) never landed on something worth keeping alongside the rest of the site.

- The `[data-product-activity]` markup section that `installActivityTab()` (in `assets/product-activity.js`) looks for has been deleted from `index.html`, so the tab no longer installs — the function no-ops gracefully rather than erroring.
- `assets/product-activity.js` is still loaded. The activity-tab functions are unused because the markup they look for is gone. If the feed cannot load, the status line has no outbound link.
- `assets/product-activity.css` is unreferenced but kept in the repo.
- The underlying data pipeline is untouched: `kaushikkuberanathan/lineup_generator`'s `generate-product-activity.mjs` still runs on its own schedule and publishes to this repo's `activity-data` branch, so reinstating the tab later is a markup/link-tag change, not a data-pipeline rebuild.

## Confidential metrics

Most figures on the site are shown as literal, specific numbers. A small number of figures that are proprietary Cox Communications performance data are redacted instead of generalized: the digits are replaced with a masked placeholder (e.g. `██.██%`) plus a lock icon, with a tooltip explaining the figure is withheld (`.confidential-figure` in `index.html`). The real values are removed from the markup entirely, not just visually blurred, so they aren't recoverable via page source or copy/paste.

## Confidential brief (retired)

The password gate, `assets/confidential-projects.json`, and the "Request a deeper brief" link are gone. Masked Cox figures on Impact stay. `scripts/live-smoke.py` still requires HTTP 200 for the page, a stylesheet, a font, and the favicon, and it fails if the retired gate files return anything other than 404 or if the page still references them. The résumé, overflow, and console checks are unchanged.

## Deployment validation

All coding agents follow [AGENTS.md](AGENTS.md) and the shared
[CI cost controls](docs/ops/CI_COST_CONTROLS.md): batch related changes, validate
locally, keep draft browser work deferred, and run the applicable browser
checks on the ready candidate. Cheap governance and event-contract checks stay
active on drafts. Manual browser runs are intentional; main/deployed smoke
completion is preserved. Axe reports have seven-day retention.

The smoke workflow uses the same browser assertions in two modes:

1. Pull requests start a local static server and validate the proposed branch at desktop and 390px mobile widths.
2. Pushes to `main` wait for GitHub Pages propagation and validate the deployed site, activity JSON, favicon, navigation, responsive containment, release-note links, and browser console.

## Accessibility check

`.github/workflows/a11y.yml` runs axe-core (`scripts/a11y-check.mjs`) on a local static server for every primary tab. Each view is opened with the same URL hash the site already handles in `hydrateFromHash()` (the same mechanism `scripts/live-smoke.py` uses for `#tab-experience`):

| Surface | Hash | Panel |
| --- | --- | --- |
| Overview | `#tab-overview` | `panel-overview` |
| Impact | `#tab-enterprise` | `panel-enterprise` |
| Experience | `#tab-experience` | `panel-experience` |
| Product Lab | `#tab-builder` | `panel-builder` |
| Contact | `#tab-contact` | `panel-contact` |

The same run checks the skip link (it is present, the first Tab focuses it, and activating it moves focus to its target inside `main`) and runs axe on the tab row at a 390px-wide viewport, including that every tab is visible and keyboard-focusable on one row.

**Mode: fail on serious and critical.** Moderate and minor violations are printed in the job log and do not fail the check. `A11Y_WARN_ONLY=1` forces warn-only for axe impact (exit 0); the skip-link and mobile tab-row assertions still fail the run. CI leaves warn-only unset. This is a light static-site gate, not a full WCAG audit. Rules are not disabled to get a green run.

The gate's first green baseline needed three contrast tweaks in `index.html`: footer text and the gray pill were just under 4.5:1, and the paused Product Lab card's `opacity: 0.92` was washing its text out. Covering Impact also required `role="img"` on the redacted Cox figures: a nameless `span` cannot carry `aria-label`. The skip target (`#top`) is focusable so keyboard activation lands inside `main`, and it keeps `scroll-margin-top` so the sticky tab bar does not cover it. The hero, including its `h1`, stays visible on every tab. Moderate and minor findings still do not fail the job.

## Updating the site

1. Edit `index.html` or the relevant file under `assets/`.
2. Keep image filenames consistent (`kaushik-headshot.jpg` at the repo root; project, employer, and education logos under `icons/`).
3. Validate JavaScript syntax, responsive behavior, navigation, and the live JSON before merging.
4. Commit through a feature branch and pull request into `main`.
5. Confirm the post-merge live smoke workflow succeeds, then hard-refresh in a private/incognito window to bypass edge cache.

## Notes

This portfolio is a public-facing homepage. See Confidential metrics above for how sensitive figures are handled.

## Analytics

Visitor engagement, the event registry, and the review cadence are documented in [docs/ANALYTICS.md](docs/ANALYTICS.md). Those numbers stay off the public site.
