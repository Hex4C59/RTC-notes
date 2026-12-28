"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const all = globalThis.RTC_CASES;
  if (!Array.isArray(all) || !all.length) {
    $("error").hidden = false;
    return;
  }
  const saved = new Map();
  let current, state, items;
  const make = (tag, text) => {
    const el = document.createElement(tag);
    if (text !== undefined) el.textContent = text;
    return el;
  };
  function card(label, body) {
    const box = make("section");
    box.append(make("h3", label), make("p", body));
    return box;
  }
  function showSummary(visible) {
    state.reveal = visible;
    $("decisions").hidden = !visible;
    $("reveal").textContent = visible ? "收起处理依据" : "展开处理依据";
    $("reveal").setAttribute("aria-expanded", String(visible));
  }
  function showClues() {
    const n = state.checked.length;
    $("count").textContent = "已查 " + n + " / " + current.choices.length;
    Array.from($("choices").children).forEach((btn, i) => {
      const at = state.checked.indexOf(i);
      btn.setAttribute("aria-pressed", String(at >= 0));
      btn.lastChild.textContent = at < 0 ? "查看" : "第 " + (at+1) + " 项";
    });
  }
  function pull(i) {
    const at = state.checked.indexOf(i);
    if (at >= 0) {
      state.checked.splice(at, 1);
      $("evidence").children[at].remove();
      Array.from($("evidence").children).forEach((el, at) => {
        el.firstChild.textContent = (at+1) + "　" + current.choices[state.checked[at]][0].slice(2);
      });
    } else {
      state.checked.push(i);
      $("evidence").append(card(state.checked.length + "　" + current.choices[i][0].slice(2),
                               current.choices[i][1]));
    }
    showClues();
  }
  function display(entry) {
    if (state) {
      state.answer = $("exam").open;
      state.memo = $("notes").value;
    }
    current = entry;
    if (!saved.has(entry.id)) saved.set(entry.id, {checked:[], memo:"", reveal:false, answer:false});
    state = saved.get(entry.id);
    $("content").hidden = false;
    $("cases").value = entry.id;
    $("prev").disabled = entry === items[0];
    $("next").disabled = entry === items[items.length-1];
    $("topic").textContent = "案例 " + entry.id + "　／　" + entry.area;
    document.title = entry.title + "｜故障排查练习";
    for (const key of ["title","story","logs","prompt","change"]) $(key).textContent = entry[key];
    $("source").textContent = "证据范围　" + entry.source;
    $("solution").textContent = entry.answer;
    $("exam").open = state.answer;
    $("notes").value = state.memo;
    $("choices").replaceChildren();
    $("evidence").replaceChildren();
    entry.choices.forEach(([label],i) => {
      const btn = make("button");
      btn.append(make("span",label), make("span"));
      btn.setAttribute("aria-controls", "evidence");
      btn.addEventListener("click", () => pull(i));
      $("choices").append(btn);
    });
    state.checked.forEach((i,at) => $("evidence").append(card((at+1) + "　" + entry.choices[i][0].slice(2),
                                                             entry.choices[i][1])));
    showClues();
    $("decisions").replaceChildren(...entry.actions.map(([label,v]) => card(label,v)));
    showSummary(state.reveal);
    $("lesson").href = "../" + entry.path.split("/").map(encodeURIComponent).join("/");
  }
  function move(i) {
    if (!items[i]) return;
    display(items[i]);
    $("title").focus({preventScroll:true});
    window.scrollTo(0,0);
  }
  function update(wanted) {
    items = all.filter(x => $("area").value === "全部" || x.area === $("area").value);
    $("cases").replaceChildren(...items.map(x => new Option(x.id+"　"+x.title, x.id)));
    display(items.find(x => x.id === wanted) || items[0]);
  }
  for (const name of new Set(all.map(x => x.area))) $("area").add(new Option(name,name));
  $("area").onchange = () => update(current.id);
  $("cases").onchange = () => display(items.find(x => x.id === $("cases").value));
  $("prev").onclick = () => move(items.indexOf(current)-1);
  $("next").onclick = () => move(items.indexOf(current)+1);
  $("reveal").onclick = () => showSummary(!state.reveal);
  $("reset").onclick = () => {
    $("exam").open = false;
    showSummary(false);
    state.checked = [];
    $("evidence").replaceChildren();
    showClues();
    $("choices").firstChild.focus();
  };
  $("select-note").onclick = () => {
    $("notes").focus();
    $("notes").select();
  };
  update(location.hash.slice(1));
})();
