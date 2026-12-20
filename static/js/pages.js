// One function per page of the archive.
const pages = {};

pages.home = async () => {
  const d = await api("/api/dashboard");
  view.innerHTML = `
    <header class="hero">
      <h1>LHR Heritage</h1>
      <p>Welcome. Lahore’s story is written in Mughal brick and tile, in Sikh and British-era layers,
      and in the memories of families who crossed into the city in 1947. Explore the places,
      follow the timeline and read documented memories.</p>
      <a class="btn gold" href="#/places">Explore places</a> <a class="btn gold" href="#/stories">Read oral histories</a>
      <p class="byline">Project by Hamza Asif</p>
    </header>
    <div class="stats">${Object.entries(d.stats).map(([k, v]) => `<div class="stat"><b>${v}</b>${esc(k)}</div>`).join("")}</div>
    <h2>Featured places</h2><div class="grid">${d.featured.map(placeCard).join("")}</div>
    <h2>Recently added</h2><div class="list">${d.recent.map((r) =>
      recordRow(r.type, r.id, r.title, "", [{ places: "Place", stories: "Oral history", events: "Timeline" }[r.type]])).join("")}</div>
    <footer class="site-footer">LHR Heritage · Project by <b>Hamza Asif</b></footer>`;
};

pages.places = async () => {
  const places = await api("/api/places");
  const categories = [...new Set(places.map((p) => p.category).filter(Boolean))].sort();
  view.innerHTML = `<h1>Historical places</h1><p class="lead">Select a place to read its history and sources.</p>
    <div class="toolbar"><select id="cat" aria-label="Category"><option value="">All categories</option>
    ${categories.map((c) => `<option>${esc(c)}</option>`).join("")}</select></div><div class="grid" id="cards"></div>`;
  const draw = (category) => {
    const shown = places.filter((p) => !category || p.category === category);
    document.getElementById("cards").innerHTML = shown.length ? shown.map(placeCard).join("") : emptyState("No places yet. Add one under Manage archive.");
  };
  document.getElementById("cat").onchange = (e) => draw(e.target.value);
  draw("");
};

pages.timeline = async () => {
  const periods = await api("/api/timeline");
  view.innerHTML = `<h1>Timeline of Lahore</h1><p class="lead">Each date is marked Documented, Approximate or Disputed.</p>` +
    periods.map((p) => `<h2>${esc(p.name)} <span class="meta">${esc(p.date_range)}</span></h2><div class="period">
      ${p.events.map((e) => `<div class="event"><time>${esc(e.date_label)}</time><span class="badge ${esc(e.certainty)}">${esc(e.certainty)}</span>
        <h3>${esc(e.title)}</h3><p>${esc(e.description)}</p><button class="btn ghost" data-open="events/${e.id}">View source</button></div>`).join("")
        || "<p>No events recorded for this period yet.</p>"}</div>`).join("");
};

pages.stories = async () => {
  const stories = await api("/api/stories");
  view.innerHTML = `<h1>Oral histories</h1>
    <p class="lead">Memories of Lahore and of the journey to it. Published accounts are summarised in our own words and
    linked to the original. Some describe violence during Partition.</p>
    ${document.body.dataset.readOnly === "1" ? "" : '<p><a class="btn gold" href="#/manage/stories/new">Add an oral history</a></p>'}
    <div class="list">${stories.map((s) => recordRow("stories", s.id, s.title,
      s.story.slice(0, 160) + "…", [s.narrator, s.kind, s.category])).join("") || emptyState("No oral histories yet.")}</div>`;
};

