const $ = (s) => document.querySelector(s);
const main = $("#main"), drawer = $("#evidence");
let current = null, timer = null;

// Everything shown came from models or web pages, so text only ever goes in as text nodes.
function h(tag, props = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k in el && typeof v !== "string") el[k] = v;
    else el.setAttribute(k === "className" ? "class" : k, v);
  }
  el.append(...kids.flat().filter((x) => x !== null && x !== undefined && x !== false));
  return el;
}

async function api(path, body) {
  let r;
  try {
    r = await fetch("/api/investigations" + path, body === undefined ? {} : {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  } catch { throw new Error("Can't reach Periscope. Is the server still running?"); }
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Something went wrong (" + r.status + ")");
  return data;
}

const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
const STATUS = { running: "Researching", failed: "Failed", cancelled: "Stopped", done: "" };

async function drawList() {
  const items = await api("");
  $("#list").replaceChildren(...items.map((i) => h("a", {
    className: "item", href: "#" + i.id, ...(current === i.id ? { "aria-current": "page" } : {}) },
    i.name, h("small", {}, STATUS[i.status] || new Date(i.created * 1000).toLocaleDateString(undefined, { month: "short", day: "numeric" })))));
}

/* ---------- start ---------- */

function drawStart() {
  const error = h("p", { className: "error", role: "alert" });
  const go = h("button", { className: "primary" }, "Investigate");
  const form = h("form", { className: "start", onsubmit: async (e) => {
    e.preventDefault();
    const f = Object.fromEntries(new FormData(form));
    localStorage.setItem("founder", f.founder);
    go.disabled = true; error.textContent = "";
    try { location.hash = (await api("", f)).id; }
    catch (err) { error.textContent = err.message; go.disabled = false; }
  } },
    h("h1", {}, "Which company do you want to understand?"),
    h("div", { className: "field" }, h("label", { for: "target" }, "Their website"),
      h("input", { type: "text", id: "target", name: "target", placeholder: "example.com", required: true, autocomplete: "off", inputmode: "url" })),
    h("div", { className: "field" }, h("label", { for: "founder" }, "Your website"),
      h("input", { type: "text", id: "founder", name: "founder", placeholder: "Optional", value: localStorage.getItem("founder") || "", inputmode: "url" }),
      h("small", {}, "Lets Periscope say what the findings mean for you and test your assumptions.")),
    h("div", { className: "field" }, h("label", { for: "objective" }, "What are you trying to decide?"),
      h("textarea", { id: "objective", name: "objective", placeholder: "Optional. For example: should we compete with them on price?" })),
    h("fieldset", {}, h("legend", {}, "Depth"),
      h("label", { className: "radio" }, h("input", { type: "radio", name: "depth", value: "standard", checked: true }), "Standard: five researchers, then a second round on the best leads"),
      h("label", { className: "radio" }, h("input", { type: "radio", name: "depth", value: "quick" }), "Quick: three researchers, one round")),
    go, error);
  main.replaceChildren(form);
  $("#target").focus();
}

/* ---------- running ---------- */

function title(inv) { return inv.plan?.target_name || new URL(inv.target).hostname.replace(/^www\./, ""); }

function drawRunning(inv) {
  const sources = Object.fromEntries(inv.sources.map((s) => [s.id, s]));
  const live = inv.status === "running";
  const latest = inv.observations.slice(-12).reverse();
  main.replaceChildren(
    h("div", { className: "head" }, h("h1", {}, title(inv)),
      live && h("button", { className: "quiet", onclick: async (e) => { e.target.disabled = true; await api(`/${inv.id}/cancel`, {}); poll(); } }, "Stop")),
    h("p", { className: "objective" }, inv.objective),
    ...(inv.error ? [h("p", { className: "error", role: "alert" }, inv.error)] : []),
    h("div", { className: "running" },
      h("div", {}, h("h2", {}, live ? "Working" : "What happened"),
        h("ol", { className: "log" }, inv.log.map((l) => h("li", {}, l.text)))),
      h("div", {}, h("h2", {}, inv.observations.length ? `${plural(inv.observations.length, "observation")} so far` : "Observations will appear here"),
        h("ul", { className: "seen" }, latest.map((o) => h("li", {}, o.statement, h("small", {}, sources[o.source_id].domain)))))));
}

/* ---------- brief ---------- */

function showEvidence(inv, ids, heading, against = []) {
  const row = (id) => {
    const o = inv.observations.find((x) => x.id === id), s = inv.sources.find((x) => x.id === o.source_id);
    return h("div", { className: "obs" }, h("p", {}, o.statement),
      o.verified ? h("blockquote", {}, o.quote) : h("p", { className: "error" }, "Not checked. Periscope could not open this page, so this rests on a search summary."),
      h("a", { href: s.url, target: "_blank", rel: "noopener noreferrer" }, s.title),
      h("small", {}, [s.domain, s.first_party ? "their own site" : "third party", o.dated, o.strength.toLowerCase() + " evidence"].filter(Boolean).join(", ")));
  };
  drawer.replaceChildren(
    h("div", { className: "dhead" }, h("h2", { id: "evidence-title" }, heading), h("button", { className: "quiet", onclick: () => drawer.close() }, "Close")),
    ...ids.map(row),
    against.length ? h("div", { className: "dhead" }, h("h2", {}, "Evidence against")) : "",
    ...against.map(row));
  drawer.showModal();
  drawer.scrollTop = 0;
}
drawer.addEventListener("click", (e) => { if (e.target === drawer) drawer.close(); });

const cite = (inv, ids, against) => ids.length > 0 && h("button", { className: "cite", type: "button",
  onclick: () => showEvidence(inv, ids, "Evidence", against) }, `See ${plural(ids.length, "observation")}`);

function level(value) {
  const n = { low: 1, medium: 2, high: 3 }[value];
  return h("span", { className: "level", "aria-hidden": "true" }, [1, 2, 3].map((i) => h("i", { className: i <= n ? "on" : "" })));
}

function insight(inv, i, open = false) {
  const part = (name, text, cls = "") => text && h("div", { className: cls }, h("h4", {}, name), h("p", {}, text));
  return h("details", { className: "insight", open },
    h("summary", {},
      h("div", {}, h("h3", {}, i.headline), h("p", { className: "sum" }, i.summary)),
      h("div", { className: "margin" }, h("b", {}, i.type), h("span", {}, level(i.confidence), `${i.confidence} confidence`), h("br"),
        `${i.basis === "inferred" ? "Inferred" : "Stated"}, ${plural(i.independent_domains, "site")}`)),
    h("div", { className: "open" },
      part("Why it matters to you", i.why_it_matters), part("How the evidence connects", i.verdict === "narrowed" ? "" : i.reasoning),
      part("The best other explanation", i.best_alternative), part("What would change this", i.would_change_our_mind),
      i.verdict === "narrowed" && part("Toned down after challenge. First draft:", i.original_headline),
      h("div", { className: "wide" }, cite(inv, i.observation_ids, i.counter_observation_ids))));
}

function entries(inv, heading, items, name, parts) {
  return items.length > 0 && h("section", {}, h("h2", {}, heading), items.map((x) => h("div", { className: "entry" },
    h("div", {}, h("h3", {}, x[name]), cite(inv, x.observation_ids)),
    h("div", {}, parts.flatMap(([label, key]) => x[key] ? [label && h("h4", {}, label), h("p", {}, x[key])] : [])))));
}

const ANSWER = { supported: "Answered from the evidence", partial: "Partly answered", needs_research: "Not in the evidence yet" };

function askSection(inv) {
  const status = h("p", { role: "status" });
  const input = h("input", { type: "text", "aria-label": "Your question", placeholder: `Ask about ${title(inv)}`, required: true });
  const box = h("section", { id: "ask" });
  const send = async (question, investigate = false) => {
    box.querySelectorAll("button, input").forEach((b) => { b.disabled = true; });
    status.className = "mute";
    status.textContent = investigate ? "Researching this. It usually takes a minute or two." : "Checking the evidence.";
    try {
      await api(`/${inv.id}/ask`, { question, investigate });
      const fresh = await api("/" + inv.id);
      if (current === inv.id) { box.replaceWith(askSection(fresh)); [...document.querySelectorAll(".qa")].at(-1)?.scrollIntoView({ block: "center" }); }
    } catch (e) {
      box.querySelectorAll("button, input").forEach((b) => { b.disabled = false; });
      status.className = "error"; status.textContent = e.message;
    }
  };
  const asked = new Set(inv.chat.map((c) => c.question));
  box.append(h("h2", {}, "Ask anything"),
    ...inv.chat.map((c) => h("div", { className: "qa" }, h("h3", {}, c.question),
      h("p", { className: "a" }, c.answer.replaceAll("**", "")),
      c.missing && c.status !== "supported" ? h("p", { className: "mute" }, "Missing: " + c.missing) : "",
      h("p", { className: "margin" }, ANSWER[c.status] + (c.investigated ? `, after new research (${plural(c.new_observations, "new observation")}). ` : ". "), cite(inv, c.observation_ids) || ""),
      c.status !== "supported" && !c.investigated ? h("button", { className: "quiet", onclick: () => send(c.question, true) }, "Research this") : "")),
    h("form", { className: "askbar", style: "margin-top:18px", onsubmit: (e) => { e.preventDefault(); if (input.value.trim()) send(input.value.trim()); } },
      input, h("button", { className: "primary" }, "Ask")),
    status,
    h("div", { className: "questions" }, inv.brief.questions.filter((q) => !asked.has(q)).map((q) =>
      h("button", { className: "cite", onclick: () => send(q) }, q))));
  return box;
}

function drawBrief(inv) {
  const b = inv.brief, byId = Object.fromEntries(inv.insights.map((i) => [i.id, i]));
  const top = b.top_insight_ids.map((id) => byId[id]);
  const rest = inv.insights.filter((i) => !b.top_insight_ids.includes(i.id));
  const read = inv.sources.filter((s) => s.readable).length;
  const all = inv.observations.map((o) => o.id);
  main.replaceChildren(h("article", { className: "brief" },
    h("div", { className: "head" }, h("h1", {}, title(inv))),
    h("p", { className: "objective" }, inv.objective),
    h("div", { className: "answer" }, h("p", { className: "lead" }, b.answer),
      h("dl", {}, h("div", {}, h("dt", {}, "The takeaway"), h("dd", {}, b.takeaway)),
        h("div", {}, h("dt", {}, "The biggest unknown"), h("dd", {}, b.biggest_unknown)))),
    h("section", {}, h("h2", {}, "What deserves your attention"),
      top.length ? top.map((i, n) => insight(inv, i, n === 0)) : h("p", {}, "Nothing survived the challenge step strongly enough to put in front of you.")),
    entries(inv, "Openings for you", b.opportunities, "title", [["", "why"], ["Cheapest test", "cheapest_test"], ["Wrong if", "could_be_wrong_if"]]),
    entries(inv, "Worth stealing", b.worth_stealing, "title", [["Why it works", "mechanism"], ["How to adapt it", "how_to_adapt"], ["Careful", "caution"]]),
    entries(inv, "What you might be missing", b.blind_spots, "assumption", [["", "challenge"], ["Test this", "question_to_test"]]),
    b.next_moves.length > 0 && h("section", {}, h("h2", {}, "What I'd do next"), h("ol", { className: "moves" }, b.next_moves.map((m) =>
      h("li", {}, h("b", {}, m.action), " ", m.reason, h("span", { className: "mute" }, ` ${m.impact[0].toUpperCase() + m.impact.slice(1)} impact, ${m.effort} effort.`))))),
    askSection(inv),
    h("section", {}, h("h2", {}, "Behind the brief"),
      h("p", { className: "mute" }, `${plural(read, "page")} read, ${plural(inv.observations.length, "observation")}, ${plural(inv.rejected.length, "insight")} rejected on challenge. Model cost $${inv.cost.toFixed(2)}.`),
      h("p", {}, cite(inv, all)),
      rest.length > 0 && h("details", { className: "more" }, h("summary", {}, `${plural(rest.length, "other insight")}`), rest.map((i) => insight(inv, i))),
      inv.rejected.length > 0 && h("details", { className: "more" }, h("summary", {}, "Rejected insights, and why"), inv.rejected.map((i) =>
        h("div", { className: "entry" }, h("h3", {}, i.original_headline), h("p", {}, i.best_alternative)))),
      h("details", { className: "more" }, h("summary", {}, "Research log"), h("ol", { className: "log" }, inv.log.map((l) => h("li", {}, l.text)))))));
}

/* ---------- routing ---------- */

async function poll() {
  clearTimeout(timer);
  const id = current;
  if (!id) return;
  try {
    const inv = await api("/" + id);
    if (current !== id) return;
    if (inv.status === "done") drawBrief(inv); else drawRunning(inv);
    document.title = title(inv) + " | Periscope";
    if (inv.status === "running") timer = setTimeout(poll, 2000);
    drawList();
  } catch (e) {
    if (current !== id) return;
    if (!main.childElementCount) main.replaceChildren(h("p", { className: "error" }, e.message));
    timer = setTimeout(poll, 5000);
  }
}

function route() {
  clearTimeout(timer);
  if (drawer.open) drawer.close();
  current = location.hash.slice(1) || null;
  main.replaceChildren();
  scrollTo(0, 0);
  if (current) poll();
  else { document.title = "Periscope"; drawStart(); drawList().catch(() => {}); }
}
addEventListener("hashchange", route);
route();
