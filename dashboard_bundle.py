"""Bundle the existing HTML/CSS/JavaScript dashboard for Streamlit.

No external frontend server, CDN, separate data upload, or model retraining is
required. The app's trusted local assets are embedded into the iframe.
"""
from __future__ import annotations

import base64
import json
import mimetypes
import re
from pathlib import Path


def _data_url(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def _json(value: object) -> str:
    # Avoid accidentally terminating an HTML script element.
    return json.dumps(value, ensure_ascii=True).replace("</", "<\\/")


def _read(root: Path, name: str) -> str:
    return (root / name).read_text(encoding="utf-8")


def build_dashboard(root: Path) -> str:
    """Return trusted, self-contained HTML for st.iframe."""
    html = _read(root, "index.html")
    css = _read(root, "portal.css")
    portal = _read(root, "portal.js")
    processing = _read(root, "research-upload.js")

    # Inline the research dashboard's original graphical assets. Preserve the
    # original research interactions and numbers, not a simplified imitation.
    research = _read(root, "research.html")
    research = re.sub(
        r'src="(assets/[^"]+)"',
        lambda match: f'src="{_data_url(root / match.group(1))}"',
        research,
    )
    research = research.replace('href="index.html#research"', 'href="#" id="returnToPortal"')
    research = research.replace(
        "</body>",
        """<script>
document.getElementById("returnToPortal")?.addEventListener("click", (event) => {
  event.preventDefault();
  window.parent.postMessage({type: "breast-insights-close-research"}, "*");
});
</script></body>""",
    )

    # Repository data are embedded as text. Override only the two exact
    # paths used by our own application, rather than reaching a site URL.
    bundle = {
        "model.json": _read(root, "model.json"),
        "wdbc_benchmark.csv": _read(root, "wdbc_benchmark.csv"),
    }
    bootstrap = """
<script>
const breastInsightsAssets = __BUNDLE__;
const originalFetch = globalThis.fetch.bind(globalThis);
globalThis.fetch = function(resource, options) {
  const key = typeof resource === "string" ? resource : "";
  if (Object.prototype.hasOwnProperty.call(breastInsightsAssets, key)) {
    return Promise.resolve(new Response(breastInsightsAssets[key], {
      status: 200,
      headers: {"Content-Type": key.endsWith(".json") ? "application/json" : "text/csv"}
    }));
  }
  return originalFetch(resource, options);
};
</script>
""".replace("__BUNDLE__", _json(bundle))

    # The original standalone study is opened as an in-app view so the
    # doctor's browser session, including CSV results, is not discarded.
    research_b64 = base64.b64encode(research.encode("utf-8")).decode("ascii")
    modal = """
<style>
#studyOverlay[hidden]{display:none!important}
#studyOverlay{position:fixed;inset:0;z-index:9999;background:#f3f6f8;display:flex;flex-direction:column}
#studyToolbar{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 16px;background:#173d42;color:white;flex-shrink:0}
#studyToolbar strong{font-size:14px}
#studyClose{background:white;color:#173d42;border:0;border-radius:8px;padding:8px 12px;font-size:14px;font-weight:650;cursor:pointer}
#studyFrame{border:0;flex:1;width:100%;min-height:0;background:#f3f6f8}
</style>
<div id="studyOverlay" hidden role="dialog" aria-modal="true" aria-label="Original WDBC Study">
  <div id="studyToolbar"><strong>Breast Insights · Group 3 | Original WDBC Study</strong><button id="studyClose" type="button">Close Study Dashboard</button></div>
  <iframe id="studyFrame" title="Original WDBC Study Dashboard"></iframe>
</div>
<script>
(function() {
  const encoded = "__RESEARCH_B64__";
  const template = "__TEMPLATE_B64__";
  const openBtn = document.querySelector('a[href="research.html"]');
  const overlay = document.getElementById('studyOverlay');
  const frame = document.getElementById('studyFrame');
  const close = document.getElementById('studyClose');
  let previousFocus = null;
  function closeStudy() {
    overlay.hidden = true;
    document.body.style.overflow = "";
    if (previousFocus) previousFocus.focus();
  }
  openBtn?.addEventListener('click', (event) => {
    event.preventDefault();
    previousFocus = document.activeElement;
    if (!frame.hasAttribute('srcdoc')) {
      frame.srcdoc = new TextDecoder().decode(Uint8Array.from(atob(encoded), c => c.charCodeAt(0)));
    }
    overlay.hidden = false;
    document.body.style.overflow = "hidden";
    close.focus();
  });
  close.addEventListener('click', closeStudy);
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && !overlay.hidden) closeStudy();
  });
  window.addEventListener('message', (event) => {
    if (event.source === frame.contentWindow && event.data?.type === "breast-insights-close-research") closeStudy();
  });
  document.querySelector('a[href="clinical_template.csv"]')?.addEventListener('click', (event) => {
    event.preventDefault();
    const text = new TextDecoder().decode(Uint8Array.from(atob(template), c => c.charCodeAt(0)));
    downloadText('clinical_template.csv', text);
  });
})();
</script>
"""
    modal = modal.replace("__RESEARCH_B64__", research_b64).replace(
        "__TEMPLATE_B64__",
        base64.b64encode((root / "clinical_template.csv").read_bytes()).decode("ascii"),
    )

    # Inline only the trusted local CSS and scripts. No patient data is
    # injected into HTML by Python.
    html = html.replace('<link rel="stylesheet" href="portal.css">', f"<style>{css}</style>")
    html = html.replace(
        '<script src="portal.js"></script><script src="research-upload.js"></script>',
        bootstrap + f"<script>{portal}</script><script>{processing}</script>" + modal,
    )
    html = html.replace(
        "Opens separately to keep current dataset session intact.",
        "Opens within the dashboard while keeping the current dataset session intact.",
    )
    return html
