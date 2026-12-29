# Analytics

GoatCounter went live on the portfolio on December 28, 2026. This is the engagement framework for visitor activity: what the site is trying to do, which events we capture, and how to read the dashboard. The counts themselves stay off the public site.

## Goal

The portfolio exists to turn the right visitors — hiring leaders, peers, and builders — into conversations and product trials.

## North-star signal

**Conversation starts per 100 visitors.** Combine LinkedIn clicks (`out-linkedin`) and email clicks (`out-email`), then divide by unique visitors and multiply by 100.

That is the clearest sign the site did its job: someone decided to start a conversation.

## Funnel

Read the dashboard as Arrive → Explore → Act. GoatCounter reports aggregate totals, not per-visitor sessions, so the funnel is an approximation from ratios.

### Arrive

Who showed up, and on what.

- Unique visitors
- Referrer mix (LinkedIn, GitHub profile, search, direct)
- Referrer mix by ref value (`?ref=` / `?utm_source=` on tagged landing URLs)
- Device mix (mobile vs desktop)

### Explore

Whether people looked past the first screen.

- Tab clicks by tab (`tab-overview`, `tab-enterprise`, `tab-experience`, `tab-builder`, `tab-contact`)
- Role-detail expands (`expand-role-*`) on Experience
- Outbound clicks to the GitHub profile (`out-github`) or the Career Strategy repo (`out-github-career-strategy`)

Impact stories are already expanded on the page. There are no case-study accordions there, so those cards are not click events.

### Act

Whether people left the site to talk or to try a product.

- `out-dugout` — live Dugout Lineup app
- `out-locado` — Locado
- `out-substack` — Substack essays and the Substack homepage
- `out-linkedin` — LinkedIn
- `out-email` — mailto / Get in touch

There is no separate Dugout demo URL. The Lab copy says anyone can try a demo lineup, and the existing link still goes to `https://dugoutlineup.com`, so those clicks stay on `out-dugout`. Do not add `out-dugout-demo` unless a distinct demo link appears.

`ui-theme-toggle` is a low-priority UI event. It is useful for seeing whether people notice the control; it is not part of the north star.

## Metric table

There are no targets yet. The first 30 days from December 28, 2026 set the baseline. Do not publish these numbers on the site.

| Metric | Definition | Source event(s) | Question it answers | Decision it informs |
| --- | --- | --- | --- | --- |
| Reach | Weekly unique visitors | GoatCounter visitor total | Is the site being seen? | Whether a share, a quiet week, or a profile change actually moved traffic |
| Referrer mix | Share of visits by LinkedIn, GitHub profile, search, and direct. Also read referrer mix by ref value for tagged inbound links. | GoatCounter referrers, plus `?ref=` and `?utm_source=` on landing URLs | Where do visitors come from? | Where to keep showing up, and which tagged channels actually send visits |
| Device mix | Mobile vs desktop share | GoatCounter screen sizes | Are most visits phones or desktops? | Keep mobile layout as a first-class priority when phones dominate |
| Story interest | Share of tab clicks by tab | `tab-enterprise`, `tab-experience`, `tab-builder` (and the other tabs) | Which part of the story do people explore? | Whether Impact, Experience, or Lab needs a clearer invitation from Overview |
| Detail depth | Role-detail expands per 100 visitors | `expand-role-*` | Do people open the Experience detail, or stop at the card? | Whether the role cards need a stronger invitation to expand |
| GitHub curiosity | GitHub profile and repo clicks per 100 visitors | `out-github`, `out-github-career-strategy` | Do builders and peers go look at the public work? | Whether the Lab / Contact GitHub path is easy to find |
| Product pull | Dugout and Locado clicks per 100 visitors | `out-dugout`, `out-locado` | Is the builder story sending people to the live products? | Low product pull: move the product cards higher or sharpen the hook |
| Conversation starts | LinkedIn + email clicks per 100 visitors | `out-linkedin`, `out-email` | Is the site starting conversations? | A drop: make Get in touch / LinkedIn harder to miss. This is the north star |

## Review cadence

- **Weekly:** a quick look at the dashboard — visitors, referrers, conversation starts, and product clicks.
- **Monthly:** a fuller review that pairs with the January 27, 2027 portfolio recheck.
- **Baseline:** the first 30 days from December 28, 2026. No targets until that window closes.

## What we use and why

