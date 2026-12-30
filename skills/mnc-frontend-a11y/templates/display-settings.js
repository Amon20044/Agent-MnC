// MNC display settings. Load it in <head> with a plain <script src>, before the styles, so the page never flashes.
// Then call displaySettings.set({ text: 'large' }), displaySettings.get() and displaySettings.reset() from your panel.
(function (global) {
  var KEY = 'display-settings';
  var CHOICES = { theme: ['auto', 'light', 'dark'], text: ['auto', 'small', 'medium', 'large', 'largest'], reading: ['normal', 'easy'], contrast: ['auto', 'more'], motion: ['auto', 'less'] };
  var root = global.document.documentElement;
  var asks = function (query) { return global.matchMedia(query).matches; };

  function get() {
    var saved = {};
    try { saved = JSON.parse(global.localStorage.getItem(KEY) || '{}') || {}; } catch (error) { saved = {}; }
    var chosen = {};
    for (var name in CHOICES) chosen[name] = CHOICES[name].indexOf(saved[name]) >= 0 ? saved[name] : CHOICES[name][0];
    return chosen;
  }
  function apply() {
    var chosen = get();
    var dark = chosen.theme === 'dark' || (chosen.theme === 'auto' && asks('(prefers-color-scheme: dark)'));
    root.classList.toggle('dark', dark);
    root.style.colorScheme = dark ? 'dark' : 'light';
    root.dataset.text = chosen.text;
    root.dataset.reading = chosen.reading;
    // The device's wish always counts. A person can add to it here, not take it away.
    root.dataset.contrast = chosen.contrast === 'more' || asks('(prefers-contrast: more)') ? 'more' : 'normal';
    root.dataset.motion = chosen.motion === 'less' || asks('(prefers-reduced-motion: reduce)') ? 'less' : 'normal';
  }
  function save(next) {
    try { global.localStorage.setItem(KEY, JSON.stringify(next)); } catch (error) { /* private window: works, but is not remembered */ }
    apply();
  }
  global.displaySettings = {
    choices: CHOICES,
    get: get,
    set: function (change) { save(Object.assign(get(), change)); },
    reset: function () { save({}); },
  };
  ['(prefers-color-scheme: dark)', '(prefers-contrast: more)', '(prefers-reduced-motion: reduce)'].forEach(function (query) { global.matchMedia(query).addEventListener('change', apply); });
  apply();
})(window);
