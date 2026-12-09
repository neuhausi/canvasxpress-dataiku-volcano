/* Paste into the webapp "JavaScript" editor panel */
(function () {
  var cx = null;
  var statusEl = document.getElementById('cx-status');

  function setStatus(msg) { statusEl.textContent = msg || ''; }

  function render(payload) {
    if (cx) { cx.destroy(); cx = null; }   // avoid stale draws on reload
    cx = new CanvasXpress('cx', payload.data, payload.config);
  }

  function loadAndRender() {
    var fc = encodeURIComponent(document.getElementById('cx-fc').value || '1');
    var p  = encodeURIComponent(document.getElementById('cx-p').value || '0.05');
    setStatus('Loading…');

    // getWebAppBackendUrl is injected into the webapp JS scope by Dataiku.
    fetch(getWebAppBackendUrl('/chart-data') + '?fc=' + fc + '&p=' + p)
      .then(function (r) {
        if (!r.ok) { throw new Error('backend ' + r.status); }
        return r.json();
      })
      .then(function (payload) {
        if (payload.error) { throw new Error(payload.error); }
        render(payload);
        setStatus(payload.nrows + ' genes');
      })
      .catch(function (e) {
        setStatus('Error: ' + e.message);
        console.error('[cx-volcano]', e);
      });
  }

  document.getElementById('cx-reload').addEventListener('click', loadAndRender);
  loadAndRender();
})();
