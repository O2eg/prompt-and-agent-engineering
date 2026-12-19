function initLearnedShimmer() {
  const motion = matchMedia('screen and (prefers-reduced-motion: no-preference) and (forced-colors: none)');
  const visible = new Set();
  const cyclesPerSecond = 3 / 5;
  let frame = 0, lastTime = null, phase = 0;
  let elapsed = 0, duration = 0, startSpeed = 1, targetSpeed = 1;
  let direction = Math.random() < .5 ? 1 : -1;

  function advance(time) {
    const dt = lastTime === null ? 0 : Math.min((time - lastTime) / 1000, .1);
    lastTime = time;
    if (elapsed >= duration) {
      direction = -direction;
      duration = 1.4 + Math.random() * 2.2;
      startSpeed = targetSpeed;
      targetSpeed = .5 + Math.random() * 1.5;
      elapsed = 0;
    }
    elapsed = Math.min(duration, elapsed + dt);
    const t = elapsed / duration;
    const blend = t * t * (3 - 2 * t);
    const speed = startSpeed + (targetSpeed - startSpeed) * blend;
    // The gradient repeats every tile, so wrapping its position is visually seamless.
    phase = (1 + phase + direction * speed * cyclesPerSecond * dt) % 1;
    for (const element of visible) element.style.setProperty('--shimmer-phase', phase);
    frame = requestAnimationFrame(advance);
  }

  function sync() {
    if (motion.matches && !document.hidden && visible.size) {
      if (!frame) frame = requestAnimationFrame(advance);
    } else {
      cancelAnimationFrame(frame);
      frame = 0;
      lastTime = null;
    }
  }

  const observer = new IntersectionObserver(entries => {
    for (const {target, isIntersecting} of entries) {
      if (isIntersecting && target.classList.contains('topic-learned')) visible.add(target);
      else visible.delete(target);
    }
    sync();
  });
  motion.addEventListener('change', sync);
  document.addEventListener('visibilitychange', sync);
  return function setLearned(element, learned) {
    element.classList.toggle('topic-learned', learned);
    if (learned) observer.observe(element);
    else {
      observer.unobserve(element);
      visible.delete(element);
      element.style.removeProperty('--shimmer-phase');
      sync();
    }
  };
}

