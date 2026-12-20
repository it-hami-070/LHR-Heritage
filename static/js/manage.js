// Archive management (add, edit, delete) and page navigation.
pages.manage = async (key = "places", action) => {
  const meta = await api("/api/meta");
  if (!meta.entities[key]) key = "places";
  const entity = meta.entities[key];
  const records = await api(`/api/records/${key}`);
  view.innerHTML = `<h1>Manage archive</h1>
    <div class="toolbar"><select id="type" aria-label="Record type">${Object.entries(meta.entities).map(([k, e]) =>
      `<option value="${k}" ${k === key ? "selected" : ""}>${esc(e.label)}</option>`).join("")}</select>
    <input type="search" id="filter" placeholder="Search these records" aria-label="Search these records">
    <button class="btn gold" id="add">Add new</button>
    <button class="btn" id="add-pic">Add picture</button></div><div id="table"></div>`;

  const draw = () => {
    const words = document.getElementById("filter").value.toLowerCase();
    const shown = records.filter((r) => Object.values(r).join(" ").toLowerCase().includes(words));
    document.getElementById("table").innerHTML = shown.length ? `<table>${shown.map((r) => `<tr>
      <td>${esc(String(r[entity.title]).slice(0, 110))}</td>
      <td><button class="btn ghost" data-edit="${r.id}">Edit</button> <button class="btn danger" data-delete="${r.id}">Delete</button></td></tr>`).join("")}</table>`
      : emptyState("No records found.");
    view.querySelectorAll("[data-edit]").forEach((b) => (b.onclick = () => editForm(key, meta, records.find((r) => r.id == b.dataset.edit))));
    view.querySelectorAll("[data-delete]").forEach((b) => (b.onclick = () => confirmDelete(key, records.find((r) => r.id == b.dataset.delete), entity)));
  };
  document.getElementById("type").onchange = (e) => (location.hash = `#/manage/${e.target.value}`);
  document.getElementById("filter").oninput = draw;
  document.getElementById("add").onclick = () => editForm(key, meta);
  document.getElementById("add-pic").onclick = () => editForm("images", meta, null, { licence: "Own photo", gallery_section: "Landmarks" });
  draw();
  if (action === "new") editForm(key, meta);
};

function control(f, value, meta) {
  const v = value ?? "";
  if (f.kind === "textarea") return `<textarea name="${f.name}" maxlength="${f.max}">${esc(v)}</textarea>`;
  if (f.kind === "select" || f.kind === "ref") {
    const items = f.kind === "ref" ? meta.refs[f.ref] : f.options.map((o) => ({ id: o, label: o }));
    return `<select name="${f.name}"><option value="">Choose…</option>${items.map((i) =>
      `<option value="${esc(i.id)}" ${String(i.id) === String(v) ? "selected" : ""}>${esc(String(i.label).slice(0, 90))}</option>`).join("")}</select>`;
  }
  if (f.kind === "image") return `<input type="hidden" name="${f.name}" value="${esc(v)}">
    <span class="dropzone" data-drop>
      <img class="preview" alt="Picture preview" ${v ? `src="/media/${encodeURIComponent(v)}"` : "hidden"}>
      <span class="meta" data-hint>${v ? "Current picture shown. Choose a file to replace it." : "Click or drag a JPG or PNG picture here (up to 8 MB)."}</span>
      <input type="file" accept=".jpg,.jpeg,.png,image/jpeg,image/png" data-upload="${f.name}">
    </span>`;
  const type = { number: "number", date: "date", url: "url" }[f.kind] || "text";
  return `<input type="${type}" name="${f.name}" value="${esc(v)}" ${type === "text" ? `maxlength="${f.max}"` : ""}>`;
}

