(function () {
  'use strict';

  function escapeHtml(value) {
    return String(value ?? '')
      .replaceAll('&', '&amp;')
      .replaceAll('<', '&lt;')
      .replaceAll('>', '&gt;')
      .replaceAll('"', '&quot;')
      .replaceAll("'", '&#039;');
  }

  function number(value) {
    return Number.isFinite(Number(value)) ? Number(value) : 0;
  }

  function formatGeneratedAt(value) {
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return 'Unknown';
    return new Intl.DateTimeFormat('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: 'numeric',
      minute: '2-digit',
      timeZoneName: 'short',
    }).format(date);
  }


  function installActivityTab() {
    const section = document.querySelector('[data-product-activity]');
    const tabs = document.querySelector('.tabs');
    if (!section || !tabs) return section;
    if (document.getElementById('tab-building')) return section;

    const button = document.createElement('button');
    button.type = 'button';
    button.id = 'tab-building';
    button.className = 'tab-button';
    button.dataset.tab = 'building';
    button.setAttribute('role', 'tab');
    button.setAttribute('aria-controls', 'panel-building');
    button.setAttribute('aria-selected', 'false');
    button.textContent = 'Building in Public';

    // Inserted right after Product Lab so it reads as a drill-down of
    // that tab rather than sitting after unrelated ones (e.g. Contact).
    const builderButton = document.getElementById('tab-builder');
    if (builderButton) {
      builderButton.insertAdjacentElement('afterend', button);
    } else {
      tabs.appendChild(button);
    }

    const panel = document.createElement('section');
    panel.id = 'panel-building';
    panel.className = 'tab-panel activity-tab-panel';
    panel.setAttribute('role', 'tabpanel');
    panel.setAttribute('aria-labelledby', 'tab-building');

    const panelParent = section.closest('main');
    const footer = panelParent?.querySelector('.footer');
    if (panelParent) panelParent.insertBefore(panel, footer || null);
    panel.appendChild(section);
    section.classList.add('activity-tab-card');

    return section;
  }

  function renderSignal(months) {
    const totals = months.reduce(
      (acc, month) => {
        acc.product += number(month.productImprovements);
        acc.quality += number(month.qualityImprovements);
        acc.releases += number(month.productionReleases);
        return acc;
      },
      { product: 0, quality: 0, releases: 0 },
    );
    const total = totals.product + totals.quality;
    const qualityShare = total ? totals.quality / total : 0;

    let balance;
    if (!total) {
      balance = "It's been quiet lately — no shortage of thinking, just less shipped in this window.";
    } else if (qualityShare >= 0.7) {
      balance =
        'Recent iteration has leaned heavily toward reliability, polish, and paying down complexity — new features ship only once they\'ve earned their place.';
    } else if (qualityShare >= 0.4) {
      balance = 'Recent iteration has been a steady balance of new capability and the reliability work that keeps it trustworthy.';
    } else {
      balance = 'Recent iteration has focused on new capability, with reliability work close behind rather than an afterthought.';
    }

    const cadence = totals.releases
      ? ' It ships in a handful of deliberate, tested releases rather than a constant stream.'
      : '';

    return `${balance}${cadence}`;
  }

  function renderReleaseNotes(data, currentMonth, repository) {
    const notes = Array.isArray(data.latestReleaseNotes)
      ? data.latestReleaseNotes
      : Array.isArray(currentMonth.releaseNotes)
        ? currentMonth.releaseNotes
        : Array.isArray(currentMonth.highlights)
          ? currentMonth.highlights
          : [];

    if (!notes.length) {
      return `<p class="activity-panel-copy">No production release notes have been published in this reporting window yet.</p>`;
    }

    return `<ol class="activity-highlights activity-release-notes activity-ship-list">${notes
      .map((item) => {
        const safeUrl = item.url || `https://github.com/${repository}/pull/${number(item.number)}`;
        return `<li><a href="${escapeHtml(safeUrl)}" target="_blank" rel="noreferrer">${escapeHtml(item.title)}</a></li>`;
      })
      .join('')}</ol>`;
  }

  function render(section, data) {
    const months = Array.isArray(data.months) ? data.months : [];
    const current = data.currentMonth || months.at(-1) || {};

    section.querySelector('[data-activity-signal]').textContent = renderSignal(months);
    section.querySelector('[data-activity-highlights]').innerHTML = renderReleaseNotes(data, current, data.repository);
    section.querySelector('[data-activity-updated]').textContent = `Updated ${formatGeneratedAt(data.generatedAt)}`;
    section.querySelector('[data-activity-status]').hidden = true;
    section.querySelector('[data-activity-content]').hidden = false;
  }


  const installedSection = installActivityTab();

  async function init() {
    const section = installedSection || document.querySelector('[data-product-activity]');
    if (!section) return;

    const status = section.querySelector('[data-activity-status]');
    const url = section.dataset.activityUrl;
    if (!url) {
      status.textContent = 'Product activity URL is not configured.';
      status.classList.add('error');
      return;
    }

    try {
      const response = await fetch(url, { cache: 'no-store', headers: { Accept: 'application/json' } });
      if (!response.ok) throw new Error(`Activity request returned ${response.status}`);
      const data = await response.json();
      if (data.schemaVersion !== 1 || !Array.isArray(data.months)) throw new Error('Unexpected activity data format');
      render(section, data);
    } catch (error) {
      if (String(error.message).includes('404')) {
        console.info('Product activity data has not been generated yet.');
      } else {
        console.error('Unable to load product activity:', error);
      }
      status.textContent = 'Monthly activity is temporarily unavailable.';
      status.classList.add('error');
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, { once: true });
  else init();
})();
