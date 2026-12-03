/* Chef dashboard: renders the state chef.py writes into #chef-state, and when served, follows
   the live product folder (server-sent events, then /state.json). Preact and htm, no build step. */
(function () {
  var h = preact.h, useState = preactHooks.useState, useEffect = preactHooks.useEffect, useRef = preactHooks.useRef;
  var html = htm.bind(h);
  var VIEWS = [["live", "Live"], ["decisions", "Decisions"], ["log", "Log"]];
  var OLD = { today: "live", build: "live", board: "live", activity: "log" };   // links from earlier versions
  var ICONS = {
    check: "M5 12.5l4.5 4.5L19 7",
    copy: "M9 9h10v10H9zM5 15V5h10",
    theme: "M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z",
    arrow: "M5 12h14M13 6l6 6-6 6"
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
  function Dot(p) { return html`<span class=${"dot " + (p.on ? "on" : "")} aria-hidden="true"></span>`; }

  function Problems(p) {
    var s = p.s;
    if (s.fatal) return html`<p class="alert"><b>The product folder needs a fix.</b> ${s.fatal}</p>`;
    if (!s.problems || !s.problems.length) return null;
    var more = s.problems.length > 1 ? " and " + plural(s.problems.length - 1, "more problem") : "";
    return html`<p class="alert"><b>The product files need a fix:</b> ${s.problems[0]}${more}. <code>chef.py check</code> lists them all.</p>`;
  }

  /* ---------------------------------------------------------------- your move */
  function YourMove(p) {
    var s = p.s, rest = (s.todo || []).filter(function (t) { return t.command !== s.next.command; });
    return html`<section class="band" aria-labelledby="move-h"><div class="wrap bandin">
      <div class="move">
        <h2 id="move-h">Your move</h2>
        <${Command} text=${s.next.command} big=${true} />
        <p>${s.next.why}</p>
      </div>
      ${rest.length ? html`<div class="waits"><h3>Also waiting on you</h3><ul role="list">${rest.slice(0, 3).map(function (t) {
        var ref = /^([DQ]-\d{3})/.exec(t.text);
        return html`<li key=${t.text}>${t.command ? html`<span>${t.text}</span><${Command} text=${t.command} />`
          : ref ? html`<a href=${"#decisions/" + ref[1]}>${t.text}</a>` : t.text}</li>`;
      })}</ul>${rest.length > 3 ? html`<a href="#decisions">${plural(rest.length - 3, "more")}</a>` : null}</div>` : null}
    </div></section>`;
  }

  /* ---------------------------------------------------------------- now: one sentence */
  function Now(p) {
    var s = p.s, sel = p.sel, it = s.items[sel], b = buildOf(s, sel), last = s.activity[0], crew = working(b), head, sub;
    if (b && b.started) {
      var cur = b.steps.filter(function (x) { return x.state === "now"; })[0];
      head = html`${name(sel)} is in <em>${cur.name}</em>`;
      var failed = b.team.filter(function (m) { return m.state === "failed"; }).length;
      sub = html`${crew.length ? plural(crew.length, "agent") + " working" : "no agent is working right now"}${failed ? html`<span class="sep" aria-hidden="true">·</span><b class="bad">${plural(failed, "agent")} failed</b>` : null}`;
    } else if (b) {
      head = html`${name(sel)} is <em>building</em>`;
      sub = "the steps appear as the agents log them";
    } else {
      head = html`${name(sel)} is at <em>${it.label}</em>`;
      sub = it.hint;
    }
    return html`<header class="now">
      <h1 tabindex="-1">${head}</h1>
      <p class="nowsub">${crew.length ? html`<${Dot} on=${true} />` : null}${sub}${last ? html`<span class="sep" aria-hidden="true">·</span><span>last update <${Ago} t=${last.t} now=${p.now} /></span>` : null}</p>
      ${b && b.started ? html`<${Facts} b=${b} />` : null}
    </header>`;
  }

  function Facts(p) {
    var b = p.b;
    if (!b.slice && !b.round && !b.tests) return null;
    return html`<dl class="facts">
      ${b.slice ? html`<div><dt>Slice</dt><dd><b>${b.slice[0]}</b> of ${b.slice[1]}<span class="bars" aria-hidden="true">${Array.from({ length: b.slice[1] }, function (_, k) {
        return html`<i key=${k} class=${k < b.slice[0] - 1 ? "done" : k === b.slice[0] - 1 ? "now" : ""}></i>`; })}</span></dd></div>` : null}
      ${b.round ? html`<div><dt>Review round</dt><dd><b>${b.round}</b> of 3</dd></div>` : null}
      ${b.tests ? html`<div><dt>Tests passing</dt><dd><b>${b.tests}</b></dd></div>` : null}
    </dl>`;
  }

  /* ---------------------------------------------------------------- the pipeline */
  function Pipeline(p) {
    var s = p.s, here = s.board.map(function (st) { return st.stage; }).indexOf(s.items[p.sel].stage);
    return html`<section aria-labelledby="pipe-h" class="block">
      <h2 id="pipe-h">Pipeline <small>${plural(s.summary.items, "item")}, ${s.summary.shipped} shipped${s.dropped ? ", " + s.dropped + " dropped" : ""}. Choose one to see its stage.</small></h2>
      <ol class="pipe" role="list">${s.board.map(function (st, i) {
        var cls = i < here ? "past" : i === here ? "here" : "ahead";
        return html`<li key=${st.stage} class=${cls} aria-current=${i === here ? "step" : null}>
          <span class="sname">${st.label}</span>
          <span class="shint">${st.hint}</span>
          <span class="chips">${st.items.map(function (id) {
            var it = s.items[id], live = working(buildOf(s, id)).length;
            return html`<a key=${id} href=${"#live/" + id} class=${"chip " + (id === p.sel ? "sel" : "")} aria-current=${id === p.sel ? "true" : null}
              title=${it.title}>${live ? html`<${Dot} on=${true} />` : null}<b>${id === "mvp" ? "MVP" : id}</b>${id === "mvp" ? null : html`<span class="ct">${it.title}</span>`}</a>`;
          })}</span>
        </li>`;
      })}</ol>
    </section>`;
  }

  /* ---------------------------------------------------------------- stage detail */
  function Detail(p) {
    var s = p.s, it = s.items[p.sel], b = buildOf(s, p.sel);
    return html`<section aria-labelledby="detail-h" class="block detail">
      <h2 id="detail-h" tabindex="-1">${it.id === "mvp" ? "The MVP" : html`<code class="id">${it.id}</code> ${it.title}`}</h2>
      <p class="goal"><span class="stage">${it.label}</span>${it.hint}.${it.id !== "mvp" && it.goal ? " " + it.goal : ""}</p>
      ${it.features && it.features.length ? html`<p class="feats">Features: ${it.features.map(function (f, i) {
        return html`${i ? ", " : ""}<a href=${"#live/" + f.id}><code class="id">${f.id}</code> ${f.title}</a>`; })}</p>` : null}
      ${b && b.started ? html`<${Steps} b=${b} now=${p.now} /><${Crew} b=${b} now=${p.now} /><${Trail} b=${b} />`
        : b ? html`<p class="empty">The build has started. Its steps, crew and timeline appear here as the agents log their work.</p>` : null}
      <${Gate} it=${it} />
    </section>`;
  }

  function Steps(p) {
    var st = p.b.steps, cur = st.filter(function (x) { return x.state === "now"; })[0];
    return html`<div class="sub"><h3>Build steps</h3>
      <ol class="steps" role="list">${st.map(function (x, i) {
        var end = (st.slice(i + 1).filter(function (y) { return y.start; })[0] || {}).start, meta = "";
        if (x.state === "done") meta = x.start && end ? "took " + span((Date.parse(end) - Date.parse(x.start)) / 1000) : "done";
        if (x.state === "now") meta = x.start ? "running " + span(secs(x.start, p.now)) : "now";
        return html`<li key=${x.key} class=${x.state} aria-current=${x.state === "now" ? "step" : null}>
          <span class="bar" aria-hidden="true"></span>
          <b>${x.name}</b><span class="meta">${meta}</span>
        </li>`;
      })}</ol>
      <p class="stepnote"><b>${cur.name}:</b> ${cur.info} <span class="muted">Who: ${cur.who}.</span></p></div>`;
  }

  function Crew(p) {
    var team = p.b.team.slice().sort(function (a, b) { return ORDER[a.state] - ORDER[b.state]; });
    var on = team.filter(function (m) { return m.state !== "not started"; }), off = team.filter(function (m) { return m.state === "not started"; });
    return html`<div class="sub"><h3>Crew <small>${plural(working(p.b).length, "agent")} working</small></h3>
      <ul class="crew" role="list">${on.map(function (m, i) {
        return html`<li key=${m.agent + i} class=${m.state.replace(/ /g, "-")}>
          <span class="who"><${Dot} on=${m.state === "working"} /><code>${m.agent}</code><span class="model">${m.model}</span></span>
          <span class="role">${m.role}</span>
          <span class="doing">${m.last}</span>
          <span class="when">${m.state === "working" ? "working for " + span(secs(m.since, p.now)) : m.state + " " + ago(m.at, p.now)}</span>
        </li>`;
      })}</ul>
      ${off.length ? html`<p class="muted small">Not started yet: ${off.map(function (m) { return m.role + " (" + m.agent + ")"; }).join(", ")}.</p>` : null}
    </div>`;
  }

  function Trail(p) {
    var tr = p.b.trail, first = tr.slice(0, 8), more = tr.slice(8);
    function row(e, i) {
      return html`<li key=${e.t + i} class=${e.status}><time datetime=${e.t}>${clock(e.t)}</time><span class="tag">${e.phase.toLowerCase()}</span>
        <span class="tx">${e.text} <span class="muted">· ${e.agent}${e.status && e.status !== "working" ? ", " + e.status : ""}</span></span></li>`;
    }
    return html`<div class="sub"><h3>Build timeline <small>newest first</small></h3>
      <ol class="feed" role="list">${first.map(row)}</ol>
      ${more.length ? html`<details class="more"><summary>${more.length} earlier ${more.length === 1 ? "entry" : "entries"}</summary><ol class="feed" role="list">${more.map(row)}</ol></details>` : null}
    </div>`;
  }

  function Gate(p) {
    var it = p.it;
    if (!it.next) return html`<p class="muted">Shipped: nothing left.</p>`;
    var left = it.checks.filter(function (c) { return !c.ok; }).length;
    return html`<div class="sub"><h3>${left ? "Before " + it.next : "Ready for " + it.next} <small>${it.checks.length - left} of ${it.checks.length} done</small></h3>
      <ul class="gate" role="list">${it.checks.map(function (c) {
        return html`<li key=${c.text} class=${c.ok ? "ok" : "todo"}><span class="tick" aria-hidden="true">${c.ok ? html`<${Icon} name="check" />` : null}</span>
          <span class="sr">${c.ok ? "Done: " : "To do: "}</span><span class="ct">${c.text}</span>${c.command ? html`<${Command} text=${c.command} />` : null}</li>`;
      })}</ul></div>`;
  }

  /* ---------------------------------------------------------------- the feed */
  function key(e) { return (e.t || "") + "|" + e.text; }
  function Feed(p) {
    if (!p.items.length) return html`<p class="empty">Nothing yet. What Chef and its agents do appears here as it happens.</p>`;
    return html`<ol class="feed" role="list">${p.items.map(function (e) {
      var k = key(e);
      return html`<li key=${k} class=${(p.fresh && p.fresh.has(k) ? "new " : "") + (e.status || "")}>
        <time datetime=${e.t} title=${new Date(e.t).toLocaleString()}>${secs(e.t, p.now) < 3600 ? ago(e.t, p.now) : clock(e.t)}</time>
        <span class="tag">${e.phase ? e.phase.toLowerCase() : e.kind || "note"}</span>
        <span class="tx">${e.text}${e.agent ? html` <span class="muted">· ${e.agent}</span>` : null}</span></li>`;
    })}</ol>`;
  }

  function Live(p) {
    var s = p.s, sel = p.sel;
    return html`<div>
      <${YourMove} s=${s} />
      <div class="wrap livegrid">
        <div class="maincol">
          <${Problems} s=${s} />
          <${Now} s=${s} sel=${sel} now=${p.now} />
          <${Pipeline} s=${s} sel=${sel} />
          <${Detail} s=${s} sel=${sel} now=${p.now} />
        </div>
        <aside class="feedcol" aria-labelledby="feed-h">
          <h2 id="feed-h">Feed${s.served ? html` <small>as it happens</small>` : null}</h2>
          <${Feed} items=${s.activity.slice(0, 40)} now=${p.now} fresh=${p.fresh} />
          ${s.activity.length > 40 ? html`<a class="go" href="#log">Full log <${Icon} name="arrow" /></a>` : null}
        </aside>
      </div>
    </div>`;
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
      <h1 tabindex="-1">Decisions</h1>
      <p class="lede">${plural(s.proposed.length, "decision")} waiting on you · ${plural(s.summary.open, "open question")}${s.summary.blocking ? ", " + s.summary.blocking + " blocking" : ""} · ${s.accepted_total} decided</p>
      <section aria-labelledby="w-h" class="block"><h2 id="w-h">Waiting on you</h2>
        ${s.proposed.length ? s.proposed.map(function (d) {
          var cmd = s.next.why.indexOf(d.id) === 0 ? s.next.command : "";
          return html`<article class="ask" key=${d.id} id=${d.id}>
            <h3><code class="id">${d.id}</code> ${d.title}</h3><p>${d.text}</p>
            ${d.answers.length ? html`<p class="muted">Answers ${d.answers.map(function (q, i) { return html`${i ? ", " : ""}<a href=${"#decisions/" + q}>${q}</a>`; })}</p>` : null}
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
    var f = useState("all"), kind = f[0], setKind = f[1];
    var rows = p.s.activity.filter(function (e) { return kind === "all" || (e.kind || "note") === kind; }), days = [];
    rows.forEach(function (e) { var d = day(e.t); if (!days.length || days[days.length - 1][0] !== d) days.push([d, []]); days[days.length - 1][1].push(e); });
    return html`<div class="wrap page">
      <h1 tabindex="-1">Log</h1>
      <p class="lede">Everything Chef and its agents recorded, newest first.</p>
      <div class="filters" role="group" aria-label="Show">${KINDS.map(function (k) {
        return html`<button type="button" key=${k[0]} aria-pressed=${kind === k[0] ? "true" : "false"} onClick=${function () { setKind(k[0]); }}>${k[1]}</button>`;
      })}</div>
      ${days.length ? days.map(function (d) {
        return html`<section key=${d[0]} class="block"><h2>${d[0]}</h2><ol class="feed" role="list">${d[1].map(function (e) {
          return html`<li key=${key(e)} class=${e.status || ""}><time datetime=${e.t}>${clock(e.t)}</time>
            <span class="tag">${e.phase ? e.phase.toLowerCase() : e.kind || "note"}</span>
            <span class="tx">${e.item ? html`<a href=${"#live/" + e.item}>${e.item === "mvp" ? "MVP" : e.item}</a> ` : null}${e.text}${e.agent ? html` <span class="muted">· ${e.agent}${e.model ? ", " + e.model : ""}</span>` : null}</span></li>`;
        })}</ol></section>`;
      }) : html`<p class="empty">Nothing of this kind yet.</p>`}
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
    var th = useState(document.documentElement.dataset.theme || "auto"), theme = th[0], setTheme = th[1];
    var ac = useState(document.documentElement.dataset.accent || "herb"), accent = ac[0], setAccent = ac[1];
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
          d.scrollIntoView({ block: "center" }); var f = d.querySelector("summary") || d; if (f.focus) f.focus(); return;
        }
      }
      var hd = document.getElementById(rt.view === "live" && rt.item ? "detail-h" : "") || document.querySelector("main h1");
      if (hd) hd.focus();
    }, [rt.view, rt.item]);

    // Cycle one setting kept on <html> and in storage; the first value is the default and removes the attribute.
    function cycle(order, cur, k, attr, set, word) {
      var t = order[(order.indexOf(cur) + 1) % order.length], root = document.documentElement;
      if (t === order[0]) delete root.dataset[attr]; else root.dataset[attr] = t;
      try { localStorage.setItem(k, t); } catch (e) { /* storage blocked: the choice lasts this visit */ }
      set(t); setSay(word + ": " + t);
    }
    function cycleTheme() { cycle(["auto", "dark", "light"], theme, "chef-theme", "theme", setTheme, "Theme"); }
    function cycleAccent() { cycle(["herb", "ocean", "plum", "slate"], accent, "chef-accent", "accent", setAccent, "Colour"); }

    var ok = !s.fatal;
    var sel = ok ? (s.items[rt.item] ? rt.item : (s.builds[0] && s.builds[0].item) || s.focus || Object.keys(s.items)[0]) : null;
    var busy = ok ? s.builds.filter(function (b) { return working(b).length; })[0] : null;
    var step = busy ? busy.steps.filter(function (x) { return x.state === "now"; })[0] : null;
    useEffect(function () {             // the browser tab says what is happening
      document.title = (step ? "● " + step.name + " · " + busy.item + " · " : "") + s.name + " · Chef";
    });
    var last = ok && s.activity[0];
    var liveWord = { snapshot: "Snapshot from " + s.at, connecting: "Connecting…", live: "Live", down: "Reconnecting…" }[live];
    var counts = ok ? { decisions: s.proposed.length + s.summary.open } : {};

    var body = !ok ? html`<div class="wrap page"><h1 tabindex="-1">${s.name}</h1><${Problems} s=${s} /></div>`
      : rt.view === "decisions" ? html`<${Decisions} s=${s} />`
      : rt.view === "log" ? html`<${Log} s=${s} />`
      : sel ? html`<${Live} s=${s} sel=${sel} now=${now} fresh=${fresh.current} />`
      : html`<div class="wrap page"><h1 tabindex="-1">${s.name}</h1><p class="empty">No item yet. Capture one with /chef:idea.</p></div>`;

    return html`<div class="app">
      <header class="top"><div class="wrap topin">
        <a class="brand" href="#live"><svg class="mark" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 20h10M8 17h8v3H8zM8 17c-3-1-4.5-3.5-3.5-6S8 8 9 8.5C9.5 6 11 5 12 5s2.5 1 3 3.5c1-.5 3.5 0 4.5 2.5s-.5 5-3.5 6" /></svg>${s.name}</a>
        <nav aria-label="Screens"><ul role="list">${VIEWS.map(function (v) {
          return html`<li key=${v[0]}><a href=${"#" + v[0]} aria-current=${rt.view === v[0] ? "page" : null}>${v[1]}${counts[v[0]] ? html`<span class="n">${counts[v[0]]}</span>` : null}</a></li>`;
        })}</ul></nav>
        <div class="tools">
          <span class=${"livestate " + live} role="status"><${Dot} on=${live === "live"} />${liveWord}${live === "live" && last ? html`<span class="muted"> · ${ago(last.t, now)}</span>` : null}</span>
          <button type="button" class="tool" onClick=${cycleTheme} aria-label=${"Theme: " + theme + ". Switch"} title=${"Theme: " + theme}><${Icon} name="theme" /></button>
          <button type="button" class="tool" onClick=${cycleAccent} aria-label=${"Colour: " + accent + ". Switch"} title=${"Colour: " + accent}><span class="swatch"></span></button>
        </div>
      </div></header>
      <main id="main">${body}</main>
      <footer class="wrap foot">Made by Chef from the product folder. Edit the files, not this page.${live === "snapshot" ? " Run chef.py serve for a live page." : ""}</footer>
      <p class="sr" role="status">${say}</p>
    </div>`;
  }

  var initial = JSON.parse(document.getElementById("chef-state").textContent);
  var root = document.getElementById("root");
  root.textContent = "";
  preact.render(html`<${App} initial=${initial} />`, root);
})();
