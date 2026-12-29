# Analytics

GoatCounter went live on the portfolio on December 28, 2026. This note records what is installed, which click events exist, and which numbers are worth watching. The counts themselves stay off the public site.

## What we use and why

The site uses [GoatCounter](https://www.goatcounter.com/). It is cookie-free, does not collect personal data, and does not need a consent banner.

- Site code: `kaushik`
- Dashboard: [https://kaushik.goatcounter.com/](https://kaushik.goatcounter.com/) (owner sign-in)
- Script: just before `</body>` in `index.html`

```html
<script data-goatcounter="https://kaushik.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
```

Page views are counted automatically. Tab switches and outbound clicks are counted as named events, because GoatCounter does not treat hash changes as new pages.

## Event registry

Counts below are how many elements in `index.html` currently carry each name.

| Event | What it means | Elements |
| --- | --- | ---: |
| `out-dugout` | Outbound click to the live Dugout Lineup app (`https://dugoutlineup.com`) | 3 |
| `out-locado` | Outbound click to Locado (`https://locado.app`) | 2 |
| `out-linkedin` | Outbound click to LinkedIn (profile, recommendations, or experience) | 15 |
| `tab-overview` | Click on the Overview tab | 1 |
| `tab-enterprise` | Click on the Impact tab | 1 |
| `tab-experience` | Click on the Experience tab | 1 |
| `tab-builder` | Click on the Lab tab | 1 |
| `tab-contact` | Click on the Contact tab | 1 |

`scripts/test_analytics.py` fails CI if the GoatCounter script is missing or duplicated, or if any of these names disappears from `index.html`.

## Naming rules

- Outbound links use `out-<destination>` (`out-dugout`, `out-locado`, `out-linkedin`).
- Tabs use `tab-<name>`, matching the tab button id (`tab-overview`, `tab-enterprise`, `tab-experience`, `tab-builder`, `tab-contact`).
- Names are lowercase kebab-case.
- Reuse an existing name rather than inventing a near-duplicate (`out-linkedin-footer` when `out-linkedin` already covers that destination).
- When adding or removing events, update this table and the smoke guard in `scripts/test_analytics.py`.

## Metrics we watch

There are no targets yet. The first 30 days from December 28, 2026 set the baseline. Do not publish these numbers on the site.

1. **Reach: weekly unique visitors.** Informs whether the site is being seen at all, and whether a share or a quiet week actually moved traffic.
2. **Where visitors come from: referrer mix (LinkedIn, GitHub profile, search, direct).** Informs where to keep showing up, and whether a LinkedIn post or a GitHub profile visit is the path that actually lands.
3. **Product pull: `out-dugout` and `out-locado` clicks per 100 visitors.** Informs whether the builder story is sending people to the live products. Low product pull means move the product cards higher or sharpen the hook.
4. **Conversation starts: `out-linkedin` clicks per 100 visitors.** Informs whether the site is starting conversations, or only being read. A drop here means the Get in touch / LinkedIn path is too easy to miss.
5. **Story interest: share of tab clicks by tab (enterprise vs experience vs builder).** Informs which part of the story people explore, and whether Impact, Experience, or Lab needs a clearer invitation from Overview.
6. **Device mix: mobile vs desktop share.** Informs whether mobile layout stays a first-class priority. If most visits are phones, a desktop-only polish is the wrong next edit.

## Known limits

- Ad blockers (Brave, uBlock) block `gc.zgo.at`, so some real visits never appear.
- Bots and headless browsers are filtered.
- Single-page tabs are counted only as click events, not as page views.
- Counts are directional, not exact. Use them to compare weeks and paths, not as a census.

## Privacy

GoatCounter sets no cookies. We do not store IP addresses or user identifiers. Do not add identifying query params or personal data to event names.
