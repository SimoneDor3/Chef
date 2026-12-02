/* Chef dashboard: renders the state chef.py writes into #chef-state, and when served, follows
   the live product folder (server-sent events, then /state.json). Preact and htm, no build step. */
(function () {
  var h = preact.h, useState = preactHooks.useState, useEffect = preactHooks.useEffect, useRef = preactHooks.useRef;
  var html = htm.bind(h);
  var VIEWS = [["today", "Today"], ["build", "Build"], ["board", "Board"], ["decisions", "Decisions"], ["activity", "Activity"]];
  var ICONS = {
    today: "M9 6h11M9 12h11M9 18h11M4 6l1.2 1.2L7.5 5M4 12l1.2 1.2L7.5 11M4 18l1.2 1.2L7.5 17",
    build: "M3 12h2.5M9.5 12h5M18.5 12H21M7.5 10a2 2 0 1 1 0 4a2 2 0 1 1 0-4M16.5 10a2 2 0 1 1 0 4a2 2 0 1 1 0-4",
    board: "M4 5h16v14H4zM9.5 5v14M14.5 5v14",
    decisions: "M5 5h14v10h-8l-4 4v-4H5z",
    activity: "M3 12h4l2.5-6 5 12 2.5-6h4",
    check: "M5 12.5l4.5 4.5L19 7",
    copy: "M9 9h10v10H9zM5 15V5h10",
    close: "M6 6l12 12M18 6L6 18",
    theme: "M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z",
    arrow: "M5 12h14M13 6l6 6-6 6"
  };
  var announce = function () {};

  function Icon(p) {
    return html`<svg class=${"icon " + (p.cls || "")} viewBox="0 0 24 24" aria-hidden="true"><path d=${ICONS[p.name]} /></svg>`;
  }

  function ago(t, now) {
    var s = Math.round((now - Date.parse(t)) / 1000);
    if (isNaN(s)) return "";
    return s < 45 ? "just now" : s < 3600 ? Math.round(s / 60) + " min ago" : s < 86400 ? Math.round(s / 3600) + " h ago" : Math.round(s / 86400) + " d ago";
  }
  function Time(p) { return p.t ? html`<time datetime=${p.t}>${ago(p.t, p.now)}</time>` : null; }
  function plural(n, w) { return n + " " + w + (n === 1 ? "" : "s"); }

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

  function Copy(p) {
    var st = useState(false), done = st[0], setDone = st[1];
    function click() {
      copyText(p.text).then(function () {
        setDone(true); announce("Copied " + p.text);
        setTimeout(function () { setDone(false); }, 1400);
      }, function () { announce("Copy failed: select the command and copy it by hand"); });
    }
    return html`<button type="button" class="copy" onClick=${click} aria-label=${done ? "Copied" : "Copy " + p.text}>
      <${Icon} name=${done ? "check" : "copy"} />${done ? "Copied" : "Copy"}</button>`;
  }

  function Command(p) {
    return html`<div class=${"command " + (p.big ? "big" : "")}><code>${p.text}</code><${Copy} text=${p.text} /></div>`;
  }

  function Status(p) { return html`<span class=${"status " + p.state.replace(/ /g, "-")}>${p.state}</span>`; }

  function initials(role) { return role.split(" ").map(function (w) { return w[0]; }).join("").slice(0, 2).toUpperCase(); }

  /* the six build steps as stations on a line; the agents at work sit on the current one */
  function Stations(p) {
    var b = p.build, crew = (b.team || []).filter(function (m) { return m.state === "working"; });
    return html`<ol class=${"stations " + (p.big ? "big" : "")} role="list">${b.steps.map(function (st) {
      var here = st.state === "now" ? crew : [];
      return html`<li key=${st.key} class=${st.state} aria-current=${st.state === "now" ? "step" : null}>
        <span class="node">${st.state === "done" ? html`<${Icon} name="check" />` : null}</span>
        <span class="sname">${st.name}</span>
        ${p.big && here.length ? html`<span class="crew">${here.map(function (m) {
          return html`<span class="token" title=${m.role + ": " + m.agent}><span aria-hidden="true">${initials(m.role)}</span><span class="sr">${m.role}</span></span>`;
        })}</span>` : null}
      </li>`;
    })}</ol>`;
  }

  function Problems(p) {
    var s = p.s;
    if (s.fatal) return html`<div class="alert"><b>The product folder needs a fix.</b> ${s.fatal}</div>`;
    if (!s.problems || !s.problems.length) return null;
    var more = s.problems.length > 1 ? " and " + plural(s.problems.length - 1, "more problem") : "";
    return html`<div class="alert"><b>The product files need a fix:</b> ${s.problems[0]}${more}. <code>chef.py check</code> lists them all.</div>`;
  }

  function Feed(p) {
    if (!p.items.length) return html`<p class="empty">Nothing yet. What Chef and its agents do appears here as it happens.</p>`;
    return html`<ol class="feed" role="list">${p.items.map(function (e, i) {
      return html`<li key=${(e.t || "") + i}><${Time} t=${e.t} now=${p.now} /><span class="kind">${e.kind || "note"}</span>
        <span class="what">${e.text}${e.agent ? html` <span class="muted">· ${e.agent}</span>` : null}</span></li>`;
    })}</ol>`;
  }

  function todos(s) {
    return (s.todo || []).filter(function (t) { return t.command !== s.next.command; });
  }

  function Today(p) {
    var s = p.s, sm = s.summary, rest = todos(s), last = s.activity[0];
    return html`<div class="view">
      <h1 tabindex="-1">Today</h1>
      <p class="lede">${sm.shipped} of ${sm.items} shipped · ${plural(sm.open, "open question")}${sm.blocking ? " (" + sm.blocking + " blocking)" : ""} · ${sm.decided} decided</p>
      <${Problems} s=${s} />
      <section class="card turn" aria-labelledby="turn-h">
        <h2 id="turn-h">Your turn <span class="count">${1 + rest.length}</span></h2>
        <ol class="tickets" role="list">
          <li class="ticket lead"><${Command} text=${s.next.command} big=${true} /><p>${s.next.why}</p></li>
          ${rest.map(function (t) {
            var ref = /^([DQ]-\d{3})/.exec(t.text);
            return html`<li class="ticket" key=${t.text}><p>${t.text}</p>${t.command ? html`<${Command} text=${t.command} />`
              : ref ? html`<a class="more" href=${"#decisions/" + ref[1]}>Review it <${Icon} name="arrow" /></a>` : null}</li>`;
          })}
        </ol>
      </section>
      ${s.builds.length ? html`<section aria-labelledby="line-h"><h2 id="line-h">On the line</h2>${s.builds.map(function (b) {
        var cur = b.started ? b.steps.find(function (x) { return x.state === "now"; }) : null;
        var n = b.started ? b.team.filter(function (m) { return m.state === "working"; }).length : 0;
        return html`<a class="card linecard" href="#build" key=${b.item}>
          <span class="lc-head"><b>${b.title}</b><span class="go">Open the build <${Icon} name="arrow" /></span></span>
          ${b.started ? html`<${Stations} build=${b} /><span class="muted">${cur.name}: ${n ? plural(n, "agent") + " working" : "no agent working right now"}</span>`
                      : html`<span class="muted">The build has started; its steps appear as the agents work.</span>`}
        </a>`;
      })}</section>` : null}
      <section aria-labelledby="pipe-h"><h2 id="pipe-h">Pipeline</h2>
        <ol class="pipeline" role="list">${s.board.map(function (st) {
          return html`<li key=${st.stage} class=${st.items.length ? "" : "empty"}><a href="#board"><b>${st.items.length}</b><span>${st.label}</span></a></li>`;
        })}</ol>
      </section>
      <section aria-labelledby="latest-h"><h2 id="latest-h">Latest</h2>
        ${last && html`<p class="nowline"><span class=${"dot " + (s.served ? "on" : "")}></span><b>${s.served ? "Right now" : "Last recorded"}</b> ${last.text}${last.agent ? " · " + last.agent : ""} <${Time} t=${last.t} now=${p.now} /></p>`}
        <${Feed} items=${s.activity.slice(1, 6)} now=${p.now} />
        ${s.activity.length > 6 ? html`<a class="more" href="#activity">All activity <${Icon} name="arrow" /></a>` : null}
      </section>
    </div>`;
  }

  function Build(p) {
    var s = p.s;
    return html`<div class="view"><h1 tabindex="-1">Build</h1>
      ${s.builds.length ? null : html`<p class="empty">Nothing is being built. When an item reaches Building, its steps and its team show here.</p>`}
      ${s.builds.map(function (b) {
        if (!b.started) return html`<section class="card" key=${b.item}><h2>${b.title}</h2><p class="empty">The build has started; its steps appear here as the agents work.</p></section>`;
        var cur = b.steps.find(function (x) { return x.state === "now"; });
        return html`<section class="card" key=${b.item} aria-label=${"Build of " + b.title}>
          <h2>${b.title}</h2>
          <${Stations} build=${b} big=${true} />
          <p class="stepnote"><b>${cur.name}.</b> ${cur.info} <span class="muted">Who: ${cur.who}.</span></p>
          <div class="facts">
            ${b.slice ? html`<span>Slice ${b.slice[0]} of ${b.slice[1]}<span class="bars" aria-hidden="true">${Array.from({ length: b.slice[1] }, function (_, k) {
              return html`<i class=${k < b.slice[0] - 1 ? "done" : k === b.slice[0] - 1 ? "now" : ""}></i>`; })}</span></span>` : null}
            ${b.round ? html`<span>Review round ${b.round} of 3</span>` : null}
            ${b.tests ? html`<span>Tests passing: ${b.tests}</span>` : null}
          </div>
          <div class="tablewrap"><table class="team">
            <caption class="sr">The team on ${b.title}</caption>
            <thead><tr><th scope="col">Role</th><th scope="col">Agent</th><th scope="col">Model</th><th scope="col">Status</th><th scope="col">Doing now</th></tr></thead>
            <tbody>${b.team.map(function (m, i) {
              return html`<tr key=${m.agent + i} class=${m.state.replace(/ /g, "-")}>
                <th scope="row"><b>${m.role}</b><small>${m.does}</small></th><td><code>${m.agent}</code></td><td>${m.model}</td>
                <td><${Status} state=${m.state} /></td><td class="doing">${m.doing}${m.t ? html` <${Time} t=${m.t} now=${p.now} />` : null}</td></tr>`;
            })}</tbody></table></div>
        </section>`;
      })}
    </div>`;
  }

  function ItemLink(p) {
    var it = p.it;
    return html`<a class=${"item " + (p.focus ? "focus" : "")} href=${"#board/" + it.id}>
      <b>${it.id !== "mvp" ? html`<code class="id">${it.id}</code> ` : null}${it.title}</b>
      <small>${it.id === "mvp" ? plural((it.features || []).length, "feature") + (it.adopted ? ", adopted" : "") : it.goal}</small></a>`;
  }

  function Board(p) {
    var s = p.s;
    return html`<div class="view"><h1 tabindex="-1">Board</h1>
      <p class="lede">Every item, by stage. Open one to see what is left before its next stage.${s.dropped ? " " + plural(s.dropped, "dropped idea") + " not shown." : ""}</p>
      <ol class="card stagelist" role="list">${s.board.map(function (st) {
        return html`<li key=${st.stage} class=${"stagerow " + (st.items.length ? "" : "empty")}>
          <div class="sl"><b>${st.label}</b><span>${st.hint}</span></div>
          <div class="items">${st.items.map(function (i) { return html`<${ItemLink} key=${i} it=${s.items[i]} focus=${i === s.focus} />`; })}</div>
        </li>`;
      })}</ol>
    </div>`;
  }

  function Drawer(p) {
    var it = p.it, ref = useRef(null);
    useEffect(function () {
      var d = ref.current;
      if (d && !d.open) d.showModal();
      function closed() { if (location.hash.indexOf("#board/") === 0) location.hash = "#board"; }
      d.addEventListener("close", closed);
      return function () { d.removeEventListener("close", closed); };
    }, []);
    var left = it.checks.filter(function (c) { return !c.ok; }).length;
    return html`<dialog class="drawer" ref=${ref} aria-labelledby="drawer-h">
      <header><h2 id="drawer-h">${it.id !== "mvp" ? html`<code class="id">${it.id}</code> ` : null}${it.title}</h2>
        <button type="button" class="iconbtn" aria-label="Close" onClick=${function () { ref.current.close(); }}><${Icon} name="close" /></button></header>
      <p class="stage"><${Status} state=${it.label} /> ${it.hint}${it.adopted && typeof it.adopted === "string" ? " · adopted " + it.adopted : ""}</p>
      <p>${it.goal}</p>
      ${it.features && it.features.length ? html`<h3>Features in the MVP</h3><ul class="plain" role="list">${it.features.map(function (f) {
        return html`<li key=${f.id}><code class="id">${f.id}</code> ${f.title}</li>`; })}</ul>` : null}
      ${it.next ? html`<h3>${left ? "Left before " + it.next.toLowerCase() : "Ready for " + it.next.toLowerCase()}</h3>
        <ul class="checks" role="list">${it.checks.map(function (c) {
          return html`<li key=${c.text} class=${c.ok ? "ok" : "todo"}>${c.ok ? html`<${Icon} name="check" />` : html`<span class="ring" aria-hidden="true"></span>`}
            <span class="sr">${c.ok ? "Done: " : "To do: "}</span><span class="ct">${c.text}</span>${c.command ? html`<${Command} text=${c.command} />` : null}</li>`;
        })}</ul>` : html`<p class="muted">Shipped: nothing left.</p>`}
    </dialog>`;
  }

  function Decision(p) {
    var d = p.d;
    return html`<article class="decision" id=${d.id}>
      <h3><code class="id">${d.id}</code> ${d.title}</h3><p>${d.text}</p>
      ${d.answers.length ? html`<p class="muted">Answers ${d.answers.map(function (q, i) { return html`${i ? ", " : ""}<a href=${"#decisions/" + q}>${q}</a>`; })}</p>` : null}
    </article>`;
  }

  function Decisions(p) {
    var s = p.s;
    return html`<div class="view"><h1 tabindex="-1">Decisions</h1>
      <section aria-labelledby="wait-h"><h2 id="wait-h">Waiting on you <span class="count">${s.proposed.length}</span></h2>
        ${s.proposed.length ? html`<div class="card stack">${s.proposed.map(function (d) { return html`<${Decision} key=${d.id} d=${d} />`; })}</div>`
                            : html`<p class="empty">No decision waits on you.</p>`}
      </section>
      <div class="split">
        <section aria-labelledby="q-h"><h2 id="q-h">Open questions</h2>
          ${s.questions.length ? s.questions.map(function (g) {
            return html`<div class="group" key=${g.topic}><h3>${g.topic} <span class="count">${g.items.length}</span></h3>
              <div class="rows">${g.items.map(function (q) {
                return html`<details key=${q.id} id=${q.id}><summary><code class="id">${q.id}</code> ${q.title}
                  ${q.blocking ? html` <${Status} state="blocking" />` : null}${q.proposal ? html` <${Status} state="has a proposal" />` : null}</summary>
                  <p>${q.context || "No context written."}</p></details>`;
              })}</div></div>`;
          }) : html`<p class="empty">No question is open.</p>`}
          ${s.accepted_total ? html`<h2>Decided <span class="count">${s.accepted_total}</span></h2>
            <details class="fold" id="decided"><summary>Show what was decided</summary><div class="stack">${s.accepted.map(function (d) { return html`<${Decision} key=${d.id} d=${d} />`; })}
            ${s.accepted_total > s.accepted.length ? html`<p class="muted">and ${s.accepted_total - s.accepted.length} earlier.</p>` : null}</div></details>` : null}
        </section>
        <section aria-labelledby="t-h"><h2 id="t-h">Topics</h2>
          ${s.topics.length ? html`<div class="tablewrap"><table class="topics"><thead><tr><th scope="col">Topic</th><th scope="col">Status</th><th scope="col">Questions</th></tr></thead>
            <tbody>${s.topics.map(function (t) {
              return html`<tr key=${t.name}><th scope="row"><b>${t.name}</b>${t.later ? html` <span class="muted">· later</span>` : null}<small>${t.scope}</small></th>
                <td>${t.status}</td><td>${t.total ? t.decided + " of " + t.total + " decided" : "no questions yet"}</td></tr>`;
            })}</tbody></table></div>` : html`<p class="empty">No topic yet.</p>`}
        </section>
      </div>
    </div>`;
  }

  function Activity(p) {
    return html`<div class="view"><h1 tabindex="-1">Activity</h1><p class="lede">What Chef and its agents did, newest first.</p>
      <div class="card"><${Feed} items=${p.s.activity} now=${p.now} /></div></div>`;
  }

  function route() {
    var parts = location.hash.replace(/^#\/?/, "").split("/");
    var known = VIEWS.some(function (v) { return v[0] === parts[0]; });
    return { view: known ? parts[0] : "today", item: known ? decodeURIComponent(parts[1] || "") : "" };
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
    announce = setSay;

    useEffect(function () {
      function onHash() { setRt(route()); }
      window.addEventListener("hashchange", onHash);
      var t = setInterval(function () { setNow(Date.now()); }, 30000);
      return function () { window.removeEventListener("hashchange", onHash); clearInterval(t); };
    }, []);

    useEffect(function () {             // follow the product folder while served
      if (!p.initial.served || !window.EventSource) return;
      var es = new EventSource("events");
      function load() {
        fetch("state.json", { cache: "no-store" }).then(function (x) { if (!x.ok) throw x.status; return x.json(); })
          .then(function (next) { setS(next); setLive("live"); }, function () { setLive("down"); });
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
        if (d) { if (d.tagName === "DETAILS") d.open = true; d.scrollIntoView({ block: "center" }); var f = d.querySelector("summary") || d; if (f.focus) f.focus(); return; }
      }
      if (!rt.item) { var hd = document.querySelector("main h1"); if (hd) hd.focus(); }
    }, [rt.view, rt.item]);

    // Cycle one setting kept on <html> and in storage; the first value is the default and removes the attribute.
    function cycle(order, cur, key, attr, set, word) {
      var t = order[(order.indexOf(cur) + 1) % order.length], root = document.documentElement;
      if (t === order[0]) delete root.dataset[attr]; else root.dataset[attr] = t;
      try { localStorage.setItem(key, t); } catch (e) { /* storage blocked: the choice lasts this visit */ }
      set(t); setSay(word + ": " + t);
    }
    function cycleTheme() { cycle(["auto", "dark", "light"], theme, "chef-theme", "theme", setTheme, "Theme"); }
    function cycleAccent() {
      cycle(["herb", "ocean", "plum", "slate"], accent, "chef-accent", "accent", setAccent, "Colour");
    }

    var counts = s.fatal ? {} : {
      today: 1 + todos(s).length, build: s.builds.length, board: s.summary.items,
      decisions: s.proposed.length + s.summary.open
    };
    var working = !s.fatal && s.builds.some(function (b) { return (b.team || []).some(function (m) { return m.state === "working"; }); });
    var View = { today: Today, build: Build, board: Board, decisions: Decisions, activity: Activity }[rt.view];
    var it = !s.fatal && rt.view === "board" && rt.item && s.items[rt.item];
    var liveWord = { snapshot: "Snapshot " + s.at, connecting: "Connecting", live: "Live", down: "Reconnecting" }[live];

    return html`<div class="shell">
      <header class="rail">
        <a class="brand" href="#today"><svg class="mark" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 20h10M8 17h8v3H8zM8 17c-3-1-4.5-3.5-3.5-6S8 8 9 8.5C9.5 6 11 5 12 5s2.5 1 3 3.5c1-.5 3.5 0 4.5 2.5s-.5 5-3.5 6" /></svg>
          <span><b>${s.name}</b><small>Chef</small></span></a>
        <nav aria-label="Screens"><ul role="list">${VIEWS.map(function (v) {
          var c = counts[v[0]];
          return html`<li key=${v[0]}><a href=${"#" + v[0]} aria-current=${rt.view === v[0] ? "page" : null}>
            <${Icon} name=${v[0]} /><span>${v[1]}</span>
            ${v[0] === "build" && working ? html`<span class="dot on" title="agents at work"></span>` : null}
            ${c ? html`<span class="n">${c}</span>` : null}</a></li>`;
        })}</ul></nav>
        <div class="railfoot">
          <span class=${"livestate " + live} role="status" title=${live === "snapshot" ? "Run chef.py serve for a live page" : ""}><span class="dot"></span>${liveWord}</span>
          <button type="button" class="themebtn" onClick=${cycleTheme} title="Switch between auto, dark and light"><${Icon} name="theme" />Theme: ${theme}</button>
          <button type="button" class="themebtn" onClick=${cycleAccent} title="Switch between herb, ocean, plum and slate"><span class="swatch"></span>Colour: ${accent}</button>
        </div>
      </header>
      <main id="main">${s.fatal ? html`<div class="view"><h1 tabindex="-1">${s.name}</h1><${Problems} s=${s} /></div>` : html`<${View} s=${s} now=${now} />`}
        <footer>Made by Chef from the product folder. Edit the files, not this page.</footer></main>
      <p class="sr" role="status">${say}</p>
      ${it ? html`<${Drawer} key=${rt.item} it=${it} />` : null}
    </div>`;
  }

  var initial = JSON.parse(document.getElementById("chef-state").textContent);
  var root = document.getElementById("root");
  root.textContent = "";
  preact.render(html`<${App} initial=${initial} />`, root);
})();
