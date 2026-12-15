(() => {
  const app = document.getElementById('app');
  const nav = document.getElementById('navigation');
  const navToggle = document.getElementById('navigationToggle');
  const count = document.getElementById('navigationCount');
  const input = document.getElementById('documentationSearch');
  const empty = document.getElementById('emptyState');
  const themeToggle = document.getElementById('themeToggle');
  for (const trigger of document.querySelectorAll('.resource-trigger')) {
    const dialog = document.getElementById(trigger.getAttribute('aria-controls'));
    if (!dialog.querySelector('a')) continue;
    trigger.addEventListener('click', () => dialog.showModal());
    trigger.hidden = false;
  }
  const date = document.getElementById('buildDate');
  const locale = document.documentElement.lang;
  const dash = document.documentElement.dataset.dash;
  const minQueryLength = locale === 'zh' || locale === 'ko' ? 2 : 3;
  const editions = document.querySelectorAll('a.edition-link');
  for (const link of editions) {
    link.addEventListener('click', () => {
      try { localStorage.setItem('prompt-and-agent-engineering:language', link.hreflang); } catch {}
    });
  }
  function updateEditionLinks() {
    const target = hashTarget(location.hash);
    const fallback = target?.dataset.editionFallback ||
      target?.closest('article')?.firstElementChild?.dataset.editionFallback;
    for (const link of editions) {
      const needsFallback = fallback && !link.dataset.extraSections?.split(' ').includes(target.id);
      link.hash = needsFallback ? fallback : location.hash;
    }
  }
  updateEditionLinks();
  window.addEventListener('hashchange', updateEditionLinks);
  const fold = text => text.replace(/\s+/gu, ' ').trim().toLocaleLowerCase(locale);
  const links = new Map(Array.from(nav.querySelectorAll('a[href^="#"]'), a => [
    decodeURIComponent(a.hash.slice(1)), a
  ]));

  date.textContent = new Intl.DateTimeFormat(locale, {dateStyle: 'medium', timeStyle: 'long'}).format(new Date(date.dateTime));
  themeToggle.checked = document.documentElement.dataset.theme === 'light';
  themeToggle.addEventListener('change', () => {
    const theme = themeToggle.checked ? 'light' : 'dark';
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem('theme', theme); } catch {}
  });

  // One index serves full-text search, the contents pane, and links into filtered chapters.
  const scopes = [];
  const byHeading = new Map();
  function addScope(element, title, parent, pathNode = null) {
    const link = links.get(title.id);
    const navTitle = link && document.createElement('span');
    const path = pathNode?.textContent || '';
    const scope = {
      element, title, parent, link, navTitle, pathNode, children: [], blocks: [],
      text: fold(title.textContent + ' ' + path + ' ' + (element.dataset.path || ''))
    };
    scopes.push(scope);
    byHeading.set(title, scope);
    if (parent) parent.children.push(scope);
    if (link) {
      link.className = parent ? 'nav-document-button' : 'nav-project-button';
      navTitle.className = 'nav-title';
      navTitle.append(...link.childNodes);
      link.append(navTitle);
      if (!parent) {
        link.parentElement.classList.add('nav-project');
        const label = document.createElement('span');
        label.className = 'nav-path';
        label.textContent = path;
        link.append(label);
      }
    }
    title.tabIndex = -1;
    return scope;
  }

  for (const article of app.querySelectorAll('article')) {
    const elements = Array.from(article.children);
    const title = elements.shift();
    title.className = 'document-title';
    const path = elements.shift();
    // Keep the chapter links outside the last subsection and after the chapter quiz.
    const footer = elements.pop();
    const root = addScope(article, title, null, path);
    root.footer = footer;
    const stack = [{level: 0, scope: root}];

    for (let element of elements) {
      if (/^H[1-6]$/.test(element.tagName)) {
        const level = Number(element.tagName[1]);
        while (stack.at(-1).level >= level) stack.pop();
        const section = document.createElement('section');
        section.className = 'doc-section';
        section.dataset.level = Math.max(1, level - 1);
        element.classList.add('section-heading');
        const parent = stack.at(-1).scope;
        parent.element.append(section);
        section.append(element);
        stack.push({level, scope: addScope(section, element, parent)});
      } else {
        const scope = stack.at(-1).scope;
        if (element.tagName === 'TABLE') {
          const wrap = document.createElement('div');
          wrap.className = 'table-wrap';
          wrap.append(element);
          element = wrap;
        }
        element.classList.add('doc-block');
        scope.element.append(element);
        scope.blocks.push({element, text: fold(element.textContent)});
      }
    }
  }

  for (const code of app.querySelectorAll('pre code[class*="language-"]')) {
    const language = Array.from(code.classList).find(name => name.startsWith('language-')).slice(9);
    if (hljs.getLanguage(language)) hljs.highlightElement(code);
  }

  const checklist = document.getElementById('agent-practice-checklist')?.closest('article');
  if (checklist) {
    const ratings = checklist.querySelectorAll('[data-rating]');
    const table = checklist.querySelector('table');
    const columnLabel = table.tHead.rows[0].cells[2].textContent;
    for (const row of table.tBodies[0].rows) {
      const practice = row.querySelector('[data-practice]');
      const select = document.createElement('select');
      select.className = 'practice-rating';
      select.setAttribute('aria-label', columnLabel + ' ' + dash + ' ' + practice.textContent);
      select.add(new Option(dash, ''));
      for (const rating of ratings) {
        const option = document.createElement('option');
        option.value = rating.dataset.rating;
        option.label = rating.textContent;
        select.add(option);
      }
      // Existing IDs keep the ratings saved when the first link determined the key.
      const key = 'prompt-and-agent-engineering:practice:' + practice.dataset.practice;
      try { select.value = localStorage.getItem(key) || ''; } catch {}
      select.addEventListener('change', () => {
        try { localStorage.setItem(key, select.value); } catch {}
      });
      row.cells[2].append(select);
    }
  }

  // The Markdown stays readable with all topics visible if JavaScript is off.
  const topicFilters = Array.from(app.querySelectorAll('.topic-catalog'), catalog => {
    const all = catalog.querySelector('.topic-toggle-all');
    const expandLabel = all.textContent;
    const groups = Array.from(catalog.querySelectorAll('.topic-category'), block => {
      const details = document.createElement('details');
      const summary = document.createElement('summary');
      summary.textContent = block.querySelector('.admonition-title').textContent;
      summary.dataset.count = block.querySelectorAll('a').length;
      details.className = 'topic-category';
      details.open = true;
      details.append(summary, block.querySelector('ul'));
      block.replaceWith(details);
      return details;
    });
    all.hidden = false;
    const expanded = () => groups.every(group => group.open);
    function updateLabel() {
      all.textContent = expanded() ? all.dataset.collapse : expandLabel;
    }
    updateLabel();
    all.addEventListener('click', () => {
      const open = !expanded();
      for (const group of groups) group.open = open;
    });
    catalog.addEventListener('toggle', updateLabel, true);

    // Reveal matching links during a search, then restore the reader's choices.
    let beforeSearch;
    return searching => {
      if (searching) beforeSearch ??= new Set(groups.filter(group => group.open));
      const hits = groups.filter(group => group.querySelector('mark.search-highlight'));
      all.hidden = hits.length > 0;
      for (const group of groups) {
        group.hidden = hits.length > 0 && !hits.includes(group);
        group.open = hits.length ? !group.hidden : beforeSearch.has(group);
      }
      if (!searching) beforeSearch = null;
    };
  });

  initKnowledgeChecks(scopes, dash);
  const chapters = scopes.filter(scope => !scope.parent);
  for (const chapter of chapters) chapter.element.append(chapter.footer);
  let currentLink = null;
  let scrollFrame = 0;
  function trackPosition() {
    scrollFrame = 0;
    let active = null;
    for (const scope of scopes) {
      if (!scope.link || scope.element.hidden) continue;
      if (scope.title.getBoundingClientRect().top > 24 && active) break;
      active = scope.link;
    }
    if (active === currentLink) return;
    if (currentLink) {
      currentLink.classList.remove('active');
      currentLink.removeAttribute('aria-current');
    }
    nav.querySelector('.active-parent')?.classList.remove('active-parent');
    currentLink = active;
    if (!active) return;
    active.classList.add('active');
    active.setAttribute('aria-current', 'location');
    active.closest('.nav-project')?.querySelector('.nav-project-button')?.classList.add('active-parent');
    if (!nav.hidden) {
      const area = nav.getBoundingClientRect();
      const item = active.getBoundingClientRect();
      if (item.top < area.top || item.bottom > area.bottom) {
        nav.scrollTop += item.top - area.top - (nav.clientHeight - item.height) / 2;
      }
    }
  }
  function queuePosition() {
    if (!scrollFrame) scrollFrame = requestAnimationFrame(trackPosition);
  }
  window.addEventListener('scroll', queuePosition, {passive: true});
  window.addEventListener('resize', queuePosition);
  navToggle.addEventListener('click', () => {
    nav.hidden = !nav.hidden;
    nav.closest('.sidebar').classList.toggle('collapsed', nav.hidden);
    document.body.classList.toggle('navigation-collapsed', nav.hidden);
    navToggle.setAttribute('aria-expanded', String(!nav.hidden));
    navToggle.title = nav.hidden ? navToggle.dataset.expand : navToggle.dataset.collapse;
    navToggle.setAttribute('aria-label', navToggle.title);
    if (!nav.hidden && currentLink) nav.scrollTop = Math.max(0, currentLink.offsetTop - nav.clientHeight / 2);
  });

  // Map phrase matches back to text nodes, including matches across links or syntax tokens.
  function highlight(element, pattern) {
    const matches = Array.from(element.textContent.matchAll(pattern));
    if (!matches.length) return;
    const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    let offset = 0;
    let i = 0;
    for (const node of nodes) {
      const value = node.data;
      const end = offset + value.length;
      let used = 0;
      const fragment = document.createDocumentFragment();
      while (i < matches.length && matches[i].index < end) {
        const match = matches[i];
        const from = Math.max(0, match.index - offset);
        const to = Math.min(value.length, match.index + match[0].length - offset);
        fragment.append(value.slice(used, from));
        const mark = document.createElement('mark');
        mark.className = 'search-highlight';
        mark.textContent = value.slice(from, to);
        fragment.append(mark);
        used = to;
        if (match.index + match[0].length > end) break;
        i++;
      }
      if (used) {
        fragment.append(value.slice(used));
        node.replaceWith(fragment);
      }
      offset = end;
      if (i === matches.length) break;
    }
  }

  const openedBySearch = new Set();
  let query = '';
  let readingPosition = 0;
  let timer = 0;
  function updateCount() {
    const visible = chapters.filter(chapter => !chapter.element.hidden).length;
    count.textContent = query ? visible + ' / ' + chapters.length : chapters.length;
    app.hidden = visible === 0;
    empty.hidden = visible !== 0;
    queuePosition();
  }
  function showScope(scope, visible) {
    scope.element.hidden = !visible;
    if (scope.link) scope.link.parentElement.hidden = !visible;
  }
  function applySearch() {
    const entered = fold(input.value);
    const next = entered.length >= minQueryLength ? entered : '';
    input.closest('.search-panel').classList.toggle('has-text', Boolean(input.value));
    if (next === query) return;
    if (!query) readingPosition = window.scrollY;
    query = next;
    document.body.classList.toggle('search-active', Boolean(query));
    for (const mark of app.querySelectorAll('mark.search-highlight')) {
      const parent = mark.parentNode;
      mark.replaceWith(document.createTextNode(mark.textContent));
      parent.normalize();
    }
    const pattern = new RegExp(query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replaceAll(' ', '\\s+'), 'giu');
    // Decide child visibility first so matching paragraphs keep their ancestor headings.
    for (let i = scopes.length - 1; i >= 0; i--) {
      const scope = scopes[i];
      const titleMatches = Boolean(query) && scope.text.includes(query);
      let visible = !query || titleMatches || scope.children.some(child => !child.element.hidden);
      for (const block of scope.blocks) {
        const matches = !query || block.text.includes(query);
        block.element.hidden = !matches;
        if (matches) {
          visible = true;
          if (query) highlight(block.element, pattern);
        }
      }
      if (titleMatches) {
        highlight(scope.title, pattern);
        if (scope.pathNode) highlight(scope.pathNode, pattern);
      }
      scope.element.classList.toggle('search-title-hit', titleMatches);
      scope.title.classList.toggle('search-expandable', Boolean(query));
      scope.title.tabIndex = query ? 0 : -1;
      if (query) scope.title.title = app.dataset.showSection;
      else scope.title.removeAttribute('title');
      showScope(scope, visible);
    }
    for (const filter of topicFilters) filter(Boolean(query));
    // The topic catalog manages its own state. Restore other examples closed by the reader.
    for (const example of openedBySearch) example.open = false;
    openedBySearch.clear();
    if (query) {
      for (const example of app.querySelectorAll('details:not(.topic-category):not([open]):has(mark.search-highlight)')) {
        example.open = true;
        openedBySearch.add(example);
      }
    }
    updateCount();
    if (!query) window.scrollTo(0, readingPosition);
  }
  input.addEventListener('input', () => {
    clearTimeout(timer);
    timer = setTimeout(applySearch, 80);
  });

  function expand(scope) {
    showScope(scope, true);
    for (const block of scope.blocks) block.element.hidden = false;
    for (const child of scope.children) expand(child);
  }
  function reveal(scope) {
    if (!scope || !query) return;
    expand(scope);
    for (let parent = scope.parent; parent; parent = parent.parent) showScope(parent, true);
    updateCount();
  }
  function hashTarget(hash) {
    if (!hash) return null;
    let id;
    try { id = decodeURIComponent(hash.slice(1)); } catch { return null; }
    return document.getElementById(id);
  }
  function scopeForTarget(target) {
    // Older links may now point to a paragraph inside a merged section.
    const section = target?.closest('.doc-section, article');
    return byHeading.get(section?.firstElementChild);
  }
  document.addEventListener('click', event => {
    if (event.button || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    const link = event.target.closest('a[href^="#"]');
    if (link) {
      reveal(scopeForTarget(hashTarget(link.hash)));
      return;
    }
    const heading = event.target.closest('.document-title, .section-heading');
    if (heading) {
      reveal(byHeading.get(heading));
      if (heading.id) history.replaceState(null, '', '#' + encodeURIComponent(heading.id));
      updateEditionLinks();
    }
  });
  window.addEventListener('hashchange', () => {
    const target = hashTarget(location.hash);
    const scope = scopeForTarget(target);
    if (scope && query) {
      reveal(scope);
      target.scrollIntoView();
    }
  });
  document.addEventListener('keydown', event => {
    if (event.target.closest('dialog[open]')) return;
    const editing = event.target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(event.target.tagName);
    if ((event.key === '/' && !editing && !event.ctrlKey && !event.metaKey && !event.altKey) ||
        (event.key.toLowerCase() === 'k' && (event.ctrlKey || event.metaKey))) {
      event.preventDefault();
      input.focus();
      input.select();
    } else if (event.key === 'Escape' && document.activeElement === input) {
      input.value = '';
      clearTimeout(timer);
      applySearch();
    } else if (query && (event.key === 'Enter' || event.key === ' ') && byHeading.has(event.target)) {
      event.preventDefault();
      reveal(byHeading.get(event.target));
    }
  });
  document.getElementById('backToTop').addEventListener('click', () => {
    document.getElementById('pageTitle').focus({preventScroll: true});
    window.scrollTo({top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'});
  });
  if (location.hash) hashTarget(location.hash)?.scrollIntoView();
  queuePosition();
})();
