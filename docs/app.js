"use strict";

const FIELDS = [
  ["medication", "Medication"], ["dose", "Dose"], ["frequency", "Frequency"],
  ["start_date", "Start date"], ["prescriber", "Prescriber"], ["page", "Page"],
];
// [text, needs attention]
const FLAGS = {
  dose_conflict: ["Dose conflicts with another page", true],
  frequency_conflict: ["Frequency conflicts with another page", true],
  dose_changed: ["Dose changed over time", false],
  frequency_changed: ["Frequency changed over time", false],
  missing_dose: ["Dose missing", true],
  missing_frequency: ["Frequency missing", true],
  missing_start_date: ["Start date missing", true],
  missing_prescriber: ["Prescriber missing", true],
  unclear_start_date: ["Start date unclear", true],
  hard_to_read: ["Hard to read", true],
  quote_not_found: ["Quote not found on page", true],
  page_not_in_file: ["Page not in file", true],
  scanned_page: ["Scanned page, check by eye", false],
};

const $ = (id) => document.getElementById(id);
let current = null; // case being shown
let decisions = {}; // row id -> { decision: "approved" | "corrected", values? }
let selectedId = null;
let editingId = null;
let pageNumber = 1;

function el(tag, attributes = {}, ...children) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (name.startsWith("on")) node.addEventListener(name.slice(2), value);
    else node.setAttribute(name, value);
  }
  node.append(...children);
  return node;
}

const storageKey = () => `medextract:${current.case_id}:${current.run ? current.run.run_at : "sample"}`;

function loadDecisions() {
  try { return JSON.parse(localStorage.getItem(storageKey())) || {}; } catch { return {}; }
}
function saveDecisions() {
  try { localStorage.setItem(storageKey(), JSON.stringify(decisions)); } catch { /* private mode */ }
}
const valuesOf = (record) => ({ ...record, ...(decisions[record.id]?.values || {}) });

// Rows are redrawn after each action, so put keyboard focus back on the row.
function focusRow(id) {
  const index = current.records.findIndex((r) => r.id === id);
  const row = $("rows").children[index];
  (row?.querySelector("form input") || row?.querySelector(".open"))?.focus({ preventScroll: true });
}

function decide(id, decision) {
  if (decision) decisions[id] = decision;
  else delete decisions[id];
  editingId = null;
  saveDecisions();
  render();
  focusRow(id);
}

function select(record) {
  selectedId = record.id;
  pageNumber = Math.min(Math.max(record.page, 1), current.pages.length);
  render();
}

function openCase(data) {
  current = data;
  decisions = loadDecisions();
  selectedId = editingId = null;
  pageNumber = 1;
  if (data.records.length) select(data.records[0]);
  else render();
}

function renderCases() {
  $("cases").replaceChildren(...window.CASES.map((data, i) => el("button", {
    type: "button", "aria-pressed": String(data === current), onclick: () => openCase(data),
  }, `Case ${i + 1}: ${data.title}`)));
}

function renderStats() {
  const run = current.run;
  $("source").classList.toggle("sample", !run);
  $("source").textContent = run
    ? `These rows are saved output from ${run.model}, run on ${run.run_at.slice(0, 10)}.`
    : "Sample data: these rows come from the answer key, not from an AI run. Accuracy and cost appear after a real run.";

  const stats = [["Pages", current.pages.length], ["Entries", current.records.length]];
  if (run) {
    const { score, usage } = run;
    if (score) {
      const share = Math.round((100 * score.correct_fields) / score.total_fields);
      stats.push(["Fields correct", `${score.correct_fields} of ${score.total_fields} (${share}%)`]);
      stats.push(["Entries found", `${score.found_rows} of ${score.expected_rows}`]);
      stats.push(["Extra entries", score.extra_rows]);
    }
    stats.push(["AI cost", usage.cost_usd === null ? "Not priced" : `$${usage.cost_usd.toFixed(4)}`]);
  } else {
    stats.push(["Fields correct", "Not measured yet"], ["AI cost", "Not measured yet"]);
  }
  $("stats").replaceChildren(...stats.map(([name, value]) =>
    el("div", {}, el("dt", {}, name), el("dd", {}, String(value)))));
}

function editForm(record) {
  const values = valuesOf(record);
  const inputs = {};
  const labels = FIELDS.map(([name, label]) => {
    const attributes = { name, value: values[name] ?? "", autocomplete: "off" };
    if (name === "medication") attributes.required = "";
    if (name === "page") Object.assign(attributes, { type: "number", min: 1, max: current.pages.length, required: "" });
    inputs[name] = el("input", attributes);
    return el("label", {}, label, inputs[name]);
  });
  const save = (event) => {
    event.preventDefault();
    const changed = {};
    for (const [name] of FIELDS) {
      const text = inputs[name].value.trim();
      const value = name === "page" ? Number(text) : text || null;
      if (value !== record[name]) changed[name] = value;
    }
    decide(record.id, Object.keys(changed).length
      ? { decision: "corrected", values: changed }
      : { decision: "approved" });
  };
  return el("form", { onsubmit: save }, ...labels, el("div", { class: "actions" },
    el("button", { type: "submit", class: "primary" }, "Save correction"),
    el("button", { type: "button", onclick: () => { editingId = null; render(); focusRow(record.id); } }, "Cancel")));
}