pages.search = async (initial = "") => {
  const meta = await api("/api/meta");
  const options = (items) => items.map((i) => `<option value="${i.id}">${esc(i.label)}</option>`).join("");
  view.innerHTML = `<h1>Search and discover</h1>
    <form id="filters" class="toolbar">
      <input type="search" name="q" placeholder="Try: tile work, 1947, mosque" aria-label="Keywords" value="${esc(initial)}">
      <select name="type" aria-label="Record type"><option value="">All records</option><option value="places">Places</option>
        <option value="stories">Oral histories</option><option value="events">Timeline</option></select>
      <select name="period" aria-label="Period"><option value="">All periods</option>${options(meta.refs.periods)}</select>
      <select name="category" aria-label="Category"><option value="">All categories</option>${options(meta.refs.categories)}</select>
      <select name="sort" aria-label="Sort by"><option value="relevance">Most relevant</option><option value="title">Title A-Z</option>
        <option value="newest">Newest added</option></select>
      <button type="reset" class="btn ghost">Clear search</button>
    </form><p id="count" class="meta"></p><div class="list" id="results"></div>`;
  const form = document.getElementById("filters");
  let latest = 0;
  const run = async () => {
    const ticket = ++latest;
    const results = await api("/api/search?" + new URLSearchParams(new FormData(form)));
    if (ticket !== latest || !form.isConnected) return;  // a newer search is on the way
    document.getElementById("count").textContent = `${results.length} result${results.length === 1 ? "" : "s"}`;
    document.getElementById("results").innerHTML = results.map((r) =>
      recordRow(r.type, r.id, r.title, r.summary.length < 180 ? r.summary : r.summary + "…", [r.period, r.category])).join("")
      || emptyState("Nothing matched. Try fewer words or clear the filters.");
  };
  form.oninput = run;
  form.onsubmit = (e) => { e.preventDefault(); run(); };
  form.onreset = () => setTimeout(() => { form.q.value = ""; run(); });
  await run();
};

pages.gallery = async () => {
  const images = await api("/api/gallery");
  const sections = [...new Set(images.map((i) => i.gallery_section))];
  view.innerHTML = `<h1>Image gallery</h1>` + (images.length ? sections.map((name) => `<h2>${esc(name)}</h2><div class="grid">
    ${images.filter((i) => i.gallery_section === name).map((i) => `<button class="card" data-image="${i.id}">
      ${picture(i.filename, i.title)}<h3>${esc(i.title)}</h3><p class="meta">${esc(i.author)} · ${esc(i.licence)}</p></button>`).join("")}</div>`).join("")
    : emptyState(document.body.dataset.readOnly === "1"
      ? "No photographs have been published yet. Please check back later."
      : "No photographs yet. Run download_photos.bat once (see the guide), or use Manage archive > Add picture to upload your own JPG or PNG."));
  view.querySelectorAll("[data-image]").forEach((card) => (card.onclick = () => {
    const i = images.find((x) => x.id == card.dataset.image);
    openDialog(`<img src="/media/${encodeURIComponent(i.filename)}" alt="${esc(i.title)}"><h2>${esc(i.title)}</h2>
      <p>${esc(i.description)}</p><p class="source">Creator: ${esc(i.author || "Not stated")}<br>Licence: ${esc(i.licence)}<br>
      Original: <a href="${safeUrl(i.source_url)}" target="_blank" rel="noopener">${esc(i.source_url || "Not given")}</a></p>`);
  }));
};

pages.references = async () => {
  const sources = await api("/api/references");
  view.innerHTML = `<h1>Sources and references</h1>
    <p class="lead">Every researched record links to the page that supports it. Wikipedia is used as a secondary
    reference; check important claims against institutional sources before quoting them.</p>` +
    sources.map((s) => `<div class="event"><h3><a href="${safeUrl(s.url)}" target="_blank" rel="noopener">${esc(s.title)}</a></h3>
      <p class="meta">${esc(s.publisher)} · accessed ${esc(s.access_date)}</p><p class="source">${esc(s.url)}</p>
      <details><summary>${s.claims.length} supported claim(s)</summary><ul>
      ${s.claims.map((c) => `<li><b>${esc(c.record)}</b>: ${esc(c.claim)}</li>`).join("")}</ul></details></div>`).join("");
};
