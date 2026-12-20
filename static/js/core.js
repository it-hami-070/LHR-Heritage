// Shared helpers used by every page.
const view = document.getElementById("view");
const dialog = document.getElementById("dialog");

// Turn text into safe HTML so typed text can never run as code.
const esc = (value) => String(value ?? "").replace(/[&<>"']/g,
  (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

// Only allow real web links.
const safeUrl = (url) => (/^https?:\/\//i.test(url || "") ? esc(url) : "#");

async function api(path, method = "GET", body) {
  const options = { method, headers: { "X-LHR": "1" } };
  if (body instanceof FormData) options.body = body;
  else if (body) { options.body = JSON.stringify(body); options.headers["Content-Type"] = "application/json"; }
  const response = await fetch(path, options);
  const data = await response.json().catch(() => ({ message: "Unexpected server error." }));
  if (!response.ok) throw Object.assign(new Error(data.message), { fields: data.errors });
  return data;
}

function toast(message, bad = false) {
  const box = document.getElementById("toast");
  box.textContent = message;
  box.className = "show" + (bad ? " bad" : "");
  clearTimeout(box.timer);
  box.timer = setTimeout(() => (box.className = ""), 3500);
}

function openDialog(html) {
  dialog.innerHTML = `<div class="dialog-body"><button class="btn ghost close" data-close>Close</button>${html}</div>`;
  if (!dialog.open) dialog.showModal();
  dialog.scrollTop = 0;
}

const picture = (filename, alt) =>
  `<img class="arch" src="${filename ? "/media/" + encodeURIComponent(filename) : "/static/images/placeholder.svg"}" alt="${esc(alt)}">`;

const emptyState = (message) => `<div class="empty">${esc(message)}</div>`;

const placeCard = (p) => `
  <button class="card" data-open="places/${p.id}">
    ${picture(p.photo, p.name)}
    <h3>${esc(p.name)}</h3>
    <p>${esc(p.introduction)}</p>
    <p class="meta">${esc(p.construction_date)}</p>
  </button>`;

const recordRow = (type, id, title, text, badges = []) => `
  <button class="row" data-open="${type}/${id}">
    <h3>${esc(title)}</h3>
    <div>${badges.filter(Boolean).map((b) => `<span class="badge">${esc(b)}</span>`).join("")}</div>
    ${text ? `<div>${esc(text)}</div>` : ""}
  </button>`;

const sourceList = (sources) => !sources.length ? "<p>No source has been linked yet.</p>" : sources.map((s) => `
  <div class="source"><b>${esc(s.publisher)}</b>: <a href="${safeUrl(s.url)}" target="_blank" rel="noopener">${esc(s.title)}</a><br>
  Supports: ${esc(s.claim)} <span class="meta">(accessed ${esc(s.access_date)})</span></div>`).join("");

const section = (heading, text) => (text ? `<h3>${heading}</h3><p class="pre">${esc(text)}</p>` : "");

async function showDetail(type, id) {
  const r = await api(`/api/detail/${type}/${id}`);
  let html = "";
  if (type === "places") {
    const credits = r.images.map((i) => `${esc(i.title)}: ${esc(i.author)}, ${esc(i.licence)}
      (<a href="${safeUrl(i.source_url)}" target="_blank" rel="noopener">source</a>)`).join("<br>");
    html = `${picture(r.photo, r.name)}<p class="source">${credits ? "Photo credit: " + credits : "No photograph added yet."}</p>
      <h1>${esc(r.name)}</h1><p class="meta">${esc(r.construction_date)} · ${esc(r.location)}</p>
      <span class="badge">${esc(r.category)}</span><span class="badge">${esc(r.period)}</span>
      ${section("Introduction", r.introduction)}${section("Historical background", r.background)}
      ${section("Architecture", r.architecture)}${section("Why it matters", r.significance)}
      ${section("Facts", r.facts)}${r.notes ? `<p class="note"><b>Where sources differ:</b> ${esc(r.notes)}</p>` : ""}`;
  } else if (type === "stories") {
    html = `<h1>${esc(r.title)}</h1><p><span class="badge">${esc(r.kind)}</span><span class="badge">${esc(r.category)}</span></p>
      <p class="meta">Narrator: ${esc(r.narrator || "Not named")} · ${esc(r.period)} · ${esc(r.location)}<br>
      Recorded: ${esc(r.recorded_date || "Not documented")}<br>Source: ${esc(r.publication)}
      ${r.media_reference ? "<br>Media: " + esc(r.media_reference) : ""}</p><p class="pre">${esc(r.story)}</p>`;
  } else {
    html = `<h1>${esc(r.title)}</h1><p class="meta">${esc(r.date_label)} · ${esc(r.period)}</p>
      <span class="badge ${esc(r.certainty)}">${esc(r.certainty)}</span><p>${esc(r.description)}</p>`;
  }
  openDialog(html + `<h3>Sources</h3>${sourceList(r.sources)}`);
}

document.addEventListener("click", (event) => {
  const opener = event.target.closest("[data-open]");
  if (opener) showDetail(...opener.dataset.open.split("/")).catch((e) => toast(e.message, true));
  if (event.target.closest("[data-close]")) dialog.close();
});
