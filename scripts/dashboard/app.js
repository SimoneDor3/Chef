/* Chef dashboard: renders the state chef.py writes into #chef-state, and when served, follows
   the live product folder (server-sent events, then /state.json). Preact and htm, no build step.
   Four screens, one question each: Inbox (what waits on me), Build (how it is going),
   Product (what it is), Decisions (what we settled). */
(function () {
  var h = preact.h, useState = preactHooks.useState, useEffect = preactHooks.useEffect, useRef = preactHooks.useRef;
  var html = htm.bind(h);
  var VIEWS = [["inbox", "Inbox"], ["build", "Build"], ["product", "Product"], ["decisions", "Decisions"]];
  var OLD = { live: "inbox", today: "inbox", board: "product", log: "activity" };   // links from earlier versions
  var ICONS = {
    check: "M5 12.5l4.5 4.5L19 7",
    copy: "M9 9h10v10H9zM5 15V5h10",
    moon: "M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z",
    sun: "M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6L7 7M17 17l1.4 1.4M5.6 18.4L7 17M17 7l1.4-1.4M12 8a4 4 0 1 1 0 8a4 4 0 1 1 0-8",
    arrow: "M5 12h14M13 6l6 6-6 6",
    chev: "M9 6l6 6-6 6",
    back: "M9 14L4 9l5-5M4 9h11a5 5 0 0 1 0 10h-3",
    alert: "M12 8v5M12 16.5v.5M10.3 4.3L2.6 18a2 2 0 0 0 1.7 3h15.4a2 2 0 0 0 1.7-3L13.7 4.3a2 2 0 0 0-3.4 0z"
  };
  var announce = function () {};

  function Icon(p) {
    return html`<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d=${ICONS[p.name]} /></svg>`;
  }

  /* ---------------------------------------------------------------- time */
  function secs(t, now) { var s = (now - Date.parse(t)) / 1000; return isNaN(s) ? null : Math.max(0, s); }
  function span(s) {
    if (s === null) return "";
    if (s < 60) return "under a minute";
    if (s < 3600) return Math.round(s / 60) + " min";
    if (s < 86400) { var hr = Math.floor(s / 3600), m = Math.round((s % 3600) / 60); return hr + " h" + (m ? " " + m + " min" : ""); }
    return Math.round(s / 86400) + " d";
  }
  function between(a, b) { return a && b ? span((Date.parse(b) - Date.parse(a)) / 1000) : ""; }
  function ago(t, now) { var s = secs(t, now); return s === null ? "" : s < 60 ? "just now" : span(s) + " ago"; }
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

  /* ---------------------------------------------------------------- ids read with their title */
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
      out.push(t && text.indexOf(t) < 0 ? html`<span class="ref"><span class="rt">${t}</span> <code class="id">${id}</code></span>` : id);
      at = start + id.length;
    }
    out.push(text.slice(at));
    return out;
  }
  function sliceTitles(b) {
    var o = {}; (b && b.slices || []).forEach(function (x) { if (!/^\d+$/.test(x.id)) o[x.id] = x.title; }); return o;
  }
  function Title(p) {        /* "Pantry list F-002": the words first, the id after */
    return html`<span class="title">${p.text}${p.id && p.id !== p.text ? html` <code class="id">${p.id}</code>` : null}</span>`;
  }

  /* ---------------------------------------------------------------- shared bits */
  function itemName(s, id) { return id === "mvp" ? "The MVP" : (s.items[id] || {}).title || id; }
  function itemId(id) { return id === "mvp" ? "" : id; }
  function buildOf(s, id) { return s.builds.filter(function (b) { return b.item === id; })[0]; }
  function working(b) { return b && b.started ? b.team.filter(function (m) { return m.state === "working"; }) : []; }
  function stepNow(b) { return b && b.started ? b.steps.filter(function (x) { return x.state === "now"; })[0] : null; }
  function sliceNow(b) { return b ? (b.slices || []).filter(function (x) { return x.state === "now"; })[0] : null; }
  function Dot(p) { return html`<span class=${"dot " + (p.on ? "on" : "")} aria-hidden="true"></span>`; }

  function Problems(p) {
    var s = p.s;
    if (s.fatal) return html`<p class="alert"><b>The product folder needs a fix.</b> ${s.fatal}</p>`;
    if (!s.problems || !s.problems.length) return null;
    var more = s.problems.length > 1 ? " and " + plural(s.problems.length - 1, "more problem") : "";
    return html`<p class="alert"><b>The product files need a fix:</b> ${s.problems[0]}${more}. <code>chef.py check</code> lists them all.</p>`;
  }

  /* ---------------------------------------------------------------- the two flows: nodes on a line */
  function Flow(p) {
    var here = p.nodes.map(function (n) { return n.state; }).indexOf("here");
    return html`<ol class=${"flow " + p.cls} role="list" aria-label=${p.label} style=${"--n:" + p.nodes.length}>${p.nodes.map(function (n, i) {
      var cls = n.state + (i > 0 && i <= here ? " in-on" : "") + (i < here ? " out-on" : "");
      return html`<li key=${n.key} class=${cls} style=${"--i:" + i} aria-current=${n.state === "here" ? "step" : null}>
        <span class="disc" aria-hidden="true">${n.disc}</span>
        <span class="nbody"><span class="lbl">${n.label}</span>${n.meta ? html`<span class="meta">${n.meta}</span>` : null}${n.extra || null}</span>
      </li>`;
    })}</ol>`;
  }

  function StageFlow(p) {      /* the seven stages, with their items; the line runs to the focus */
    var s = p.s, cur = (s.items[p.sel] || {}).stage, at = s.board.map(function (st) { return st.stage; }).indexOf(cur);
    var nodes = s.board.map(function (st, i) {
      return {
        key: st.stage, label: st.label, state: i < at ? "done" : i === at ? "here" : "ahead",
        disc: html`<b>${st.items.length}</b>`,
        extra: st.items.length ? html`<span class="chips">${st.items.map(function (id) {
          var live = working(buildOf(s, id)).length;
          return html`<a key=${id} href=${"#product/" + id} class="chip" title=${itemName(s, id)}>${live ? html`<${Dot} on=${true} />` : null}${itemName(s, id)}</a>`;
        })}</span>` : null
      };
    });
    return html`<${Flow} cls="pipeline" label="Stages" nodes=${nodes} />`;
  }

  function StepFlow(p) {       /* the six build steps of the current slice */
    var b = p.b, st = b.steps;
    var nodes = st.map(function (x, i) {
      var end = (st.slice(i + 1).filter(function (y) { return y.start; })[0] || {}).start, meta = "";
      if (x.state === "done") meta = end && x.start && Date.parse(end) - Date.parse(x.start) >= 60000 ? "took " + between(x.start, end) : "done";
      if (x.state === "now") meta = x.start ? "for " + span(secs(x.start, p.now)) : "now";
      return {
        key: x.key, label: x.name, meta: meta, state: x.state === "now" ? "here" : x.state === "done" ? "done" : "ahead",
        disc: x.state === "done" ? html`<${Icon} name="check" />` : html`<b>${i + 1}</b>`
      };
    });
    return html`<${Flow} cls="steps" label="Build steps" nodes=${nodes} />`;
  }

  /* ---------------------------------------------------------------- inbox */
  function Questions(p) {
    return html`<div class="answers">${p.qs.map(function (q) {
      return html`<div key=${q.id} class="answered">
        <p class="qline"><span class="lead">Question</span> <${Title} text=${q.title} id=${q.id} />${q.blocking ? html` <span class="flag bad">blocking</span>` : null}</p>
        ${q.context ? html`<p class="muted">${q.context}</p>` : null}
        ${q.options.length ? html`<ul class="opts" role="list">${q.options.map(function (o) { return html`<li key=${o}>${o}</li>`; })}</ul>` : null}
      </div>`;
    })}</div>`;
  }

  function Kind(p) {             /* the card's kind, and a mark when it is the next move */
    return html`<p class="kind">${p.text}${p.next ? html` <span class="flag turn">next move</span>` : null}</p>`;
  }

  function GapCard(p) {
    var c = p.c, s = p.s;
    return html`<article class="card ask rise" style=${"--i:" + (p.i || 0)} id=${c.key} aria-labelledby=${c.key + "-h"}>
      <${Kind} text="Found during the build" next=${p.next} />
      <h2 id=${c.key + "-h"}><${Title} text=${c.title} id=${c.id} /></h2>
      <p>Nobody decided this before the build of <a href=${"#build/" + c.item}>${itemName(s, c.item)}</a>${/^build /.test(c.found) ? html`, so slice <b>${c.found.slice(6)}</b> is paused until you settle it` : ""}.</p>
      ${c.context ? html`<p class="muted">${c.context}</p>` : null}
      ${c.options.length ? html`<ul class="opts" role="list">${c.options.map(function (o) { return html`<li key=${o}>${o}</li>`; })}</ul>` : null}
      <div class="act"><span>Settle it in Claude Code</span><${Command} text=${c.command} /></div>
    </article>`;
  }

  function StuckCard(p) {
    var c = p.c, s = p.s;
    return html`<article class="card ask rise" style=${"--i:" + (p.i || 0)} id=${c.key} aria-labelledby=${c.key + "-h"}>
      <${Kind} text="Your call" next=${p.next} />
      <h2 id=${c.key + "-h"}>Slice <${Title} text=${c.title} id=${/^\d+$/.test(c.slice) ? "" : c.slice} /> failed its checks 3 times</h2>
      <p>Last report, from <code>${c.agent}</code>: <${Txt} text=${c.text} /></p>
      <p class="muted">Another round, a smaller slice, or accept it as it is.</p>
      <div class="act"><span>Decide in Claude Code</span><${Command} text=${c.command} /></div>
    </article>`;
  }

  function DecisionCard(p) {
    var d = p.d;
    return html`<article class="card ask rise" style=${"--i:" + (p.i || 0)} id=${d.id} aria-labelledby=${d.id + "-h"}>
      <${Kind} text="Decision to approve" next=${p.next} />
      <h2 id=${d.id + "-h"}><${Title} text=${d.title} id=${d.id} /></h2>
      ${d.questions.length ? html`<${Questions} qs=${d.questions} />` : null}
      <div class="proposal"><p class="lead">Chef proposes</p><p>${d.text}</p>${d.why ? html`<p class="muted">Why: ${d.why}</p>` : null}</div>
      <div class="act"><span>Say yes or no in Claude Code</span><${Command} text=${d.command} /></div>
    </article>`;
  }

  function PlanCard(p) {
    var c = p.c, s = p.s;
    return html`<article class="card ask rise" style=${"--i:" + (p.i || 0)} id=${c.key} aria-labelledby=${c.key + "-h"}>
      <${Kind} text="Plan and crew to approve" next=${p.next} />
      <h2 id=${c.key + "-h"}>Build plan for ${itemName(s, c.item)}</h2>
      ${c.slices.length ? html`<div><p class="lead">${plural(c.slices.length, "slice")}, in order</p>
        <ol class="plain">${c.slices.map(function (x) { return html`<li key=${x.id}><${Title} text=${x.title} id=${/^\d+$/.test(x.id) ? "" : x.id} /></li>`; })}</ol></div>` : null}
      ${c.risks.length ? html`<div><p class="lead">Risks</p><ul class="plain">${c.risks.map(function (r) { return html`<li key=${r}>${r}</li>`; })}</ul></div>` : null}
      ${c.crew.length ? html`<div><p class="lead">Crew</p><${CrewFlow} team=${c.crew} />
        <table class="crewt"><tbody>${c.crew.map(function (r) {
          return html`<tr key=${r.role + r.agent}><th scope="row">${r.role}</th><td><code>${r.agent}</code></td><td class="muted">${r.model}</td></tr>`; })}</tbody></table></div>` : null}
      <div class="act"><span>Approve or change it in Claude Code</span><${Command} text=${c.command} /></div>
    </article>`;
  }

  function ReadyCard(p) {
    var c = p.c, s = p.s;
    return html`<article class="card ask rise" style=${"--i:" + (p.i || 0)} id=${c.key} aria-labelledby=${c.key + "-h"}>
      <${Kind} text="Ready for the next stage" next=${p.next} />
      <h2 id=${c.key + "-h"}><a href=${"#product/" + c.item}><${Title} text=${itemName(s, c.item)} id=${itemId(c.item)} /></a></h2>
      <p>Every check for <b>${c.to}</b> passes. It moves from ${c.from} to ${c.to} once you say yes.</p>
      <div class="act"><span>Say yes in Claude Code</span><${Command} text=${c.command} /></div>
    </article>`;
  }

  function BuildLine(p) {      /* one running build in one line, like a deploy row */
    var s = p.s, b = p.b, step = stepNow(b), sl = sliceNow(b), crew = working(b);
    var state = !b.plan.approved ? (b.plan.waits ? "plan waits for your yes" : "planner is writing the plan")
      : step ? step.name + (crew.length ? " · " + plural(crew.length, "agent") + " at work" : "") : "starting";
    return html`<a class="row runhead" href=${"#build/" + b.item}>
      <${Dot} on=${crew.length > 0} />
      <span class="rmain"><b>${itemName(s, b.item)}</b>${sl ? html` <span class="muted">· ${sl.title}</span>` : null}</span>
      <span class="rmeta">${state}${step && step.start ? " · " + span(secs(step.start, p.now)) : ""}</span>
      <${Icon} name="arrow" /></a>`;
  }

  function Inbox(p) {
    var s = p.s, cards = s.inbox, nx = s.next, first = cards[0];
    var covered = first && first.command === nx.command;      /* the top card already is the next move */
    var CARD = { decision: DecisionCard, plan: PlanCard, gap: GapCard, stuck: StuckCard, ready: ReadyCard };
    return html`<div class="wrap page">
      <header class="phead"><h1 tabindex="-1">Inbox</h1>
        <p class="sub">${cards.length ? plural(cards.length, "thing") + " " + (cards.length === 1 ? "waits" : "wait") + " on you"
          : nx.yours ? "Nothing to approve. Your next move is below" : "Nothing waits on you"}</p></header>
      <${Problems} s=${s} />
      ${covered ? null : nx.yours ? html`<section class="next rise" aria-labelledby="next-h"><h2 id="next-h" class="lead">Your next move</h2>
          <${Command} text=${nx.command} big=${true} /><p class="muted"><${Txt} text=${nx.why} /></p></section>`
        : html`<section class="next calm rise" aria-labelledby="next-h"><h2 id="next-h" class="lead"><${Dot} on=${true} />In progress</h2>
          <p><${Txt} text=${nx.why.replace(/; nothing waits on you$/, "")} /></p><p class="small muted">If the session stopped, resume it with <code>${nx.command}</code></p></section>`}
      <div class="cards">${cards.map(function (c, i) {
        var Card = CARD[c.kind] || ReadyCard;
        return html`<${Card} key=${c.key} c=${c} d=${c} s=${s} i=${i} next=${i === 0 && covered} />`;
      })}</div>
      ${s.builds.length ? html`<section class="block" aria-labelledby="run-h"><h2 id="run-h">Being built</h2>
        ${s.builds.map(function (b) { return html`<div class="runbuild" key=${b.item}><${BuildLine} s=${s} b=${b} now=${p.now} />
          ${b.started ? html`<${LiveMap} s=${s} b=${b} now=${p.now} />` : null}</div>`; })}</section>` : null}
    </div>`;
  }

  /* ---------------------------------------------------------------- build */
  /* the crew as a flow: each step with who does it, the hand-offs, the way back and the owner's two yeses */
  var FLOW = [
    { key: "PLAN", name: "Plan", roles: ["Planner"], gate: "you approve" },
    { key: "TESTS", name: "Tests first", roles: ["Tester"] },
    { key: "BUILD", name: "Build", roles: ["Builder"] },
    { key: "VERIFY", name: "Verify", roles: ["Tester", "QA"] },
    { key: "REVIEW", name: "Review", roles: null },
    { key: "DONE", name: "Done", roles: [], gate: "you sign off" }
  ];
  var FLOW_ROLES = ["Planner", "Tester", "Builder", "QA"];

  function CrewFlow(p) {       /* one compact line: each step and who does it; agents and models are in the crew table */
    var team = p.team || [], at = p.step || "";
    var step = function (st) {
      var here = st.key === at, seen = {};
      var who = team.filter(function (m) {
        var ok = st.roles ? st.roles.indexOf(m.role) >= 0 : FLOW_ROLES.indexOf(m.role) < 0;
        var k = m.role.replace(/ reviewer$/, "");
        if (!ok || seen[k]) return false;
        seen[k] = 1; return true;
      });
      return html`<li class=${"fs" + (here ? " here" : "")} key=${st.key} aria-current=${here ? "step" : null}>
        <span class="fsn">${st.name}</span>
        <span class="fsw">${st.key === "DONE" ? html`<b>You</b>` : who.map(function (m, i) {
          var live = here && m.state === "working";
          return html`<b key=${m.role} class=${live ? "on" : ""} title=${m.agent + (m.model ? " · " + m.model : "")}>${live ? html`<${Dot} on=${true} />` : null}${m.role.replace(/ reviewer$/, "")}${live ? html`<span class="sr"> (at work)</span>` : null}</b>`;
        })}</span>
        ${st.gate ? html`<span class="fsg">${st.gate}</span>` : null}
      </li>`;
    };
    return html`<figure class="crewflow">
      <ol class="fline" role="list" aria-label="Who does each build step">${FLOW.map(step)}</ol>
      <div class="floop" aria-hidden="true"><span>problems go back · up to 3 rounds</span></div>
      <figcaption class="sr">Problems found in Verify or Review go back to Build, up to 3 rounds; then you decide.</figcaption>
    </figure>`;
  }

  function SliceRows(p) {
    return html`<ol class="slices" role="list">${p.rows.map(function (x) {
      var meta = x.state === "done" ? (x.start && x.end && Date.parse(x.end) - Date.parse(x.start) >= 60000 ? between(x.start, x.end) : "done") : "";
      return html`<li key=${x.id} class=${x.state}>
        <span class="mark" aria-hidden="true">${x.state === "done" ? html`<${Icon} name="check" />` : null}</span>
        <span class="sr">${x.state === "done" ? "Done: " : "To do: "}</span>
        <span class="st"><${Title} text=${x.title} id=${/^\d+$/.test(x.id) ? "" : x.id} /></span>
        <span class="sm">${meta}</span></li>`;
    })}</ol>`;
  }

  function SliceList(p) {      /* the slice at work on top; what is next and what is done fold away */
    var b = p.b, now = sliceNow(b), crew = working(b);
    var next = b.slices.filter(function (x) { return x.state === "next"; }), done = b.slices.filter(function (x) { return x.state === "done"; });
    return html`<div class="slicebox">
      ${now ? html`<div class="slice-now" key=${now.id} aria-current="step">
        <span class="mark" aria-hidden="true"></span>
        <div><p class="lead">${crew.length ? "Being built" : "Current slice"}</p>
          <p class="st"><${Title} text=${now.title} id=${/^\d+$/.test(now.id) ? "" : now.id} /></p>
          <p class="small muted">${now.phase || "starting"}${now.start ? " · for " + span(secs(now.start, p.now)) : ""}${crew.length ? " · " + crew.map(function (m) { return m.role; }).join(", ") : ""}</p></div></div>` : null}
      ${next.length ? html`<details class="sgroup" open=${!now}><summary><${Icon} name="chev" />Up next <small>${next.length}</small></summary><${SliceRows} rows=${next} /></details>` : null}
      ${done.length ? html`<details class="sgroup"><summary><${Icon} name="chev" />Done <small>${done.length}</small></summary><${SliceRows} rows=${done} /></details>` : null}
    </div>`;
  }

  /* the live map: Chef on top, a line to each agent of this step; a line flows while its agent works,
     and a result runs back up to Chef when it ends. Only what the log records: no progress, no scores. */
  var MAP_MAX = 4;
  function mapCrew(b) {
    var step = stepNow(b), sl = sliceNow(b);
    if (!step) return [];
    return b.team.filter(function (m) {
      if (m.state === "not started" || m.phase !== step.key) return false;
      var at = /^(\d+)\s*\//.exec(m.slice);           // "2/5": the slice by its place in the plan
      return !sl || !m.slice || m.slice.toLowerCase() === sl.id.toLowerCase() || !!(at && b.slice && +at[1] === b.slice[0]);
    });
  }
  function LiveMap(p) {
    var s = p.s, b = p.b, step = stepNow(b), sl = sliceNow(b), more = sliceTitles(b);
    var crew = mapCrew(b), shown = crew.slice(0, MAP_MAX), n = Math.max(shown.length, 1);
    var waits = b.plan.waits || s.inbox.some(function (c) { return c.item === b.item; });
    var was = useRef(null), seen = useRef(null);
    var states = {}; shown.forEach(function (m) { states[m.agent] = m.state; });
    var back = {};                          // agents that ended since the last render: their result runs back
    if (was.current) shown.forEach(function (m) { if (was.current[m.agent] === "working" && m.end) back[m.agent] = 1; });
    useEffect(function () { was.current = states; });
    var log = (b.trail || []).slice(0, 4), fresh = {};
    if (seen.current) log.forEach(function (e) { if (!seen.current[e.t + e.text]) fresh[e.t + e.text] = 1; });
    useEffect(function () { var o = {}; (b.trail || []).forEach(function (e) { o[e.t + e.text] = 1; }); seen.current = o; });
    var where = (step ? step.name : "Starting") + (sl ? " · slice " + (/^\d+$/.test(sl.id) ? sl.id : sl.id + " " + sl.title) : "");
    var kind = function (m) { return { working: "work", failed: "fail", waiting: "wait" }[m.state] || "ok"; };
    var busy = crew.some(function (m) { return m.state === "working"; });
    return html`<div class="livemap">
      <div class=${"mchef" + (waits ? " waits" : busy ? " on" : "")}><b>Chef</b><span>${waits ? "Waits for you" : where}</span></div>
      ${shown.length ? html`<svg class="wires" viewBox="0 0 100 56" preserveAspectRatio="none" aria-hidden="true">${shown.map(function (m, i) {
        var x = (i + 0.5) * 100 / n, d = "M50 0 C50 28 " + x + " 28 " + x + " 56";
        return html`<g key=${m.agent}><path class=${kind(m)} d=${d} pathLength="100" />
          ${back[m.agent] ? html`<path key=${m.end} class=${"run " + kind(m)} d=${d} pathLength="100" />` : null}</g>`;
      })}</svg>` : null}
      ${shown.length ? html`<ul class="mcards" role="list" style=${"--n:" + n}>${shown.map(function (m, i) {
        var k = kind(m);
        return html`<li key=${m.agent} class=${k} style=${"--i:" + i}>
          <p class="mtop"><${Dot} on=${k === "work"} />${m.role}<span class="mres">${k === "work" ? html`<span class="sr">at work</span>`
            : k === "wait" ? "waiting" : k === "fail" ? html`<${Icon} name="alert" />fail` : html`<${Icon} name="check" />pass`}</span></p>
          <p><${Txt} text=${m.doing || m.last} more=${more} /></p>
          <p class="small muted">${k === "work" || k === "wait" ? "for " + span(secs(m.since, p.now)) : between(m.since, m.end) || "ended"}${m.tokens ? " · " + m.tokens.toLocaleString() + " tokens" : ""}${m.model ? " · " + m.model : ""}</p></li>`;
      })}</ul>` : html`<p class="mnone muted">${waits ? "Nothing runs until you answer." : "No agent is at work right now."}</p>`}
      ${crew.length > MAP_MAX ? html`<p class="small muted mmore">and ${plural(crew.length - MAP_MAX, "more agent")}</p>` : null}
      ${log.length ? html`<ol class="feed mlog" role="list">${log.map(function (e) {
        return html`<li key=${e.t + e.text} class=${(e.status || "") + (fresh[e.t + e.text] ? " new" : "")}><time datetime=${e.t}>${clock(e.t)}</time>
          <span class="tx"><${Txt} text=${e.text} more=${more} /> <span class="muted">· ${e.agent || "Chef"}${e.status && e.status !== "working" ? ", " + e.status : ""}</span></span></li>`;
      })}</ol>` : null}
    </div>`;
  }

  function Timeline(p) {
    var tr = p.rows, more = p.more;
    return html`<ol class="feed" role="list">${tr.map(function (e, i) {
      return html`<li key=${e.t + i} class=${e.status || ""}><time datetime=${e.t}>${clock(e.t)}</time>
        <span class="tx"><${Txt} text=${e.text} more=${more} /> <span class="muted">· ${e.agent || "Chef"}${e.status && e.status !== "working" ? ", " + e.status : ""}</span></span></li>`;
    })}</ol>`;
  }

  function Build(p) {
    var s = p.s, b = buildOf(s, p.item) || s.builds[0];
    if (!b) return html`<div class="wrap page"><header class="phead"><h1 tabindex="-1">Build</h1>
      <p class="sub">Nothing is being built. An item comes here once its design is locked.</p></header>
      <p><a class="go" href="#product">See every item <${Icon} name="arrow" /></a></p></div>`;
    var step = stepNow(b), sl = sliceNow(b), more = sliceTitles(b), crew = working(b);
    var done = (b.slices || []).filter(function (x) { return x.state === "done"; }).length;
    var open = b.problems.filter(function (x) { return !x.fixed; });
    var others = s.builds.filter(function (x) { return x.item !== b.item; });
    return html`<div class="wrap page">
      <header class="phead">
        <p class="kicker">Building${others.length ? html` · also ${others.map(function (o, i) { return html`${i ? ", " : ""}<a href=${"#build/" + o.item}>${itemName(s, o.item)}</a>`; })}` : null}</p>
        <h1 tabindex="-1"><${Title} text=${itemName(s, b.item)} id=${itemId(b.item)} /></h1>
        <p class="sub">${!b.plan.approved ? (b.plan.waits ? html`The plan and crew wait for your yes. <a href="#inbox">Open the Inbox</a>` : "The planner is writing the plan and choosing the crew")
          : step ? html`${crew.length ? html`<${Dot} on=${true} />` : null}${sl ? html`Slice <b>${sl.title}</b> is in ${step.name}` : html`In ${step.name}`}${crew.length ? ", " + plural(crew.length, "agent") + " at work" : ""}`
          : "The agents log the steps as they start"}</p>
      </header>
      ${b.started ? html`<section class="stepbox" aria-labelledby="steps-h"><h2 id="steps-h" class="lead">${sl ? "Steps of slice " + (/^\d+$/.test(sl.id) ? sl.id : sl.id + " " + sl.title) : "Steps"}</h2>
        <${StepFlow} b=${b} now=${p.now} /></section>` : null}
      ${b.started ? html`<section class="block" aria-labelledby="now-h"><h2 id="now-h">At work</h2><${LiveMap} s=${s} b=${b} now=${p.now} /></section>` : null}
      <div class="buildgrid">
        <section aria-labelledby="sl-h"><h2 id="sl-h">Slices <small>${b.slices.length ? done + " of " + b.slices.length + " done" : "listed once the plan is written"}</small></h2>
          ${b.slices.length ? html`<${SliceList} b=${b} now=${p.now} />` : null}</section>
        <div>
          ${b.tests || b.round ? html`<section class="block small-block"><h2>Checks</h2><dl class="kv">
            ${b.tests ? html`<div><dt>Tests passing</dt><dd>${b.tests}</dd></div>` : null}
            ${b.round ? html`<div><dt>Review round</dt><dd>${b.round} of 3</dd></div>` : null}</dl></section>` : null}
          ${b.tokens && b.tokens.total ? html`<section class="block small-block"><h2>Tokens <small>${b.tokens.total.toLocaleString()} so far</small></h2><dl class="kv">
            ${b.tokens.roles.map(function (r) { return html`<div key=${r[0]}><dt>${r[0]}</dt><dd>${r[1].toLocaleString()}</dd></div>`; })}</dl></section>` : null}
          ${b.problems.length ? html`<section class="block small-block" aria-labelledby="pb-h"><h2 id="pb-h">Problems <small>${open.length ? open.length + " open" : "all resolved"}</small></h2>
            <ul class="probs" role="list">${b.problems.map(function (x, i) {
              return html`<li key=${x.t + i} class=${x.fixed ? "fixed" : "open"}><${Icon} name=${x.fixed ? "check" : "alert"} />
                <div><p><span class="sr">${x.fixed ? "Resolved: " : "Open: "}</span><${Txt} text=${x.text} more=${more} /> <span class="muted">· ${x.agent}, <${Ago} t=${x.t} now=${p.now} /></span></p>
                ${x.fixed ? html`<p class="muted">Resolved: <${Txt} text=${x.fixed} more=${more} />, <${Ago} t=${x.fixed_t} now=${p.now} /></p>` : null}</div></li>`;
            })}</ul></section>` : null}
        </div>
      </div>
      ${b.team.length ? html`<section class="flowbox" aria-labelledby="cf-h"><h2 id="cf-h">Crew and flow <small>a fresh agent per step; checkers never see the code</small></h2>
        <${CrewFlow} team=${b.team} step=${step ? step.key : ""} /></section>` : null}
      ${b.trail.length ? html`<details class="fold"><summary>Timeline of ${itemName(s, b.item)} <small>${plural(b.trail.length, "event")}</small></summary>
        <${Timeline} rows=${b.trail} more=${more} /><a class="go" href="#activity">All activity <${Icon} name="arrow" /></a></details>` : null}
      ${b.team.length ? html`<details class="fold"><summary>Crew table <small>${b.plan.approved ? "approved by you" : "not approved yet"}</small></summary>
        <table class="crewt"><thead><tr><th scope="col">Role</th><th scope="col">Agent</th><th scope="col">Model</th><th scope="col">State</th></tr></thead><tbody>${b.team.map(function (m, i) {
          return html`<tr key=${m.agent + i}><th scope="row">${m.role}</th><td><code>${m.agent}</code></td><td class="muted">${m.model}</td><td>${m.state}</td></tr>`;
        })}</tbody></table></details>` : null}
    </div>`;
  }

  /* ---------------------------------------------------------------- product */
  function ItemRow(p) {
    var s = p.s, it = s.items[p.id], b = buildOf(s, p.id), step = stepNow(b), sl = sliceNow(b);
    var left = it.checks.filter(function (c) { return !c.ok; }).length;
    var status = step ? step.name + (sl ? " · " + sl.title : "") : it.next ? (left ? plural(left, "check") + " before " + it.next : "ready for " + it.next) : "shipped";
    return html`<li><a class="row item" href=${"#product/" + p.id}>
      <span class="rmain"><b><${Title} text=${itemName(s, p.id)} id=${itemId(p.id)} /></b>
        ${it.goal ? html`<span class="muted">${it.goal}</span>` : null}
        ${it.features && it.features.length ? html`<span class="muted">${it.features.map(function (f) { return f.title; }).join(" · ")}</span>` : null}</span>
      <span class="rmeta">${working(b).length ? html`<${Dot} on=${true} />` : null}${status}</span><${Icon} name="arrow" /></a></li>`;
  }

  function Product(p) {
    var s = p.s, groups = s.board.slice().reverse().filter(function (st) { return st.items.length; });
    return html`<div class="wrap page">
      <header class="phead"><h1 tabindex="-1">${s.name}</h1>${s.vision ? html`<p class="sub">${s.vision}</p>` : null}</header>
      <${Problems} s=${s} />
      <section class="stagebox" aria-label="Stages"><${StageFlow} s=${s} sel=${s.focus} /></section>
      ${groups.map(function (g) {
        return html`<section key=${g.stage} class="block" aria-labelledby=${"g-" + g.stage}><h2 id=${"g-" + g.stage}>${g.label} <small>${g.hint}</small></h2>
          <ul class="rows" role="list">${g.items.map(function (id) { return html`<${ItemRow} key=${id} s=${s} id=${id} />`; })}</ul></section>`;
      })}
      ${s.dropped ? html`<p class="muted small block">${plural(s.dropped, "feature")} dropped.</p>` : null}
    </div>`;
  }

  function Item(p) {
    var s = p.s, it = s.items[p.id], b = buildOf(s, p.id), left = it.checks.filter(function (c) { return !c.ok; }).length;
    var refs = (it.refs || []).filter(function (r) { return titles[r]; });
    return html`<div class="wrap page">
      <header class="phead"><p class="kicker"><a href="#product">Product</a> · ${it.label}</p>
        <h1 tabindex="-1"><${Title} text=${itemName(s, p.id)} id=${itemId(p.id)} /></h1>
        ${it.goal ? html`<p class="sub">${it.goal}</p>` : null}
        ${b ? html`<p><a class="go" href=${"#build/" + p.id}>Follow the build <${Icon} name="arrow" /></a></p>` : null}</header>
      <section class="stagebox" aria-label="Stages"><${StageFlow} s=${s} sel=${p.id} /></section>
      <div class="itemgrid">
        <div>
          ${it.scope && it.scope.length ? html`<section class="block"><h2>Scope</h2><ul class="plain">${it.scope.map(function (x) { return html`<li key=${x}>${x}</li>`; })}</ul></section>` : null}
          ${it.criteria && it.criteria.length ? html`<section class="block"><h2>Acceptance criteria</h2><ul class="plain">${it.criteria.map(function (x) { return html`<li key=${x}>${x}</li>`; })}</ul></section>` : null}
          ${it.features && it.features.length ? html`<section class="block"><h2>Features</h2><ul class="rows" role="list">${it.features.map(function (f) {
            return html`<li key=${f.id}><a class="row" href=${"#product/" + f.id}><span class="rmain"><${Title} text=${f.title} id=${f.id} /></span><${Icon} name="arrow" /></a></li>`; })}</ul></section>` : null}
          ${!it.scope.length && !it.criteria.length && !(it.features || []).length ? html`<p class="muted block">Scope and acceptance criteria are written during discovery.</p>` : null}
        </div>
        <div>
          ${it.next ? html`<section class="block"><h2>Before ${it.next} <small>${it.checks.length - left} of ${it.checks.length} done</small></h2>
            <ul class="gate" role="list">${it.checks.map(function (c) {
              return html`<li key=${c.text} class=${c.ok ? "ok" : "todo"}><span class="tick" aria-hidden="true">${c.ok ? html`<${Icon} name="check" />` : null}</span>
                <span class="sr">${c.ok ? "Done: " : "To do: "}</span><span class="ct"><${Txt} text=${c.text} /></span>${c.command ? html`<${Command} text=${c.command} />` : null}</li>`;
            })}</ul></section>` : html`<section class="block"><h2>Shipped</h2></section>`}
          ${refs.length ? html`<section class="block"><h2>Questions and decisions</h2><ul class="plain">${refs.map(function (r) {
            return html`<li key=${r}><a href=${"#decisions/" + r}><${Title} text=${titles[r]} id=${r} /></a></li>`; })}</ul></section>` : null}
        </div>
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
      return html`<details key=${q.id} id=${q.id} class="q" open=${q.blocking || !!q.proposed}><summary><${Title} text=${q.title} id=${q.id} />
        ${q.blocking ? html` <span class="flag bad">blocking</span>` : null}${q.proposed ? html` <span class="flag turn">proposal waits on you</span>` : null}</summary>
        <div class="qbody">${q.context ? html`<p>${q.context}</p>` : null}
          ${q.options.length ? html`<ul class="opts" role="list">${q.options.map(function (o) { return html`<li key=${o}>${o}</li>`; })}</ul>` : null}
          ${q.proposed ? html`<p>Chef proposes: <a href=${"#inbox"}><${Txt} text=${q.proposed} /></a></p>` : null}
          ${!q.context && !q.options.length ? html`<p class="muted">No context written yet.</p>` : null}</div></details>`;
    }
    return html`<div class="wrap page">
      <header class="phead"><h1 tabindex="-1">Decisions</h1>
        <p class="sub">${plural(s.summary.open, "open question")}${s.summary.blocking ? ", " + s.summary.blocking + " blocking" : ""} · ${s.accepted_total} decided${s.proposed.length ? html` · <a href="#inbox">${plural(s.proposed.length, "proposal")} in your Inbox</a>` : null}</p></header>
      <section aria-labelledby="t-h" class="block"><h2 id="t-h">Open questions</h2>
        ${s.topics.length || orphan.length ? html`<ul class="topics" role="list">${s.topics.map(function (t) {
          var qs = groups[t.name] || [];
          return html`<li key=${t.name}>
            <div class="thead"><b>${t.name}</b>${t.later ? html`<span class="flag">later</span>` : null}
              <span class="prog muted">${t.total ? t.decided + " of " + t.total + " decided" : "no questions yet"}</span></div>
            ${t.scope ? html`<p class="muted">${t.scope}</p>` : null}
            ${qs.length ? qs.map(Q) : html`<p class="muted small">Nothing open.</p>`}
          </li>`;
        })}${orphan.map(function (g) { return html`<li key=${g.topic}><div class="thead"><b>${g.topic}</b></div>${g.items.map(Q)}</li>`; })}</ul>`
          : html`<p class="empty">No topic yet.</p>`}
      </section>
      ${s.accepted_total ? html`<section aria-labelledby="d-h" class="block"><h2 id="d-h">Decided <small>${s.accepted_total}</small></h2>
        <ul class="decided" role="list">${s.accepted.map(function (d) {
          return html`<li key=${d.id} id=${d.id}><p><b><${Title} text=${d.title} id=${d.id} /></b></p><p>${d.text}</p>
            ${d.why ? html`<p class="muted">Why: ${d.why}</p>` : null}
            ${d.answers.length ? html`<p class="muted small">Answers ${d.answers.map(function (q, i) { return html`${i ? ", " : ""}<${Txt} text=${q} />`; })}</p>` : null}</li>`; })}</ul>
        ${s.accepted_total > s.accepted.length ? html`<p class="muted">and ${s.accepted_total - s.accepted.length} earlier.</p>` : null}</section>` : null}
    </div>`;
  }

  /* ---------------------------------------------------------------- activity */
  var KINDS = [["all", "All"], ["build", "Build"], ["decision", "Decisions"], ["question", "Questions"], ["feature", "Features"], ["stage", "Stages"]];
  function key(e) { return (e.t || "") + "|" + e.text; }
  function Activity(p) {
    var rows = p.s.activity.filter(function (e) { return p.kind === "all" || (e.kind || "note") === p.kind; }), days = [];
    rows.forEach(function (e) { var d = day(e.t); if (!days.length || days[days.length - 1][0] !== d) days.push([d, []]); days[days.length - 1][1].push(e); });
    return html`<div class="wrap page">
      <header class="phead"><h1 tabindex="-1">Activity</h1><p class="sub">Everything Chef and its agents recorded, newest first</p>
        <div class="filters" role="group" aria-label="Show">${KINDS.map(function (k) {
          return html`<button type="button" key=${k[0]} aria-pressed=${p.kind === k[0] ? "true" : "false"} onClick=${function () { p.setKind(k[0]); }}>${k[1]}</button>`;
        })}</div></header>
      ${days.length ? days.map(function (d) {
        return html`<section key=${d[0]} class="block"><h2>${d[0]}</h2><ol class="feed" role="list">${d[1].map(function (e) {
          return html`<li key=${key(e)} class=${(p.fresh.has(key(e)) ? "new " : "") + (e.status || "")}><time datetime=${e.t}>${clock(e.t)}</time>
            <span class="tx">${e.item ? html`<a href=${"#product/" + e.item}>${itemName(p.s, e.item)}</a> · ` : null}<${Txt} text=${e.text} />${e.agent ? html` <span class="muted">· ${e.agent}${e.status && e.status !== "working" ? ", " + e.status : ""}</span>` : null}</span></li>`;
        })}</ol></section>`;
      }) : html`<p class="empty block">Nothing of this kind yet.</p>`}
    </div>`;
  }

  /* ---------------------------------------------------------------- the bar */
  function TopBar(p) {
    var s = p.s, live = p.live;
    var word = { snapshot: "Snapshot", connecting: "Connecting…", live: "Live", down: "Reconnecting…" }[live];
    return html`<header class="bar wrap">
      <a class="brand" href="#inbox"><svg class="mark" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 20h10M8 17h8v3H8zM8 17c-3-1-4.5-3.5-3.5-6S8 8 9 8.5C9.5 6 11 5 12 5s2.5 1 3 3.5c1-.5 3.5 0 4.5 2.5s-.5 5-3.5 6" /></svg><span>${s.name}</span></a>
      <nav aria-label="Screens"><ul role="list">${VIEWS.map(function (v) {
        var c = p.counts[v[0]];
        return html`<li key=${v[0]}><a href=${"#" + v[0]} aria-current=${p.view === v[0] ? "page" : null}>${v[1]}
          ${v[0] === "inbox" && c ? html`<span class="n" aria-label=${c + " waiting"}>${c}</span>` : null}
          ${v[0] === "build" && p.busy ? html`<${Dot} on=${true} />` : null}</a></li>`;
      })}</ul></nav>
      <span class=${"live " + live} title=${live === "snapshot" ? "Written " + s.at + ". Run chef.py serve for a live page." : ""}><${Dot} on=${live === "live"} />${word}</span>
      <button type="button" class="tool" onClick=${p.toggleTheme} aria-label=${p.theme === "light" ? "Switch to dark" : "Switch to light"}
        title=${p.theme === "light" ? "Switch to dark" : "Switch to light"}><${Icon} name=${p.theme === "light" ? "moon" : "sun"} /></button>
    </header>`;
  }

  /* ---------------------------------------------------------------- app */
  function route() {
    var parts = location.hash.replace(/^#\/?/, "").split("/"), v = OLD[parts[0]] || parts[0];
    var known = VIEWS.some(function (x) { return x[0] === v; }) || v === "activity";
    return { view: known ? v : "inbox", item: known ? decodeURIComponent(parts[1] || "") : "" };
  }

  function App(p) {
    var a = useState(p.initial), s = a[0], setS = a[1];
    var r = useState(route()), rt = r[0], setRt = r[1];
    var l = useState(p.initial.served ? "connecting" : "snapshot"), live = l[0], setLive = l[1];
    var n = useState(Date.now()), now = n[0], setNow = n[1];
    var y = useState(""), say = y[0], setSay = y[1];
    var th = useState(document.documentElement.dataset.theme === "light" ? "light" : "dark"), theme = th[0], setTheme = th[1];
    var f = useState("all"), kind = f[0], setKind = f[1];
    var first = useRef(true), lastInbox = useRef((p.initial.inbox || []).length);
    var seen = useRef(new Set((p.initial.activity || []).map(key))), fresh = useRef(new Set());
    announce = setSay;

    useEffect(function () {
      function onHash() { setRt(route()); }
      window.addEventListener("hashchange", onHash);
      var t = setInterval(function () { setNow(Date.now()); }, p.initial.served ? 15000 : 60000);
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

    useEffect(function () {             // announce only something new in the inbox
      var c = (s.inbox || []).length;
      if (c > lastInbox.current) setSay(plural(c, "thing") + " waiting on you");
      lastInbox.current = c;
    }, [(s.inbox || []).length]);

    useEffect(function () {             // a screen change moves focus to its heading, or to the named question
      if (first.current) { first.current = false; return; }
      if (rt.view === "decisions" && rt.item) {
        var d = document.getElementById(rt.item);
        if (d) { if (d.tagName === "DETAILS") d.open = true; d.scrollIntoView({ block: "center" }); var fs = d.querySelector("summary") || d; if (fs.focus) fs.focus(); return; }
      }
      var hd = document.querySelector("main h1"); if (hd) hd.focus();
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
    titles = (ok && s.titles) || {};
    var busy = ok && s.builds.some(function (b) { return working(b).length; });
    useEffect(function () {             // the browser tab says what waits and what runs
      var c = ok ? s.inbox.length : 0;
      document.title = (c ? "(" + c + ") " : "") + (busy ? "● " : "") + s.name + " · Chef";
    });

    var body;
    if (!ok) body = html`<div class="wrap page"><header class="phead"><h1 tabindex="-1">${s.name}</h1></header><${Problems} s=${s} /></div>`;
    else if (rt.view === "build") body = html`<${Build} s=${s} item=${rt.item} now=${now} />`;
    else if (rt.view === "product") body = rt.item && s.items[rt.item] ? html`<${Item} s=${s} id=${rt.item} />` : html`<${Product} s=${s} />`;
    else if (rt.view === "decisions") body = html`<${Decisions} s=${s} />`;
    else if (rt.view === "activity") body = html`<${Activity} s=${s} kind=${kind} setKind=${setKind} fresh=${fresh.current} />`;
    else body = html`<${Inbox} s=${s} now=${now} />`;

    return html`<div class=${"app" + (live === "snapshot" ? " still" : "")}>
      <div class="top"><${TopBar} s=${s} live=${live} view=${rt.view} counts=${ok ? { inbox: s.inbox.length } : {}} busy=${busy} theme=${theme} toggleTheme=${toggleTheme} /></div>
      <main id="main">${body}</main>
      <footer class="wrap foot"><a href="#activity">All activity</a> · Made by Chef from the product folder. Edit the files, not this page.${live === "snapshot" ? " Snapshot written " + s.at + "; run chef.py serve for a live page." : ""}</footer>
      <p class="sr" role="status">${say}</p>
    </div>`;
  }

  var initial = JSON.parse(document.getElementById("chef-state").textContent);
  var root = document.getElementById("root");
  root.textContent = "";
  preact.render(html`<${App} initial=${initial} />`, root);
})();