function renderRow(record) {
  const values = valuesOf(record);
  const decision = decisions[record.id]?.decision;
  const fields = FIELDS.filter(([name]) => name !== "medication" && name !== "page").map(([name, label]) => {
    const cell = el("dd", values[name] ? {} : { class: "blank" }, values[name] || "Not found");
    if (values[name] !== record[name]) cell.append(el("s", {}, record[name] || "Not found"));
    return el("div", {}, el("dt", {}, label), cell);
  });
  const item = el("li", { class: `row${record.id === selectedId ? " selected" : ""}` },
    el("div", { class: "row-head" },
      el("h2", {}, el("button", {
        type: "button", class: "open", "aria-pressed": String(record.id === selectedId), onclick: () => { select(record); focusRow(record.id); },
      }, values.medication)),
      el("span", { class: "where" }, `Page ${values.page}${record.status === "stopped" ? ", stopped" : ""}`)),
    el("dl", { class: "fields" }, ...fields));
  if (record.flags.length) {
    item.append(el("ul", { class: "flags" }, ...record.flags.map((flag) => {
      const [text, serious] = FLAGS[flag] || [flag, true];
      return el("li", serious ? { class: "bad" } : {}, text);
    })));
  }
  if (record.note) item.append(el("p", { class: "note" }, record.note));

  if (editingId === record.id) {
    item.append(editForm(record));
  } else if (decision) {
    item.append(el("div", { class: "actions" },
      el("span", { class: "decision" }, decision === "approved" ? "Approved" : "Corrected"),
      el("button", { type: "button", onclick: () => decide(record.id, null) }, "Undo")));
  } else {
    item.append(el("div", { class: "actions" },
      el("button", { type: "button", class: "primary", onclick: () => decide(record.id, { decision: "approved" }) }, "Approve"),
      el("button", { type: "button", onclick: () => { editingId = record.id; select(record); focusRow(record.id); } }, "Correct")));
  }
  return item;
}

function renderPage() {
  const total = current.pages.length;
  const record = current.records.find((r) => r.id === selectedId);
  const boxes = record && record.page === pageNumber ? record.boxes : [];
  $("page-label").textContent = `Page ${pageNumber} of ${total}`;
  $("prev").disabled = pageNumber <= 1;
  $("next").disabled = pageNumber >= total;
  $("page").src = current.pages[pageNumber - 1];
  $("page").alt = `Page ${pageNumber} of the synthetic record`;
  $("sheet").querySelectorAll(".mark").forEach((mark) => mark.remove());
  for (const [left, top, width, height] of boxes) {
    const mark = el("div", { class: "mark" });
    Object.assign(mark.style, {
      left: `${left * 100}%`, top: `${top * 100}%`, width: `${width * 100}%`, height: `${height * 100}%`,
    });
    $("sheet").append(mark);
  }
  if (!record || record.page !== pageNumber) $("page-hint").textContent = "";
  else if (boxes.length) $("page-hint").textContent = `The highlight shows the text used for ${record.medication}.`;
  else $("page-hint").textContent = `No highlight for ${record.medication}, because its quote could not be matched to text in the file. Check the page by eye.`;
}

function render() {
  renderCases();
  renderStats();
  $("rows").replaceChildren(...current.records.map(renderRow));
  const done = current.records.filter((r) => decisions[r.id]).length;
  $("progress").textContent = `${done} of ${current.records.length} reviewed`;
  renderPage();
}

function reviewedRows() {
  return current.records.map((record) => {
    const values = valuesOf(record);
    return {
      case_id: current.case_id,
      data_source: current.source,
      id: record.id,
      ...Object.fromEntries(FIELDS.map(([name]) => [name, values[name]])),
      review: decisions[record.id]?.decision || "not reviewed",
    };
  });
}

function download(name, type, text) {
  const link = el("a", { href: URL.createObjectURL(new Blob([text], { type })), download: name });
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

function csvCell(value) {
  let text = value === null || value === undefined ? "" : String(value);
  if (/^[=+\-@\t\r]/.test(text)) text = `'${text}`; // stop spreadsheets reading it as a formula
  return `"${text.replaceAll('"', '""')}"`;
}

$("csv").addEventListener("click", () => {
  const rows = reviewedRows();
  if (!rows.length) return;
  const lines = [Object.keys(rows[0]), ...rows.map(Object.values)].map((cells) => cells.map(csvCell).join(","));
  download(`${current.case_id}-reviewed.csv`, "text/csv", "\ufeff" + lines.join("\r\n") + "\r\n");
});
$("json").addEventListener("click", () =>
  download(`${current.case_id}-reviewed.json`, "application/json", JSON.stringify(reviewedRows(), null, 2)));
$("reset").addEventListener("click", () => { decisions = {}; editingId = null; saveDecisions(); render(); });
$("prev").addEventListener("click", () => { pageNumber -= 1; renderPage(); });
$("next").addEventListener("click", () => { pageNumber += 1; renderPage(); });

openCase(window.CASES[0]);
