/* Chef dashboard: renders the state chef.py writes into #chef-state, and when served, follows
   the live product folder (server-sent events, then /state.json). Preact and htm, no build step. */
(function () {
  var h = preact.h, useState = preactHooks.useState, useEffect = preactHooks.useEffect, useRef = preactHooks.useRef,
    useLayoutEffect = preactHooks.useLayoutEffect;
  var html = htm.bind(h);
  var VIEWS = [["live", "Live"], ["board", "Board"], ["decisions", "Decisions"], ["log", "Log"]];
  var OLD = { today: "live", build: "live", activity: "log" };   // links from earlier versions
  var ICONS = {
    check: "M5 12.5l4.5 4.5L19 7",
    copy: "M9 9h10v10H9zM5 15V5h10",
    moon: "M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z",
    sun: "M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6L7 7M17 17l1.4 1.4M5.6 18.4L7 17M17 7l1.4-1.4M12 8a4 4 0 1 1 0 8a4 4 0 1 1 0-8",
    arrow: "M5 12h14M13 6l6 6-6 6",
    cross: "M7 7l10 10M17 7L7 17"
  };
  var ORDER = { working: 0, failed: 1, waiting: 2, done: 3, "not started": 4 };
  var announce = function () {};

  function Icon(p) {
    return html`<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d=${ICONS[p.name]} /></svg>`;
  }

  /* ---------------------------------------------------------------- time */
  function secs(t, now) { var s = (now - Date.parse(t)) / 1000; return isNaN(s) ? null : Math.max(0, s); }
  function span(s) {
    if (s === null) return "";
    if (s < 60) return Math.round(s) + "s";
    if (s < 3600) return Math.round(s / 60) + " min";
    if (s < 86400) { var hr = Math.floor(s / 3600), m = Math.round((s % 3600) / 60); return hr + " h" + (m ? " " + m + " min" : ""); }
    return Math.round(s / 86400) + " d";
  }
  function ago(t, now) { var s = secs(t, now); return s === null ? "" : s < 10 ? "just now" : span(s) + " ago"; }
  function clock(t) {
    var d = new Date(t);
    return isNaN(d) ? "" : String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
  }
  function day(t) {
    var d = new Date(t);
    return isNaN(d) ? "Undated" : d.toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long" });
  }
  function Ago(p) { return p.t ? html`<time datetime=${p.t} title=${new Date(p.t).toLocaleString()}>${ago(p.t, p.now)}</time>` : null; }
  function plural(n, w) { return n + " " + w + (n === 1 ? "" : "s"); }

  /* ---------------------------------------------------------------- copy */
  function legacyCopy(text) {
    return new Promise(function (ok, fail) {
      var a = document.createElement("textarea");
      a.value = text; a.setAttribute("readonly", ""); a.style.position = "fixed"; a.style.opacity = "0";
      document.body.appendChild(a); a.select();
      try { document.execCommand("copy") ? ok() : fail(); } catch (e) { fail(e); }
      a.remove();
    });
  }
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text).catch(function () { return legacyCopy(text); });
    return legacyCopy(text);
  }
  function Command(p) {
    var st = useState(false), done = st[0], setDone = st[1];
    function click() {
      copyText(p.text).then(function () {
        setDone(true); announce("Copied " + p.text);
        setTimeout(function () { setDone(false); }, 1400);
      }, function () { announce("Copy failed: select the command and copy it by hand"); });
    }
    return html`<span class=${"cmd " + (p.big ? "big" : "")}><code>${p.text}</code>
      <button type="button" onClick=${click} aria-label=${done ? "Copied" : "Copy " + p.text} title="Copy">
        <${Icon} name=${done ? "check" : "copy"} /><span>${done ? "Copied" : "Copy"}</span></button></span>`;
  }

  /* ---------------------------------------------------------------- shared bits */
  function name(id) { return id === "mvp" ? "The MVP" : id; }
  function buildOf(s, id) { return s.builds.filter(function (b) { return b.item === id; })[0]; }
  function working(b) { return b && b.started ? b.team.filter(function (m) { return m.state === "working"; }) : []; }
  function failed(b) { return b && b.started ? b.team.filter(function (m) { return m.state === "failed"; }) : []; }
  function initials(role) { return role.split(" ").map(function (w) { return w[0]; }).join("").slice(0, 2).toUpperCase(); }
  /* ids in text get their title: "D-004 waits" reads "D-004 Pick a database waits" */
  var titles = {};
  function Txt(p) {
    var known = Object.assign({}, titles, p.more || {}), ids = Object.keys(known);
    var text = String(p.text || "");
    if (!ids.length) return text;
    var re = new RegExp("(^|[^\\w./-])(" + ids.map(function (i) { return i.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); })
      .sort(function (a, b) { return b.length - a.length; }).join("|") + ")(?![\\w/-]|\\.\\d)", "g");
    var out = [], at = 0, m;
    while ((m = re.exec(text))) {
      var id = m[2], start = m.index + m[1].length, t = known[id];
      out.push(text.slice(at, start));
      out.push(t && text.indexOf(t) < 0 ? html`<span class="ref"><code class="id">${id}</code> <span class="rt">${t}</span></span>` : id);
      at = start + id.length;
    }
    out.push(text.slice(at));
    return out;
  }
  function sliceTitles(b) {
    var o = {}; (b && b.slices || []).forEach(function (x) { if (!/^\d+$/.test(x.id)) o[x.id] = x.title; }); return o;
  }

  /* cards that change column glide there (FLIP) and glow on arrival */
  var still = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  function useFlip(ref) {
    var last = useRef(null);
    useLayoutEffect(function () {
      var box = ref.current; if (!box) return;
      var base = box.getBoundingClientRect(), prev = last.current, next = {};
      box.querySelectorAll("[data-flip]").forEach(function (el) {
        var r = el.getBoundingClientRect(), k = el.dataset.flip, o = prev && prev[k];
        next[k] = { x: r.left - base.left, y: r.top - base.top, col: el.dataset.col };
        if (!o || still || !el.animate) return;
        var dx = o.x - next[k].x, dy = o.y - next[k].y;
        if (dx || dy) el.animate([{ transform: "translate(" + dx + "px," + dy + "px)" }, { transform: "none" }],
          { duration: 700, easing: "cubic-bezier(.2,.8,.2,1)" });
        if (o.col !== next[k].col) el.animate([{ backgroundColor: "var(--brand-soft)" }, { backgroundColor: "var(--surface)" }],
          { duration: 2400, easing: "cubic-bezier(.2,.8,.2,1)" });
      });
      last.current = next;
    });
  }

  function Dot(p) { return html`<span class=${"dot " + (p.on ? "on" : "")} aria-hidden="true"></span>`; }

  function Problems(p) {
    var s = p.s;
    if (s.fatal) return html`<p class="alert"><b>The product folder needs a fix.</b> ${s.fatal}</p>`;
    if (!s.problems || !s.problems.length) return null;
    var more = s.problems.length > 1 ? " and " + plural(s.problems.length - 1, "more problem") : "";
    return html`<p class="alert"><b>The product files need a fix:</b> ${s.problems[0]}${more}. <code>chef.py check</code> lists them all.</p>`;
  }

  /* ---------------------------------------------------------------- the flow: nodes on a line.
     A node is reached (done) or current (here); the line fills up to the current node and a light
     runs along it. On a phone the pipeline turns vertical. */
  function Flow(p) {
    var here = p.nodes.map(function (n) { return n.state; }).indexOf("here");
    return html`<ol class=${"flow " + p.cls + (p.busy ? " busy" : "")} role="list" aria-label=${p.label} style=${"--n:" + p.nodes.length}>${p.nodes.map(function (n, i) {
      var cls = n.state + (i > 0 && i <= here ? " in-on" : "") + (i < here ? " out-on" : "");
      return html`<li key=${n.key} class=${cls} style=${"--i:" + i} aria-current=${n.state === "here" ? "step" : null}>
        <span class="disc" aria-hidden="true">${n.disc}</span>
        <span class="nbody"><span class="lbl">${n.label}</span>${n.meta ? html`<span class="meta">${n.meta}</span>` : null}${n.extra || null}</span>
      </li>`;
    })}</ol>`;
  }

  function PipelineFlow(p) {
    var s = p.s, cur = s.items[p.sel].stage, at = s.board.map(function (st) { return st.stage; }).indexOf(cur);
    var nodes = s.board.map(function (st, i) {
      return {
        key: st.stage, label: st.label, state: i < at ? "done" : i === at ? "here" : "ahead",
        disc: html`<b>${st.items.length}</b>`,
        extra: st.items.length ? html`<span class="chips">${st.items.map(function (id) {
          var live = working(buildOf(s, id)).length, it = s.items[id];
          return html`<a key=${id} href=${"#live/" + id} class=${"chip " + (id === p.sel ? "sel" : "")} aria-current=${id === p.sel ? "true" : null}
            title=${it.title}>${live ? html`<${Dot} on=${true} />` : null}${id === "mvp" ? "MVP" : html`${id}<span class="ct">${it.title}</span>`}</a>`;
        })}</span>` : null
      };
    });
    return html`<${Flow} cls="pipeline" label="Pipeline stages" nodes=${nodes} busy=${p.busy} />`;
  }

  function BuildFlow(p) {
    var b = p.b, st = b.steps, crew = working(b).concat(failed(b));
    var nodes = st.map(function (x, i) {
      var end = (st.slice(i + 1).filter(function (y) { return y.start; })[0] || {}).start, meta = "";
      var took = x.start && end ? (Date.parse(end) - Date.parse(x.start)) / 1000 : 0;
      if (x.state === "done") meta = took >= 60 ? "took " + span(took) : "done";
      if (x.state === "now") meta = x.start ? "running " + span(secs(x.start, p.now)) : "now";
      return {
        key: x.key, label: x.name, meta: meta, state: x.state === "now" ? "here" : x.state === "done" ? "done" : "ahead",
        disc: x.state === "done" ? html`<${Icon} name="check" />` : html`<b>${i + 1}</b>`,
        extra: x.state === "now" && crew.length ? html`<span class="agents">${crew.map(function (m, k) {
          return html`<span key=${m.agent} class=${"agent " + m.state} style=${"--k:" + k} title=${m.agent + " (" + m.role + "): " + m.last}>
            <span aria-hidden="true">${initials(m.role)}</span><span class="sr">${m.agent} ${m.state}</span></span>`;
        })}</span>` : null
      };
    });
    return html`<${Flow} cls="steps" label="Build steps" nodes=${nodes} busy=${working(b).length > 0} />`;
  }

  /* ---------------------------------------------------------------- the header */
  function TopBar(p) {
    var s = p.s, live = p.live, last = !s.fatal && s.activity[0];
    var word = { snapshot: "Snapshot", connecting: "Connecting…", live: "Live", down: "Reconnecting…" }[live];
    return html`<div class="bar">
      <a class="brand" href="#live"><svg class="mark" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 20h10M8 17h8v3H8zM8 17c-3-1-4.5-3.5-3.5-6S8 8 9 8.5C9.5 6 11 5 12 5s2.5 1 3 3.5c1-.5 3.5 0 4.5 2.5s-.5 5-3.5 6" /></svg><span>${s.name}</span></a>
      <nav aria-label="Screens"><ul role="list">${VIEWS.map(function (v) {
        var c = p.counts[v[0]];
        return html`<li key=${v[0]}><a href=${"#" + v[0]} aria-current=${p.view === v[0] ? "page" : null}>${v[1]}${c ? html`<span class="n">${c}</span>` : null}</a></li>`;
      })}</ul></nav>
      <span class=${"live " + live} title=${live === "snapshot" ? "Written " + s.at + ". Run chef.py serve for a live page." : ""}><${Dot} on=${live === "live"} />${word}${live === "live" && last ? html`<span class="since">· ${ago(last.t, p.now)}</span>` : null}</span>
      <button type="button" class="tool" onClick=${p.toggleTheme} aria-label=${p.theme === "light" ? "Switch to dark" : "Switch to light"}
        title=${p.theme === "light" ? "Switch to dark" : "Switch to light"}><${Icon} name=${p.theme === "light" ? "moon" : "sun"} /></button>
    </div>`;
  }

  function Move(p) {
    var s = p.s, rest = (s.todo || []).filter(function (t) { return t.command !== s.next.command; });
    return html`<section class="move" aria-labelledby="move-h">
      <h2 id="move-h">Your move</h2>
      <${Command} text=${s.next.command} big=${true} />
      <p><${Txt} text=${s.next.why} /></p>
      ${rest.length ? html`<div class="waits"><h3>Also waiting on you</h3><ul role="list">${rest.slice(0, 3).map(function (t) {
        var ref = /^([DQ]-\d{3})/.exec(t.text);
        return html`<li key=${t.text}>${t.command ? html`<span><${Txt} text=${t.text} /></span><${Command} text=${t.command} />`
          : ref ? html`<a href=${"#decisions/" + ref[1]}><${Txt} text=${t.text} /></a>` : html`<${Txt} text=${t.text} />`}</li>`;
      })}</ul>${rest.length > 3 ? html`<a href="#decisions">${plural(rest.length - 3, "more")}</a>` : null}</div>` : null}
    </section>`;
  }

  function LiveHero(p) {
    var s = p.s, sel = p.sel, it = s.items[sel], b = buildOf(s, sel), last = s.activity[0], crew = working(b), bad = failed(b), head, sub;
    var cur = b && b.started ? b.steps.filter(function (x) { return x.state === "now"; })[0] : null;
    var sl = b ? (b.slices || []).filter(function (x) { return x.state === "now"; })[0] : null;
    if (cur) {
      head = html`${name(sel)} is in <em>${cur.name}</em>`;
      sub = crew.length ? plural(crew.length, "agent") + " working" : b.plan.waits ? "the plan and its crew wait for your yes"
        : "no agent is working right now";
    } else if (b) {
      head = html`${name(sel)} is <em>building</em>`;
      sub = b.plan.waits ? "the plan and its crew wait for your yes" : !b.plan.approved ? "the planner is writing the plan and choosing the crew"
        : "the steps appear as the agents log them";
    } else {
      head = html`${name(sel)} is at <em>${it.label}</em>`;
      sub = it.hint;
    }
    return html`<div class="herobody">
      <div class="headline">
        <p class="kicker">${sel === "mvp" ? "The base of the product" : it.title}${sl ? html`<span class="sep" aria-hidden="true">·</span>slice <code>${sl.id}</code> <b class="slt">${sl.title}</b>` : null}</p>
        <h1 id="now-h" tabindex="-1">${head}</h1>
        <p class="nowsub">${crew.length ? html`<${Dot} on=${true} />` : null}<span>${sub}</span>
          ${bad.length ? html`<span class="sep" aria-hidden="true">·</span><b class="bad">${plural(bad.length, "agent")} failed</b>` : null}
          ${last ? html`<span class="sep" aria-hidden="true">·</span><span>last update <${Ago} t=${last.t} now=${p.now} /></span>` : null}</p>
        ${b && b.started ? html`<${Facts} b=${b} />` : null}
      </div>
      <${Move} s=${s} />
      <div class="flows">
        <h2 class="sr">Pipeline</h2>
        <${PipelineFlow} s=${s} sel=${sel} busy=${crew.length > 0} />
        ${cur ? html`<div class="buildflow"><h2 class="flowh">Build of ${name(sel)} <small>${cur.name}: ${cur.info}</small></h2>
          <${BuildFlow} b=${b} now=${p.now} /></div>` : null}
      </div>
    </div>`;
  }

  function Facts(p) {
    var b = p.b;
    if (!b.slice && !b.round && !b.tests) return null;
    var sl = b.slices || [], done = sl.filter(function (x) { return x.state === "done"; }).length;
    return html`<dl class="facts">
      ${sl.length ? html`<div class="pct"><dt>Built</dt><dd><b>${Math.round(100 * done / sl.length)}%</b><span class="track" aria-hidden="true"><i style=${"width:" + (100 * done / sl.length) + "%"}></i></span></dd></div>` : null}
      ${b.slice ? html`<div><dt>Slice</dt><dd><b>${b.slice[0]}</b>/${b.slice[1]}<span class="bars" aria-hidden="true">${Array.from({ length: b.slice[1] }, function (_, k) {
        return html`<i key=${k} class=${k < b.slice[0] - 1 ? "done" : k === b.slice[0] - 1 ? "now" : ""}></i>`; })}</span></dd></div>` : null}
      ${b.round ? html`<div><dt>Review round</dt><dd><b>${b.round}</b>/3</dd></div>` : null}
      ${b.tests ? html`<div><dt>Tests passing</dt><dd><b>${b.tests}</b></dd></div>` : null}
    </dl>`;
  }

  /* ---------------------------------------------------------------- below the header */
  function Crew(p) {
    var team = p.b.team.slice().sort(function (a, b) { return ORDER[a.state] - ORDER[b.state]; });
    var on = team.filter(function (m) { return m.state !== "not started"; }), off = team.filter(function (m) { return m.state === "not started"; });
    var plan = p.b.plan, flag = plan.waits ? "waiting for your yes" : plan.approved ? "approved by you" : "being chosen by the planner";
    return html`<section class="block" aria-labelledby="crew-h"><h2 id="crew-h">Crew <small>${flag}${p.b.started ? " · " + plural(working(p.b).length, "agent") + " working" : ""}</small></h2>
      <ul class="crew" role="list">${on.map(function (m, i) {
        return html`<li key=${m.agent + i} class=${m.state.replace(/ /g, "-")}>
          <span class="who"><span class="avatar" aria-hidden="true">${initials(m.role)}</span><span class="wn"><code>${m.agent}</code><span class="role">${m.role} · ${m.model}</span></span></span>
          <span class="doing"><${Txt} text=${m.last} more=${p.more} /></span>
          <span class="when">${m.state === "working" ? "working for " + span(secs(m.since, p.now)) : m.state + " " + ago(m.at, p.now)}</span>
        </li>`;
      })}</ul>
      ${off.length ? html`<p class="muted small">Not started yet: ${off.map(function (m) { return m.role + " (" + m.agent + (m.model ? ", " + m.model : "") + ")"; }).join(", ")}.</p>` : null}
    </section>`;
  }

  function Trail(p) {
    var tr = p.b.trail, first = tr.slice(0, 8), more = tr.slice(8);
    function row(e, i) {
      return html`<li key=${e.t + i} class=${e.status}><time datetime=${e.t}>${clock(e.t)}</time><span class="tag">${e.phase.toLowerCase()}</span>
        <span class="tx"><${Txt} text=${e.text} more=${p.more} /> <span class="muted">· ${e.agent}${e.status && e.status !== "working" ? ", " + e.status : ""}</span></span></li>`;
    }
    return html`<section class="block" aria-labelledby="trail-h"><h2 id="trail-h">Build timeline <small>newest first</small></h2>
      <ol class="feed" role="list">${first.map(row)}</ol>
      ${more.length ? html`<details class="more"><summary>${more.length} earlier ${more.length === 1 ? "entry" : "entries"}</summary><ol class="feed" role="list">${more.map(row)}</ol></details>` : null}
    </section>`;
  }

  function Gate(p) {
    var it = p.it;
    if (!it.next) return html`<section class="block"><h2>Shipped</h2><p class="muted">Nothing left.</p></section>`;
    var left = it.checks.filter(function (c) { return !c.ok; }).length;
    return html`<section class="block" aria-labelledby="gate-h"><h2 id="gate-h">${left ? "Before " + it.next : "Ready for " + it.next} <small>${it.checks.length - left} of ${it.checks.length} done</small></h2>
      <ul class="gate" role="list">${it.checks.map(function (c) {
        return html`<li key=${c.text} class=${c.ok ? "ok" : "todo"}><span class="tick" aria-hidden="true">${c.ok ? html`<${Icon} name="check" />` : null}</span>
          <span class="sr">${c.ok ? "Done: " : "To do: "}</span><span class="ct"><${Txt} text=${c.text} /></span>${c.command ? html`<${Command} text=${c.command} />` : null}</li>`;
      })}</ul></section>`;
  }

  function About(p) {
    var it = p.it;
    return html`<section class="block" aria-labelledby="about-h"><h2 id="about-h">About ${it.id === "mvp" ? "the MVP" : it.id}</h2>
      <p class="goal"><span class="stage">${it.label}</span>${it.hint}.${it.id !== "mvp" && it.goal ? " " + it.goal : ""}</p>
      ${it.features && it.features.length ? html`<p class="feats">Features: ${it.features.map(function (f, i) {
        return html`${i ? ", " : ""}<a href=${"#live/" + f.id}><code class="id">${f.id}</code> ${f.title}</a>`; })}</p>` : null}
    </section>`;
  }

  function key(e) { return (e.t || "") + "|" + e.text; }
  function Feed(p) {
    if (!p.items.length) return html`<p class="empty">Nothing yet. What Chef and its agents do appears here as it happens.</p>`;
    return html`<ol class="feed" role="list">${p.items.map(function (e) {
      var k = key(e);
      return html`<li key=${k} class=${(p.fresh && p.fresh.has(k) ? "new " : "") + (e.status || "")}>
        <time datetime=${e.t} title=${new Date(e.t).toLocaleString()}>${secs(e.t, p.now) < 3600 ? ago(e.t, p.now) : clock(e.t)}</time>
        <span class="tag">${e.phase ? e.phase.toLowerCase() : e.kind || "note"}</span>
        <span class="tx"><${Txt} text=${e.text} />${e.agent ? html` <span class="muted">· ${e.agent}${e.status && e.status !== "working" ? ", " + e.status : ""}</span>` : null}</span></li>`;
    })}</ol>`;
  }

  function LiveBody(p) {
    var s = p.s, it = s.items[p.sel], b = buildOf(s, p.sel), more = sliceTitles(b);
    return html`<div class="wrap livegrid">
      <div class="maincol">
        <${Problems} s=${s} />
        ${b && b.slices && b.slices.length ? html`<${Slices} b=${b} />` : null}
        ${b ? html`<${Crew} b=${b} now=${p.now} more=${more} />` : null}
        ${b && b.started ? html`<${Trail} b=${b} more=${more} />`
          : b ? html`<p class="empty block">Steps and the timeline appear as the agents log their work.</p>` : null}
        <${Gate} it=${it} />
        <${About} it=${it} />
      </div>
      <aside class="feedcol" aria-labelledby="feed-h">
        <h2 id="feed-h">Feed${s.served ? html` <small>as it happens</small>` : null}</h2>
        <${Feed} items=${s.activity.slice(0, 40)} now=${p.now} fresh=${p.fresh} />
        ${s.activity.length > 40 ? html`<a class="go" href="#log">Full log <${Icon} name="arrow" /></a>` : null}
      </aside>
    </div>`;
  }

  /* ---------------------------------------------------------------- kanban */
  function Kanban(p) {
    var box = useRef(null);
    useFlip(box);
    return html`<div class=${"kanban " + (p.cls || "")} ref=${box} style=${"--cols:" + p.cols.length}>${p.cols.map(function (c) {
      return html`<section key=${c.key} class=${"col " + (c.cls || "")} aria-label=${c.label + ", " + c.cards.length}>
        <h3>${c.label}<span class="cn">${c.cards.length}</span></h3>${c.hint ? html`<p class="hint">${c.hint}</p>` : null}
        <ul role="list">${c.cards.map(function (k) { return html`<li key=${k.key} data-flip=${k.key} data-col=${c.key} class=${"card " + (k.cls || "")}>${k.body}</li>`; })}</ul>
      </section>`;
    })}</div>`;
  }

  function Board(p) {
    var s = p.s;
    var cols = s.board.map(function (st) {
      return { key: st.stage, label: st.label, hint: st.hint, cls: st.items.length ? "" : "nil", cards: st.items.map(function (id) {
        var it = s.items[id], b = buildOf(s, id), crew = working(b), step = b && b.started ? b.steps.filter(function (x) { return x.state === "now"; })[0] : null;
        var ok = it.checks.filter(function (c) { return c.ok; }).length, n = it.checks.length;
        var sl = b && b.slices || [], sd = sl.filter(function (x) { return x.state === "done"; }).length;
        return { key: id, cls: crew.length ? "busy" : "", body: html`<a href=${"#live/" + id}>
          <span class="ctop"><code class="id">${id === "mvp" ? "MVP" : id}</code>${crew.length ? html`<${Dot} on=${true} />` : null}
            ${it.moved ? html`<span class="muted small">moved <${Ago} t=${it.moved} now=${p.now} /></span>` : null}</span>
          <b class="ctitle">${id === "mvp" ? "The MVP" : it.title}</b>
          ${it.goal && id !== "mvp" ? html`<span class="cgoal">${it.goal}</span>` : id === "mvp" && it.features ? html`<span class="cgoal">${plural(it.features.length, "feature")}</span>` : null}
          ${step ? html`<span class="cstep"><b>${step.name}</b>${crew.length ? " · " + plural(crew.length, "agent") : ""}${sl.length ? " · " + sd + "/" + sl.length + " slices" : ""}</span>`
            : it.next && n ? html`<span class="cprog"><span class="track" aria-hidden="true"><i style=${"width:" + (100 * ok / n) + "%"}></i></span>${ok}/${n} to ${it.next}</span>` : null}
        </a>` };
      }) };
    });
    return html`<div class="wrap page"><${Problems} s=${s} /><${Kanban} cls="stages" cols=${cols} />
      ${s.dropped ? html`<p class="muted small">${plural(s.dropped, "feature")} dropped.</p>` : null}</div>`;
  }

  function Slices(p) {
    var b = p.b, crew = working(b), by = { next: [], now: [], done: [] };
    b.slices.forEach(function (x) { by[x.state].push(x); });
    function card(x) {
      return { key: x.id, cls: x.state === "now" && crew.length ? "busy" : "", body: html`<div>
        <span class="ctop"><code class="id">${x.id}</code>${x.state === "done" ? html`<${Icon} name="check" />` : null}</span>
        <b class="ctitle">${x.title}</b>
        ${x.state === "now" && crew.length ? html`<span class="agents">${crew.map(function (m, k) {
          return html`<span key=${m.agent} class="agent working" style=${"--k:" + k} title=${m.agent + " (" + m.role + "): " + m.last}><span aria-hidden="true">${initials(m.role)}</span><span class="sr">${m.agent}</span></span>`; })}</span>` : null}
      </div>` };
    }
    var cols = [["next", "To do"], ["now", "Doing"], ["done", "Done"]].map(function (c) {
      return { key: c[0], label: c[1], cls: c[0], cards: (c[0] === "done" ? by.done.slice().reverse() : by[c[0]]).map(card) };
    });
    return html`<section class="block" aria-labelledby="sl-h"><h2 id="sl-h">Slices <small>${by.done.length} of ${b.slices.length} done</small></h2>
      <${Kanban} cls="slices" cols=${cols} /></section>`;
  }

  /* ---------------------------------------------------------------- decisions */
  function Decisions(p) {
    var s = p.s, groups = {};
    s.questions.forEach(function (g) { groups[g.topic] = g.items; });
    var named = s.topics.map(function (t) { return t.name; });
    var orphan = s.questions.filter(function (g) { return named.indexOf(g.topic) < 0; });
    function Q(q) {
      return html`<details key=${q.id} id=${q.id} class="q"><summary><code class="id">${q.id}</code> ${q.title}
        ${q.blocking ? html` <span class="flag bad">blocking</span>` : null}${q.proposal ? html` <span class="flag">has a proposal</span>` : null}</summary>
        <p>${q.context || "No context written."}</p></details>`;
    }
    return html`<div class="wrap page">
      <section aria-labelledby="w-h" class="block first"><h2 id="w-h">Waiting on you</h2>
        ${s.proposed.length ? s.proposed.map(function (d) {
          var cmd = s.next.why.indexOf(d.id) === 0 ? s.next.command : "";
          return html`<article class="ask" key=${d.id} id=${d.id}>
            <h3><code class="id">${d.id}</code> ${d.title}</h3><p>${d.text}</p>
            ${d.answers.length ? html`<p class="muted">Answers ${d.answers.map(function (q, i) { return html`${i ? ", " : ""}<a href=${"#decisions/" + q}><${Txt} text=${q} /></a>`; })}</p>` : null}
            ${cmd ? html`<p class="settle">Settle it with <${Command} text=${cmd} /></p>` : null}
          </article>`;
        }) : html`<p class="empty">No decision waits on you.</p>`}
      </section>
      <section aria-labelledby="t-h" class="block"><h2 id="t-h">Topics and open questions</h2>
        ${s.topics.length || orphan.length ? html`<ul class="topics" role="list">${s.topics.map(function (t) {
          var qs = groups[t.name] || [], pc = t.total ? Math.round(100 * t.decided / t.total) : 0;
          return html`<li key=${t.name}>
            <div class="thead"><b>${t.name}</b>${t.later ? html`<span class="flag">later</span>` : null}<span class="muted">${t.status}</span>
              <span class="prog"><span class="track" aria-hidden="true"><i style=${"width:" + pc + "%"}></i></span>${t.total ? t.decided + " of " + t.total + " decided" : "no questions yet"}</span></div>
            ${t.scope ? html`<p class="muted">${t.scope}</p>` : null}
            ${qs.map(Q)}
          </li>`;
        })}${orphan.map(function (g) { return html`<li key=${g.topic}><div class="thead"><b>${g.topic}</b></div>${g.items.map(Q)}</li>`; })}</ul>`
          : html`<p class="empty">No topic yet.</p>`}
      </section>
      ${s.accepted_total ? html`<section aria-labelledby="d-h" class="block"><h2 id="d-h">Decided <small>${s.accepted_total}</small></h2>
        <ul class="decided" role="list">${s.accepted.map(function (d) {
          return html`<li key=${d.id} id=${d.id}><details><summary><code class="id">${d.id}</code> ${d.title}</summary><p>${d.text}</p></details></li>`; })}</ul>
        ${s.accepted_total > s.accepted.length ? html`<p class="muted">and ${s.accepted_total - s.accepted.length} earlier.</p>` : null}</section>` : null}
    </div>`;
  }

  /* ---------------------------------------------------------------- log */
  var KINDS = [["all", "All"], ["build", "Build"], ["decision", "Decisions"], ["question", "Questions"], ["feature", "Features"], ["note", "Notes"]];
  function Log(p) {
    var rows = p.s.activity.filter(function (e) { return p.kind === "all" || (e.kind || "note") === p.kind; }), days = [];
    rows.forEach(function (e) { var d = day(e.t); if (!days.length || days[days.length - 1][0] !== d) days.push([d, []]); days[days.length - 1][1].push(e); });
    return html`<div class="wrap page">
      ${days.length ? days.map(function (d, i) {
        return html`<section key=${d[0]} class=${"block" + (i ? "" : " first")}><h2>${d[0]}</h2><ol class="feed" role="list">${d[1].map(function (e) {
          return html`<li key=${key(e)} class=${e.status || ""}><time datetime=${e.t}>${clock(e.t)}</time>
            <span class="tag">${e.phase ? e.phase.toLowerCase() : e.kind || "note"}</span>
            <span class="tx">${e.item ? html`<a href=${"#live/" + e.item}>${e.item === "mvp" ? "MVP" : e.item}</a> ` : null}<${Txt} text=${e.text} />${e.agent ? html` <span class="muted">· ${e.agent}${e.model ? ", " + e.model : ""}${e.status && e.status !== "working" ? ", " + e.status : ""}</span>` : null}</span></li>`;
        })}</ol></section>`;
      }) : html`<p class="empty block first">Nothing of this kind yet.</p>`}
    </div>`;
  }

  /* ---------------------------------------------------------------- app */
  function route() {
    var parts = location.hash.replace(/^#\/?/, "").split("/"), v = OLD[parts[0]] || parts[0];
    var known = VIEWS.some(function (x) { return x[0] === v; });
    return { view: known ? v : "live", item: known ? decodeURIComponent(parts[1] || "") : "" };
  }

  function App(p) {
    var a = useState(p.initial), s = a[0], setS = a[1];
    var r = useState(route()), rt = r[0], setRt = r[1];
    var l = useState(p.initial.served ? "connecting" : "snapshot"), live = l[0], setLive = l[1];
    var n = useState(Date.now()), now = n[0], setNow = n[1];
    var y = useState(""), say = y[0], setSay = y[1];
    var th = useState(document.documentElement.dataset.theme === "light" ? "light" : "dark"), theme = th[0], setTheme = th[1];
    var f = useState("all"), kind = f[0], setKind = f[1];
    var first = useRef(true), lastCmd = useRef(s.next && s.next.command);
    var seen = useRef(new Set((p.initial.activity || []).map(key))), fresh = useRef(new Set());
    announce = setSay;

    useEffect(function () {
      function onHash() { setRt(route()); }
      window.addEventListener("hashchange", onHash);
      var t = setInterval(function () { setNow(Date.now()); }, p.initial.served ? 5000 : 60000);
      return function () { window.removeEventListener("hashchange", onHash); clearInterval(t); };
    }, []);

    useEffect(function () {             // follow the product folder while served
      if (!p.initial.served || !window.EventSource) return;
      var es = new EventSource("events");
      function load() {
        fetch("state.json", { cache: "no-store" }).then(function (x) { if (!x.ok) throw x.status; return x.json(); })
          .then(function (next) {
            (next.activity || []).forEach(function (e) { var k = key(e); if (!seen.current.has(k)) { seen.current.add(k); fresh.current.add(k); } });
            setS(next); setLive("live"); setNow(Date.now());
          }, function () { setLive("down"); });
      }
      es.onopen = function () { setLive("live"); };
      es.onerror = function () { setLive("down"); };
      es.addEventListener("ready", load);
      es.addEventListener("change", load);
      return function () { es.close(); };
    }, []);

    useEffect(function () {             // announce only a new next move
      var c = s.next && s.next.command;
      if (c && lastCmd.current && c !== lastCmd.current) setSay("Next move: " + c);
      lastCmd.current = c;
    }, [s.next && s.next.command]);

    useEffect(function () {             // a screen change moves focus to its heading
      if (first.current) { first.current = false; return; }
      if (rt.view === "decisions" && rt.item) {
        var d = document.getElementById(rt.item);
        if (d) {
          var det = d.tagName === "DETAILS" ? d : d.querySelector("details"); if (det) det.open = true;
          d.scrollIntoView({ block: "center" }); var fs = d.querySelector("summary") || d; if (fs.focus) fs.focus(); return;
        }
      }
      var hd = document.querySelector("header h1"); if (hd) hd.focus();
    }, [rt.view, rt.item]);

    function toggleTheme() {
      var t = theme === "light" ? "dark" : "light", root = document.documentElement;
      root.classList.add("theming");
      requestAnimationFrame(function () { requestAnimationFrame(function () { root.classList.remove("theming"); }); });
      if (t === "light") root.dataset.theme = "light"; else delete root.dataset.theme;
      try { localStorage.setItem("chef-theme", t); } catch (e) { /* storage blocked: the choice lasts this visit */ }
      setTheme(t); setSay("Theme: " + t);
    }

    var ok = !s.fatal;
    titles = s.titles || {};
    var sel = ok ? (s.items[rt.item] ? rt.item : (s.builds[0] && s.builds[0].item) || s.focus || Object.keys(s.items)[0]) : null;
    var busy = ok ? s.builds.filter(function (b) { return working(b).length; })[0] : null;
    var step = busy ? busy.steps.filter(function (x) { return x.state === "now"; })[0] : null;
    useEffect(function () {             // the browser tab says what is happening
      document.title = (step ? "● " + step.name + " · " + busy.item + " · " : "") + s.name + " · Chef";
    });
    var counts = ok ? { decisions: s.proposed.length + s.summary.open } : {};

    var heroBody, body;
    if (!ok) {
      heroBody = html`<div class="herobody page"><h1 tabindex="-1">${s.name}</h1></div>`;
      body = html`<div class="wrap page"><${Problems} s=${s} /></div>`;
    } else if (rt.view === "decisions") {
      heroBody = html`<div class="herobody page"><h1 tabindex="-1">Decisions</h1>
        <p class="nowsub">${plural(s.proposed.length, "decision")} waiting on you<span class="sep" aria-hidden="true">·</span>${plural(s.summary.open, "open question")}${s.summary.blocking ? ", " + s.summary.blocking + " blocking" : ""}<span class="sep" aria-hidden="true">·</span>${s.accepted_total} decided</p></div>`;
      body = html`<${Decisions} s=${s} />`;
    } else if (rt.view === "board") {
      heroBody = html`<div class="herobody page"><h1 tabindex="-1">Board</h1><p class="nowsub">Every item by stage. Cards move as the work moves.</p></div>`;
      body = html`<${Board} s=${s} now=${now} />`;
    } else if (rt.view === "log") {
      heroBody = html`<div class="herobody page"><h1 tabindex="-1">Log</h1><p class="nowsub">Everything Chef and its agents recorded, newest first.</p>
        <div class="filters" role="group" aria-label="Show">${KINDS.map(function (k) {
          return html`<button type="button" key=${k[0]} aria-pressed=${kind === k[0] ? "true" : "false"} onClick=${function () { setKind(k[0]); }}>${k[1]}</button>`;
        })}</div></div>`;
      body = html`<${Log} s=${s} kind=${kind} />`;
    } else if (sel) {
      heroBody = html`<${LiveHero} s=${s} sel=${sel} now=${now} />`;
      body = html`<${LiveBody} s=${s} sel=${sel} now=${now} fresh=${fresh.current} />`;
    } else {
      heroBody = html`<div class="herobody page"><h1 tabindex="-1">${s.name}</h1><p class="nowsub">No item yet. Capture one with /chef:idea.</p></div>`;
      body = null;
    }

    return html`<div class="app">
      <header class="hero"><div class="wrap">
        <${TopBar} s=${s} live=${live} now=${now} view=${rt.view} counts=${counts} theme=${theme} toggleTheme=${toggleTheme} />
        ${heroBody}
      </div></header>
      <main id="main">${body}</main>
      <footer class="wrap foot">Made by Chef from the product folder. Edit the files, not this page.${live === "snapshot" ? " Snapshot written " + s.at + "; run chef.py serve for a live page." : ""}</footer>
      <p class="sr" role="status">${say}</p>
    </div>`;
  }

  var initial = JSON.parse(document.getElementById("chef-state").textContent);
  var root = document.getElementById("root");
  root.textContent = "";
  preact.render(html`<${App} initial=${initial} />`, root);
})();