The site uses [GoatCounter](https://www.goatcounter.com/). It is cookie-free, does not collect personal data, and does not need a consent banner.

- Site code: `kaushik`
- Dashboard: [https://kaushik.goatcounter.com/](https://kaushik.goatcounter.com/) (owner sign-in)
- Script: just before `</body>` in `index.html`

```html
<script data-goatcounter="https://kaushik.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
```

Page views are counted automatically. Tab switches, expands, and outbound clicks are counted as named events, because GoatCounter does not treat hash changes as new pages. There is no scroll or time-on-page tracking.

## Link tagging rule

Every new link into or out of K's apps and platforms gets tagged. Links into the portfolio use `?ref=<source>`. Links into Dugout or Locado use `?utm_source=portfolio`. Links from the apps back to the portfolio use `?ref=dugout` or `?ref=locado`. The table below is the registry, so update it whenever a tagged link is added.

## Tagged links (source attribution)

GoatCounter reads `?ref=` (and `?utm_source=`) on landing URLs as the visit's source, so tag every link we share. Untagged PDFs, email apps, and LinkedIn DMs otherwise show up as direct.

Convention: `?ref=<source>`, lowercase kebab-case, channel only. Never put names, companies, job IDs, or anything identifying in ref values.

Ready-to-paste URLs use the live site as the base: `https://kaushikkuberanathan.github.io/`

| URL | Where it's used |
| --- | --- |
| `https://kaushikkuberanathan.github.io/?ref=linkedin` | LinkedIn profile / Featured |
| `https://kaushikkuberanathan.github.io/?ref=linkedin-post` | LinkedIn posts |
| `https://kaushikkuberanathan.github.io/?ref=linkedin-msg` | LinkedIn DMs and messages |
| `https://kaushikkuberanathan.github.io/?ref=resume` | Résumé |
| `https://kaushikkuberanathan.github.io/?ref=cover-letter` | Cover letter |
| `https://kaushikkuberanathan.github.io/?ref=apply` | Job applications |
| `https://kaushikkuberanathan.github.io/?ref=email` | Email |
| `https://kaushikkuberanathan.github.io/?ref=blog` | Blog posts; a specific post may use `blog-<slug>` |
| `https://kaushikkuberanathan.github.io/?ref=github` | GitHub profile README |
| `https://kaushikkuberanathan.github.io/?ref=dugout` | Dugout Lineup |
| `https://kaushikkuberanathan.github.io/?ref=locado` | Locado |
| `https://locado.app?utm_source=portfolio` | Portfolio outbound Locado links (**live**) |

`?ref=blog-<slug>` gets registered when K publishes a new post.

Outbound Locado links use `?utm_source=portfolio` and are **live**. Locado's current analytics show the portfolio as a referrer, not as a UTM source, so the tag is ready for later. Outbound Dugout links stay untagged: `?utm_source=portfolio` is **on hold** until the release that accepts it reaches production. Those apps' analytics are UTM-based, and GoatCounter reads both `?ref=` and `?utm_source=`.

## Event registry

Counts below are how many elements in `index.html` currently carry each name.

| Event | What it means | Elements |
| --- | --- | ---: |
| `out-dugout` | Outbound click to the live Dugout Lineup app (`https://dugoutlineup.com`) | 3 |
| `out-locado` | Outbound click to Locado (`https://locado.app`) | 2 |
| `out-substack` | Outbound click to Substack (`*.substack.com` or `substack.com`) | 4 |
| `out-linkedin` | Outbound click to LinkedIn (profile, recommendations, or experience) | 15 |
| `out-email` | Click on a mailto / Get in touch or Email link | 2 |
| `out-github` | Outbound click to the GitHub profile | 1 |
| `out-github-career-strategy` | Outbound click to the Career Strategy repository | 1 |
| `tab-overview` | Click on the Overview tab | 1 |
| `tab-enterprise` | Click on the Impact tab | 1 |
| `tab-experience` | Click on the Experience tab | 1 |
| `tab-builder` | Click on the Lab tab | 1 |
| `tab-contact` | Click on the Contact tab | 1 |
| `expand-role-current` | Expand Spectrum / current-role initiatives | 1 |
| `expand-role-cox-digital` | Expand Cox Communications initiatives | 1 |
| `expand-role-cox-auto` | Expand Cox Automotive (2021–2022) initiatives | 1 |
| `expand-role-equifax` | Expand Equifax initiatives | 1 |
| `expand-role-cox-auto-2018` | Expand Cox Automotive (2018–2020) initiatives | 1 |
| `expand-role-manheim-qa` | Expand Manheim initiatives | 1 |
| `expand-role-cox-enterprises-early` | Expand Cox Enterprises initiatives | 1 |
| `ui-theme-toggle` | Click the theme toggle | 1 |

`scripts/test_analytics.py` fails CI if the GoatCounter script is missing or duplicated, or if any of these names disappears from `index.html`.

## Naming rules

- Outbound links use `out-<destination>` (`out-dugout`, `out-locado`, `out-substack`, `out-linkedin`, `out-email`, `out-github`). A distinct GitHub repo may use `out-github-<repo>`.
- Tabs use `tab-<name>`, matching the tab button id (`tab-overview`, `tab-enterprise`, `tab-experience`, `tab-builder`, `tab-contact`).
- Expandable detail controls use `expand-<slug>`, with a stable slug from the card id (`expand-role-cox-digital`).
- UI chrome uses `ui-<control>` (`ui-theme-toggle`).
- Names are lowercase kebab-case.
- Reuse an existing name rather than inventing a near-duplicate (`out-linkedin-footer` when `out-linkedin` already covers that destination).
- Keep existing names unchanged when editing the page.

## How to add an event

1. Confirm the element already exists. Do not invent UI just to create an event.
2. Add `data-goatcounter-click="<name>"` on the clickable element, using the naming rules above.
3. Update the event registry in this file with the real count.
4. Add the name to `REQUIRED_CLICKS` in `scripts/test_analytics.py`.
5. Run `python3 -m unittest discover -s scripts -p 'test_*.py'`.

When removing an event, reverse those steps.

## Honest limits

- GoatCounter totals are not per-visitor sessions, so “tabs per visit” and funnel conversion are approximations from aggregate ratios.
- Ad blockers (Brave, uBlock) block `gc.zgo.at`, so some real visits never appear.
- Bots and headless browsers are filtered.
- Single-page tabs are counted only as click events, not as page views.
- Counts are directional, not exact. Use them to compare weeks and paths, not as a census.
- Never publish these numbers on the site.

## Privacy

GoatCounter sets no cookies. We do not store IP addresses or user identifiers. No consent banner is needed. Do not add identifying query params or personal data to event names or paths. Ref values stay channel-only, as in Tagged links above.