function initKnowledgeChecks(scopes, dash) {
  const separator = ' ' + dash + ' ';
  const setLearned = initLearnedShimmer();
  const {sections, questions, previousKeys} = JSON.parse(document.getElementById('knowledgeBank').textContent);
  const dialog = document.getElementById('knowledgeDialog');
  const form = dialog.querySelector('form');
  const fields = form.querySelector('.knowledge-questions');
  const feedback = form.querySelector('.knowledge-feedback');
  const footer = form.querySelector('.knowledge-footer');
  const labels = dialog.dataset;
  const progress = document.getElementById('learningProgress');
  const trainerToggle = document.getElementById('trainerToggle');
  const trainerDialog = document.getElementById('trainerDialog');
  const bar = progress.querySelector('progress');
  const count = progress.querySelector('.progress-count');
  const mistakesTotal = document.getElementById('mistakesTotal');
  const mistakesBySection = new Map();
  let bookMistakes = 0;
  const progressHint = document.getElementById('progressHint');
  for (const event of ['pointerenter', 'focus']) {
    progress.addEventListener(event, () => progress.classList.remove('hint-dismissed'));
  }
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && progress.matches(':hover, :focus')) progress.classList.add('hint-dismissed');
  });
  bar.max = Object.values(sections).filter(refs => refs !== null).length;
  let coreTotal = 0;
  let coreCompleted = 0;
  function showProgress(completed) {
    bar.value = completed;
    count.textContent = progress.dataset.summary
      .replace('{completed}', completed).replace('{total}', bar.max)
      .replace('{coreCompleted}', coreCompleted).replace('{coreTotal}', coreTotal);
  }
  const prefix = 'prompt-and-agent-engineering:knowledge:v1:';
  const trainerKey = 'prompt-and-agent-engineering:trainer-disabled';
  const mistakeLimit = 3;
  const cooldownMs = 60_000;
  const panels = new Map();
  const memory = new Map();
  let active = '';
  let reviewing = false;
  let storageAvailable = true;
  let trainerDisabled = false;

  function storageUnavailable() {
    storageAvailable = false;
    progressHint.textContent = labels.unsaved;
  }

  function isTrainerDisabled() {
    if (storageAvailable) {
      try { return localStorage.getItem(trainerKey) === '1'; }
      catch { storageUnavailable(); }
    }
    return trainerDisabled;
  }

  function read(id) {
    if (storageAvailable) {
      try {
        const raw = localStorage.getItem(prefix + id);
        const state = raw ? JSON.parse(raw) || {} : {};
        memory.set(id, state);
        return state;
      } catch (error) {
        if (error.name === 'SecurityError') storageUnavailable();
        // Keep the current session usable if the browser blocks storage or the record is damaged.
      }
    }
    return memory.get(id) || {};
  }

  function isCorrect(expected, selected) {
    return Array.isArray(selected) && selected.length === expected.length &&
      expected.every(index => selected.includes(index));
  }

  function passed(id, state) {
    if (state.passed !== true) return false;
    if (sections[id].every(ref => isCorrect(questions[ref].answers, state.answers?.[ref]))) return true;
    // A completed check from the previous edition keeps its credit under its original key.
    return (previousKeys[id] || []).some(key =>
      Object.entries(key).every(([ref, answers]) => isCorrect(answers, state.answers?.[ref])));
  }

  function lifetimeMistakes(state) {
    if (Number.isSafeInteger(state.totalMistakes) && state.totalMistakes >= 0) return state.totalMistakes;
    // Older records retain mistake counts for drafts and a cooldown marker for failed attempts.
    const draft = Number.isSafeInteger(state.mistakes) && state.mistakes > 0 ? state.mistakes : 0;
    return draft + (state.cooldownUntil > 0 ? mistakeLimit : 0);
  }

  // Serialize resets with attempts from every section, including drafts in other tabs.
  function withKnowledgeLock(commit) {
    if (storageAvailable && navigator.locks) {
      navigator.locks.request(prefix, commit).catch(error => {
        if (error.name === 'SecurityError') commit();
        else throw error;
      });
    } else commit();
  }

  function updateAttempt(id, change) {
    withKnowledgeLock(() => {
      if (trainerDisabled || isTrainerDisabled()) return;
      const current = read(id);
      const locked = current.cooldownUntil > Date.now();
      if (!locked && !passed(id, current)) {
        const next = change(current);
        memory.set(id, next);
        try { localStorage.setItem(prefix + id, JSON.stringify(next)); }
        catch { storageUnavailable(); }
      }
      updatePanel(id);
    });
  }

  function updatePanel(id) {
    const state = trainerDisabled ? {} : read(id);
    const total = lifetimeMistakes(state);
    const previous = mistakesBySection.get(id) || 0;
    if (total !== previous) {
      bookMistakes += total - previous;
      mistakesBySection.set(id, total);
      mistakesTotal.textContent = String(bookMistakes);
    }
    const panel = panels.get(id);
    if (!panel) return;
    panel.element.hidden = trainerDisabled;
    const {name, title, navTitle, button, review, status, note} = panel;
    clearTimeout(panel.timer);
    const done = passed(id, state);
    if (done !== title.classList.contains('topic-learned')) {
      setLearned(title, done);
      if (navTitle) setLearned(navTitle, done);
      const change = done ? 1 : -1;
      if (panel.core) coreCompleted += change;
      showProgress(bar.value + change);
    }
    const remaining = (state.cooldownUntil || 0) - Date.now();
    const locked = remaining > 0;
    let buttonText = labels.start;
    if (locked) {
      const seconds = Math.ceil(remaining / 1000);
      const time = Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0');
      buttonText = labels.countdown.replace('{time}', time);
      panel.timer = setTimeout(() => updatePanel(id), remaining - (seconds - 1) * 1000);
    }
    button.textContent = buttonText;
    button.setAttribute('aria-label', buttonText + separator + name);
    button.hidden = done;
    button.disabled = locked;
    status.hidden = !done;
    review.hidden = !done;
    note.hidden = !locked && (storageAvailable || !done);
    note.textContent = locked ? labels.locked : labels.unsaved;
    if (dialog.open && active === id && (locked || done !== reviewing)) {
      dialog.close();
      (locked ? note : done ? status : button).focus({preventScroll: true});
    }
  }

  function answerOrder(count) {
    const order = Array.from({length: count}, (_, i) => i);
    for (let i = count - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [order[i], order[j]] = [order[j], order[i]];
    }
    return order;
  }

  function lessonHeading(scope, ref) {
    for (const child of scope.children) {
      const heading = lessonHeading(child, ref);
      if (heading) return heading;
    }
    return sections[scope.title.id]?.includes(ref) ? scope.title : null;
  }

  // Editions can revise examples at different times. Only drafts depend on the
  // exact options shown; completed checks still use the shared question IDs.
  function draftKey(ref) {
    const revision = questions[ref].draftRevision;
    return revision ? ref.replace(/-v\d+$/, '') + '-v' + revision : ref;
  }

  function draftState(answers, graded) {
    return {
      answers: Object.fromEntries(Object.entries(answers).map(([ref, choice]) => [draftKey(ref), choice])),
      graded: graded.map(draftKey)
    };
  }

  // Only render explicit inline code. Examples containing HTML stay literal text.
  function quizText(text) {
    if (!text.includes('`')) return document.createTextNode(text);
    const span = document.createElement('span');
    const parts = text.split(/`([^`\n]+)`/);
    for (const [index, part] of parts.entries()) {
      if (index % 2 === 0) {
        span.append(part);
      } else {
        const code = document.createElement('code');
        code.textContent = part;
        span.append(code);
      }
    }
    return span;
  }

  function openQuiz(scope, review = false) {
    if (trainerDisabled) return;
    const id = scope.title.id;
    const title = scope.title.textContent;
    const state = read(id);
    if (passed(id, state) !== review || state.cooldownUntil > Date.now()) {
      updatePanel(id);
      return;
    }
    active = id;
    reviewing = review;
    footer.hidden = review;
    document.getElementById('knowledgeTitle').textContent = review ? labels.review + separator + title : title;
    fields.replaceChildren();
    feedback.textContent = '';
    for (const [number, ref] of sections[id].entries()) {
      const {prompt, options, answers} = questions[ref];
      const field = document.createElement('fieldset');
      field.dataset.ref = ref;
      const legend = document.createElement('legend');
      legend.append((number + 1) + '. ', quizText(prompt));
      const hint = document.createElement('p');
      hint.className = 'knowledge-hint';
      hint.textContent = review ? labels.solution : answers.length === 1 ? labels.single : labels.multiple;
      field.append(legend, hint);
      const key = draftKey(ref);
      const selected = review ? answers : (state.answers?.[key] || []);
      for (const index of answerOrder(options.length)) {
        const label = document.createElement('label');
        const input = document.createElement('input');
        input.type = answers.length === 1 ? 'radio' : 'checkbox';
        input.name = ref;
        input.value = String(index);
        input.checked = Array.isArray(selected) && selected.includes(index);
        input.disabled = review;
        label.append(input, quizText(options[index]));
        field.append(label);
      }
      const result = document.createElement('p');
      result.className = 'knowledge-result';
      result.id = 'question-result-' + number;
      const help = document.createElement('p');
      help.className = 'knowledge-help';
      help.id = 'question-help-' + number;
      help.hidden = true;
      if (questions[ref].explanation) help.append(quizText(questions[ref].explanation), ' ');
      const link = document.createElement('a');
      const heading = lessonHeading(scope, ref);
      link.href = '#' + encodeURIComponent(heading.id);
      link.textContent = heading === scope.title ? labels.lesson : labels.lesson + separator + heading.textContent;
      link.addEventListener('click', () => dialog.close());
      help.append(link);
      field.setAttribute('aria-describedby', result.id + ' ' + help.id);
      field.append(result);
      field.append(help);
      fields.append(field);
      // Older drafts stored the last submitted nonempty choice as a comma-separated key.
      const graded = Array.isArray(state.graded) ? state.graded.includes(key) :
        Array.isArray(selected) && state.previousChoices?.[key] === selected.join(',');
      if (review || graded) gradeField(field, selected);
    }
    if (!review) summarizeFeedback();
    dialog.showModal();
    fields.scrollTop = 0;
  }

  for (const scope of scopes) {
    const {title, navTitle, element} = scope;
    const id = title.id;
    if (sections[id] === null) continue;
    const panel = document.createElement('div');
    panel.className = 'knowledge-panel';
    const caption = document.createElement('span');
    const name = title.textContent;
    caption.textContent = name;
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'knowledge-action';
    button.setAttribute('aria-haspopup', 'dialog');
    button.addEventListener('click', () => openQuiz(scope));
    const status = document.createElement('strong');
    status.textContent = labels.done;
    status.tabIndex = -1;
    const review = document.createElement('button');
    review.type = 'button';
    review.className = 'knowledge-review';
    review.textContent = labels.review;
    review.setAttribute('aria-label', labels.review + separator + name);
    review.setAttribute('aria-haspopup', 'dialog');
    review.addEventListener('click', () => openQuiz(scope, true));
    const note = document.createElement('small');
    note.tabIndex = -1;
    panel.append(caption, button, status, review, note);
    element.append(panel);
    const core = element.closest('article').dataset.track === 'core';
    if (core) coreTotal++;
    panels.set(id, {element: panel, core, name, title, navTitle, button, review, status, note});
  }
  showProgress(0);

  function refreshTrainer(disabled = isTrainerDisabled()) {
    trainerDisabled = disabled;
    progress.hidden = disabled;
    trainerToggle.textContent = disabled ? trainerToggle.dataset.enable : trainerToggle.dataset.disable;
    trainerToggle.setAttribute('aria-haspopup', disabled ? 'false' : 'dialog');
    if (disabled) {
      trainerDialog.close();
      dialog.close();
      fields.replaceChildren();
      feedback.textContent = '';
      active = '';
      memory.clear();
    }
    // Include retired quizzes, whose mistakes also contribute to the total.
    Object.keys(sections).forEach(updatePanel);
  }

  function setTrainerDisabled(disable) {
    withKnowledgeLock(() => {
      try {
        if (disable) {
          for (const key of Object.keys(localStorage)) {
            if (key.startsWith(prefix)) localStorage.removeItem(key);
          }
          localStorage.setItem(trainerKey, '1');
        } else localStorage.removeItem(trainerKey);
      } catch { storageUnavailable(); }
      refreshTrainer(disable);
    });
  }

  trainerToggle.addEventListener('click', () => {
    if (trainerDisabled) setTrainerDisabled(false);
    else trainerDialog.showModal();
  });
  trainerDialog.addEventListener('submit', event => {
    if (event.submitter?.value === 'disable') setTrainerDisabled(true);
  });
  refreshTrainer();
  trainerToggle.closest('.trainer-controls').hidden = false;

  function selectedAnswers() {
    return Object.fromEntries(Array.from(fields.children, field => [
      field.dataset.ref,
      Array.from(field.querySelectorAll('input:checked'), input => Number(input.value)).sort((a, b) => a - b)
    ]));
  }

  function clearResult(field) {
    for (const label of field.querySelectorAll('label[data-result]')) {
      delete label.dataset.result;
      label.querySelector('.answer-mark').remove();
    }
    const result = field.querySelector('.knowledge-result');
    delete result.dataset.result;
    result.textContent = '';
    field.querySelector('.knowledge-help').hidden = true;
  }

  function gradeField(field, selected) {
    clearResult(field);
    const ref = field.dataset.ref;
    const expected = questions[ref].answers;
    let hasWrongChoice = false;
    for (const input of field.querySelectorAll('input:checked')) {
      const correct = expected.includes(Number(input.value));
      if (!correct) hasWrongChoice = true;
      const label = input.closest('label');
      label.dataset.result = correct ? 'correct' : 'incorrect';
      const mark = document.createElement('span');
      mark.className = 'answer-mark';
      mark.setAttribute('role', 'img');
      mark.setAttribute('aria-label', correct ? labels.correct : labels.incorrect);
      mark.textContent = correct ? '✓' : '✕';
      label.append(mark);
    }
    const correct = isCorrect(expected, selected);
    const result = field.querySelector('.knowledge-result');
    result.dataset.result = correct ? 'correct' : selected.length ? 'incorrect' : 'missing';
    if (correct) result.textContent = labels.correct;
    else if (!selected.length) result.textContent = labels.missing;
    else result.textContent = hasWrongChoice ? labels.incorrect : labels.incomplete;
    field.querySelector('.knowledge-help').hidden = !(reviewing || (!correct && selected.length));
    return correct;
  }

  function summarizeFeedback() {
    const missing = fields.querySelector('.knowledge-result[data-result="missing"]');
    const incorrect = fields.querySelector('.knowledge-result[data-result="incorrect"]');
    feedback.dataset.result = incorrect ? 'incorrect' : 'missing';
    feedback.textContent = missing && incorrect ? labels.mixed : missing ? labels.unanswered : incorrect ? labels.summary : '';
  }

  form.addEventListener('change', event => {
    const field = event.target.closest('fieldset');
    if (!field) return;
    clearResult(field);
    summarizeFeedback();
    const answers = selectedAnswers();
    const graded = Array.from(fields.children).filter(f => f.querySelector('.knowledge-result[data-result]'))
      .map(f => f.dataset.ref);
    updateAttempt(active, state => ({...state, ...draftState(answers, graded), passed: false}));
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    if (reviewing) return;
    const answers = selectedAnswers();
    const wrong = new Set();
    let firstError;
    for (const field of fields.children) {
      const ref = field.dataset.ref;
      const correct = gradeField(field, answers[ref]);
      if (!correct) {
        if (!firstError) firstError = field;
        if (answers[ref].length) wrong.add(ref);
      }
    }
    if (firstError) {
      summarizeFeedback();
      firstError.querySelector('input').focus();
    }
    updateAttempt(active, state => {
      const previousChoices = {...state.previousChoices};
      let added = 0;
      for (const [ref, selected] of Object.entries(answers)) {
        if (!selected.length) continue;
        const choice = selected.join(',');
        const key = draftKey(ref);
        if (wrong.has(ref) && previousChoices[key] !== choice) added++;
        previousChoices[key] = choice;
      }
      const totalMistakes = lifetimeMistakes(state) + added;
      const mistakes = (state.mistakes || 0) + added;
      if (mistakes >= mistakeLimit) return {totalMistakes, cooldownUntil: Date.now() + cooldownMs};
      if (firstError) return {totalMistakes, ...draftState(answers, Object.keys(answers)), mistakes, previousChoices};
      return {totalMistakes, answers, passed: true};
    });
  });
  dialog.querySelector('.knowledge-close').addEventListener('click', () => dialog.close());
  window.addEventListener('storage', event => {
    if (event.key === null || event.key === trainerKey) refreshTrainer();
    else if (!trainerDisabled && event.key.startsWith(prefix)) {
      const id = event.key.slice(prefix.length);
      if (Object.hasOwn(sections, id)) updatePanel(id);
    }
  });
  window.addEventListener('pageshow', event => {
    if (event.persisted) refreshTrainer();
  });
}