function editForm(key, meta, record = null, defaults = {}) {
  const entity = meta.entities[key];
  openDialog(`<h2>${record ? "Edit" : "Add to"} ${esc(entity.label.toLowerCase())}</h2>
    <form class="record" novalidate>${entity.fields.map((f) => `<label>${esc(f.label)}${f.required ? " *" : ""}
      ${control(f, record?.[f.name] ?? defaults[f.name], meta)}<span class="error" data-error="${f.name}"></span></label>`).join("")}
    <button class="btn gold">Save</button>
    ${key === "places" && record ? `<button type="button" class="btn ghost" id="pic-for-place">Add a picture for this place</button>` : ""}</form>`);
  const form = dialog.querySelector("form");
  const addPicture = document.getElementById("pic-for-place");
  if (addPicture) addPicture.onclick = () => editForm("images", meta, null, { place_id: record.id, licence: "Own photo",
    title: record.name, gallery_section: "Landmarks" });
  form.querySelectorAll("[data-upload]").forEach((input) => {
    const zone = input.closest("[data-drop]");
    const preview = zone.querySelector(".preview"), hint = zone.querySelector("[data-hint]");
    ["dragover", "dragenter"].forEach((n) => zone.addEventListener(n, (e) => { e.preventDefault(); zone.classList.add("over"); }));
    ["dragleave", "drop"].forEach((n) => zone.addEventListener(n, () => zone.classList.remove("over")));
    zone.addEventListener("drop", (e) => {
      e.preventDefault();
      if (e.dataTransfer.files.length) { input.files = e.dataTransfer.files; input.onchange(); }
    });
    input.onchange = async () => {
      const file = input.files[0];
      if (!file) return;
      if (!/\.(jpe?g|png)$/i.test(file.name) || !/^image\/(jpeg|png)$/.test(file.type)) {
        input.value = ""; return toast("Only JPG or PNG pictures are allowed.", true);
      }
      if (file.size > 8 * 1024 * 1024) { input.value = ""; return toast("The picture must be smaller than 8 MB.", true); }
      preview.src = URL.createObjectURL(file); preview.hidden = false; hint.textContent = "Uploading…";
      const data = new FormData();
      data.append("file", file);
      try {
        form.elements[input.dataset.upload].value = (await api("/api/upload", "POST", data)).filename;
        hint.textContent = `${file.name} uploaded. Now fill in the details and press Save.`;
        if (form.elements.title && !form.elements.title.value)
          form.elements.title.value = file.name.replace(/\.[^.]+$/, "").replace(/[-_]+/g, " ");
        toast("Picture uploaded.");
      } catch (error) { input.value = ""; preview.hidden = true; hint.textContent = "Upload failed. Try again."; toast(error.message, true); }
    };
  });
  form.onsubmit = async (event) => {
    event.preventDefault();
    form.querySelectorAll("[data-error]").forEach((e) => (e.textContent = ""));
    const values = Object.fromEntries([...new FormData(form)]);
    try {
      const url = `/api/records/${key}` + (record ? `/${record.id}` : "");
      const result = await api(url, record ? "PUT" : "POST", values);
      dialog.close();
      toast(result.message);
      if (location.hash === `#/manage/${key}`) route(); else location.hash = `#/manage/${key}`;
    } catch (error) {
      Object.entries(error.fields || {}).forEach(([name, message]) => {
        const slot = form.querySelector(`[data-error="${name}"]`);
        if (slot) slot.textContent = message;
      });
      toast(error.message, true);
    }
  };
}

function confirmDelete(key, record, entity) {
  openDialog(`<h2>Delete this record?</h2><p><b>${esc(record[entity.title])}</b></p><p>This cannot be undone.</p>
    <button class="btn danger" id="yes">Delete record</button> <button class="btn ghost" data-close>Keep it</button>`);
  document.getElementById("yes").onclick = async () => {
    try {
      toast((await api(`/api/records/${key}/${record.id}`, "DELETE")).message);
      dialog.close();
      route();
    } catch (error) { toast(error.message, true); }
  };
}

const NAV = [
  ["home", "Home", "M3 11l9-8 9 8M5 10v10h14V10"],
  ["places", "Historical places", "M4 21V11c0-4 4-6 8-9 4 3 8 5 8 9v10M9 21v-6a3 3 0 016 0v6"],
  ["timeline", "Timeline", "M6 3v18M6 7h12M6 12h9M6 17h12"],
  ["stories", "Oral histories", "M12 3a3 3 0 013 3v6a3 3 0 01-6 0V6a3 3 0 013-3M5 11a7 7 0 0014 0M12 18v3"],
  ["search", "Search", "M11 4a7 7 0 100 14 7 7 0 000-14M16 16l5 5"],
  ["gallery", "Image gallery", "M3 5h18v14H3zM3 16l5-5 5 5 3-3 5 5"],
  ["references", "Sources", "M5 4h11a3 3 0 013 3v13H8a3 3 0 01-3-3zM9 8h6M9 12h6"],
  ["manage", "Manage archive", "M4 20l4-1L19 8l-3-3L5 16zM14 7l3 3"],
];
const VISIBLE_NAV = document.body.dataset.readOnly === "1" ? NAV.filter(([id]) => id !== "manage") : NAV;\ndocument.getElementById("nav").innerHTML = VISIBLE_NAV.map(([id, label, path]) =>
  `<a href="#/${id}" data-page="${id}"><svg viewBox="0 0 24 24"><path d="${path}"/></svg>${label}</a>`).join("");

async function route() {
  const [name = "home", ...args] = location.hash.replace(/^#\//, "").split("/").map(decodeURIComponent);
  const page = pages[name] && !(name === "manage" && document.body.dataset.readOnly === "1") ? name : "home";
  document.querySelectorAll("#nav a").forEach((a) => a.classList.toggle("active", a.dataset.page === page));
  if (dialog.open) dialog.close();
  try { await pages[page](...args); } catch (error) { view.innerHTML = emptyState("Something went wrong: " + error.message); }
  window.scrollTo(0, 0);
}

document.getElementById("quick-search").onsubmit = (event) => {
  event.preventDefault();
  const target = `#/search/${encodeURIComponent(document.getElementById("quick-q").value)}`;
  if (location.hash === target) route(); else location.hash = target;
};
window.addEventListener("hashchange", route);
route().finally(() => setTimeout(() => document.getElementById("splash").classList.add("hide"), 600));
