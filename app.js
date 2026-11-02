/* ===================== Harvey's Vocabulary — app logic ===================== */
(function () {
  "use strict";

  // ---- Config: live Google Sheet (published CSV). Works once sheet is "anyone with link can view". ----
  var SHEET_ID = "14SHVvp1axGL9hThYTKc2Q78sL5C0pCNIad-16ZZsth0";
  var CSV_URL = "https://docs.google.com/spreadsheets/d/" + SHEET_ID + "/gviz/tq?tqx=out:csv&gid=0";

  // ---- State ----
  var WORDS = [];
  var dataSource = "local"; // 'live' | 'local'
  var accentByPos = { "n.": "var(--sky)", "v.": "var(--leaf)", "adj.": "var(--grape)", "adv.": "var(--sun)", "phr.": "var(--primary)" };

  // ---- Safe storage (sandbox-proof) ----
  var mem = {};
  var STORE = (function () {
    try { var k = "__t"; localStorage.setItem(k, "1"); localStorage.removeItem(k); return localStorage; }
    catch (e) { return { getItem: function (k) { return k in mem ? mem[k] : null; }, setItem: function (k, v) { mem[k] = String(v); }, removeItem: function (k) { delete mem[k]; } }; }
  })();
  function loadProg() { try { return JSON.parse(STORE.getItem("harvey_progress") || "{}"); } catch (e) { return {}; } }
  function saveProg(p) { try { STORE.setItem("harvey_progress", JSON.stringify(p)); } catch (e) {} }
  var prog = loadProg(); // { mastered: {word:true}, mistakes: {word:count} }
  if (!prog.mastered) prog.mastered = {};
  if (!prog.mistakes) prog.mistakes = {};

  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };

  // ---- Theme toggle ----
  (function () {
    var t = document.querySelector("[data-theme-toggle]"), r = document.documentElement;
    var d = matchMedia("(prefers-color-scheme:dark)").matches ? "dark" : "light";
    r.setAttribute("data-theme", d);
    function paint() {
      t.innerHTML = d === "dark"
        ? '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.2 4.2l1.4 1.4M18.4 18.4l1.4 1.4M1 12h2M21 12h2M4.2 19.8l1.4-1.4M18.4 5.6l1.4-1.4"/></svg>'
        : '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z"/></svg>';
    }
    paint();
    t.addEventListener("click", function () { d = d === "dark" ? "light" : "dark"; r.setAttribute("data-theme", d); paint(); });
  })();

  // ---- CSV parser (handles quoted fields, commas, newlines) ----
  function parseCSV(text) {
    var rows = [], row = [], field = "", i = 0, inQ = false, c;
    while (i < text.length) {
      c = text[i];
      if (inQ) {
        if (c === '"') { if (text[i + 1] === '"') { field += '"'; i++; } else inQ = false; }
        else field += c;
      } else {
        if (c === '"') inQ = true;
        else if (c === ",") { row.push(field); field = ""; }
        else if (c === "\n") { row.push(field); rows.push(row); row = []; field = ""; }
        else if (c === "\r") { /* skip */ }
        else field += c;
      }
      i++;
    }
    if (field.length || row.length) { row.push(field); rows.push(row); }
    return rows;
  }

  function rowsToWords(rows) {
    if (!rows.length) return [];
    var headers = rows[0].map(function (h) { return h.trim(); });
    var idx = {};
    headers.forEach(function (h, j) { idx[h] = j; });
    var get = function (r, name) { var j = idx[name]; return j == null ? "" : (r[j] || "").trim(); };
    var out = [];
    for (var k = 1; k < rows.length; k++) {
      var r = rows[k];
      var w = get(r, "单词");
      if (!w) continue;
      out.push({
        id: parseInt(get(r, "序号"), 10) || k,
        word: w, pos: get(r, "词性"), meaning: get(r, "中文释义"),
        example: get(r, "英文例句"), exampleZh: get(r, "例句翻译"),
        note: get(r, "用法备注"), book: get(r, "来源课本"), date: get(r, "添加日期")
      });
    }
    return out;
  }

  // ---- Load data: try live CSV, fall back to bundled ----
  function setSource(src) {
    dataSource = src;
    var dot = $("dataDot"), label = $("dataLabel");
    dot.className = "data-dot " + (src === "live" ? "live" : "local");
    label.textContent = src === "live" ? "在线实时" : "本机数据";
    $("dataPill").title = src === "live"
      ? "已连接到在线表格，显示最新单词"
      : "在线表格未公开，使用打包的离线数据（" + (window.VOCAB_GENERATED || "") + "）";
  }

  function tryLive() {
    return fetch(CSV_URL, { cache: "no-store" }).then(function (res) {
      if (!res.ok) throw new Error("http " + res.status);
      return res.text();
    }).then(function (text) {
      if (/<html/i.test(text) || /DOCTYPE/i.test(text)) throw new Error("not public");
      var words = rowsToWords(parseCSV(text));
      if (words.length < 5) throw new Error("too few");
      return words;
    });
  }

  function init() {
    var bundled = (window.VOCAB_DATA || []);
    var settled = false;
    // 后台静默预取所有预生成 mp3，点击发音时直接命中缓存（延迟 2s 启动，先让词库数据加载）
    try { setTimeout(_prefetchAudio, 2000); } catch (e) {}
    tryLive().then(function (live) {
      if (settled) {
        // 已先用本地数据启动，现在在线数据回来了 → 升级并重新渲染
        WORDS = live; setSource("live"); rerenderAll();
      } else {
        settled = true; WORDS = live; setSource("live"); boot();
      }
    }).catch(function () {
      if (!settled) { settled = true; WORDS = bundled; setSource("local"); boot(); }
    });
    // 保底：若 12s 内在线数据还没回来，先用本地数据启动（不阻塞使用）
    // 上面的 tryLive 仍会继续试，成功后自动升级为在线
    setTimeout(function () {
      if (!settled) { settled = true; WORDS = bundled; setSource("local"); boot(); }
    }, 12000);
  }
  function rerenderAll() {
    try {
      // 清空筛选下拉里动态生成的选项（保留“全部”首项），避免重复
      ["fBook", "qBook", "fPos"].forEach(function (id) {
        var sel = $(id); if (!sel) return;
        while (sel.options.length > 1) sel.remove(1);
      });
      buildFilters(); renderBrowse(); refreshStats(); updateQuizPoolInfo();
    } catch (e) {}
  }

  var booted = false;
  function boot() {
    if (booted) return; booted = true;
    $("loading").classList.add("hidden");
    buildFilters(); renderBrowse(); refreshStats(); renderMistakes(); updateMistakeBadge();
    updateQuizPoolInfo();
  }

  // ---- Filters population ----
  function uniqueSorted(key) {
    var s = {}; WORDS.forEach(function (w) { if (w[key]) s[w[key]] = 1; });
    return Object.keys(s).sort();
  }
  function buildFilters() {
    var books = uniqueSorted("book"), poss = uniqueSorted("pos");
    function fill(sel, arr) { arr.forEach(function (v) { var o = document.createElement("option"); o.value = v; o.textContent = v; sel.appendChild(o); }); }
    fill($("fBook"), books); fill($("qBook"), books); fill($("fPos"), poss);
  }

  // ---- Browse ----
  function currentFilter() {
    return {
      q: $("search").value.trim().toLowerCase(),
      book: $("fBook").value, pos: $("fPos").value,
      mastery: $("fMastery").value, sort: $("fSort").value
    };
  }
  function applyFilter(list, f) {
    var out = list.filter(function (w) {
      if (f.book && w.book !== f.book) return false;
      if (f.pos && w.pos !== f.pos) return false;
      if (f.mastery === "mastered" && !prog.mastered[w.word]) return false;
      if (f.mastery === "unmastered" && prog.mastered[w.word]) return false;
      if (f.q && w.word.toLowerCase().indexOf(f.q) < 0 && w.meaning.toLowerCase().indexOf(f.q) < 0) return false;
      return true;
    });
    if (f.sort === "az") out.sort(function (a, b) { return a.word.toLowerCase() < b.word.toLowerCase() ? -1 : 1; });
    else if (f.sort === "za") out.sort(function (a, b) { return a.word.toLowerCase() > b.word.toLowerCase() ? -1 : 1; });
    else out.sort(function (a, b) { return a.id - b.id; });
    return out;
  }
  function renderBrowse() {
    var f = currentFilter(), list = applyFilter(WORDS, f), grid = $("grid");
    $("statShown").textContent = list.length;
    if (!list.length) { grid.innerHTML = ""; $("browseEmpty").classList.remove("hidden"); return; }
    $("browseEmpty").classList.add("hidden");
    var max = 600, slice = list.slice(0, max);
    grid.innerHTML = slice.map(function (w) {
      var accent = accentByPos[w.pos] || "var(--primary)";
      // 用 div 代替 button：部分浏览器（如百度内核荣耀浏览器）对 <button> 的 display 处理异常，导致内容错位
      return '<div class="wcard" role="button" tabindex="0" style="--accent:' + accent + '" data-word="' + esc(w.word) + '">' +
        (prog.mastered[w.word] ? '<span class="mastered-badge">⭐</span>' : '') +
        speakBtnHtml(w.word, false) +
        '<span class="word">' + esc(w.word) + '</span>' +
        '<span><span class="tag tag-pos">' + esc(w.pos || "—") + '</span></span>' +
        '<span class="meaning">' + esc(w.meaning) + '</span>' +
        '<span class="book">📖 ' + esc(w.book) + '</span></div>';
    }).join("");
    if (list.length > max) grid.innerHTML += '<div class="empty" style="grid-column:1/-1"><p class="muted">显示前 ' + max + ' 个，缩小筛选范围可查看更多</p></div>';
  }
  function refreshStats() {
    $("statTotal").textContent = WORDS.length;
    $("statBooks").textContent = uniqueSorted("book").length;
    var m = 0; WORDS.forEach(function (w) { if (prog.mastered[w.word]) m++; });
    $("statMastered").textContent = m;
  }

  // ---- 发音（浏览器内置语音合成，免费、离线可用）----
  var TTS_OK = (typeof window !== "undefined") && ("speechSynthesis" in window) && (typeof SpeechSynthesisUtterance !== "undefined");
  var _voices = [];
  function loadVoices() {
    if (!TTS_OK) return;
    try { _voices = window.speechSynthesis.getVoices() || []; } catch (e) { _voices = []; }
  }
  function pickEnVoice() {
    if (!_voices.length) loadVoices();
    // 优先美式英语，其次任意英语
    return _voices.filter(function (v) { return /en[-_]US/i.test(v.lang); })[0] ||
           _voices.filter(function (v) { return /^en/i.test(v.lang); })[0] || null;
  }
  if (TTS_OK) {
    loadVoices();
    // 某些浏览器首次 getVoices() 为空，需等 voiceschanged 事件
    try { window.speechSynthesis.addEventListener("voiceschanged", loadVoices); } catch (e) {}
  }
  // 本地合成音（兼底）
  function _localSpeak(text) {
    if (!TTS_OK || !text) return;
    try {
      if (window.speechSynthesis.paused) window.speechSynthesis.resume();
      var speaking = window.speechSynthesis.speaking || window.speechSynthesis.pending;
      window.speechSynthesis.cancel();
      var doIt = function () {
        try {
          var u = new SpeechSynthesisUtterance(String(text));
          u.lang = "en-US"; u.rate = 0.9;
          var v = pickEnVoice(); if (v) u.voice = v;
          window.speechSynthesis.speak(u);
        } catch (e) {}
      };
      if (speaking) setTimeout(doIt, 120); else doIt();
    } catch (e) {}
  }

  // 方案 A：清洗发音文本，使有道接口能正确返回真人发音
  // 去省略号(换空格防粘连)、去占位符 sth./sb./sₒ.、去句末标点、压缩空格
  function _cleanForSpeech(text) {
    var s = String(text || "");
    s = s.replace(/[…]+/g, " ");          // 省略号 → 空格
    s = s.replace(/\.\.\.+/g, " ");        // 三个点 → 空格
    s = s.replace(/\bsth\.?/gi, " ");      // 占位符 sth.
    s = s.replace(/\bsb\.?/gi, " ");       // 占位符 sb.
    s = s.replace(/\bsₒ\.?/gi, " ");
    s = s.replace(/[\/]+/g, " ");          // 斜杠（如 zig / zag）
    s = s.replace(/[.!?,;:]+$/g, "");      // 句末标点
    s = s.replace(/[.!?,;:]+/g, " ");      // 中间标点 → 空格
    s = s.replace(/\s+/g, " ").trim();     // 压缩空格
    return s;
  }

  // 方案 B：在线真人词典发音（有道，美音）+ 本地合成音兼底
  var _audio = null;        // 复用一个 audio 对象
  var _seq = 0;             // 播放序号，防止旧请求覆盖新请求
  function _onlineAudioUrl(word) {
    // type=2 美音，type=1 英音
    return "https://dict.youdao.com/dictvoice?audio=" + encodeURIComponent(word) + "&type=2";
  }
  // 预取缓存：文件名 -> blob URL，命中后点击即秒播（避免每次从 GitHub 重新下载）
  var _audioCache = {};
  var _prefetchStarted = false;
  function _prefetchAudio() {
    if (_prefetchStarted) return;
    _prefetchStarted = true;
    var map = (typeof window !== "undefined" && window.AUDIO_MAP) ? window.AUDIO_MAP : null;
    if (!map) return;
    var files = [];
    for (var k in map) { if (Object.prototype.hasOwnProperty.call(map, k)) files.push(map[k]); }
    files = files.filter(function (f, i) { return files.indexOf(f) === i; });
    var idx = 0;
    function next() {
      if (idx >= files.length) return;
      var fn = files[idx++];
      if (_audioCache[fn]) { next(); return; }
      try {
        fetch("audio/" + fn, { cache: "force-cache" })
          .then(function (r) { return r.ok ? r.blob() : null; })
          .then(function (b) { if (b) { try { _audioCache[fn] = URL.createObjectURL(b); } catch (e) {} } })
          .catch(function () {})
          .then(function () { next(); });
      } catch (e) { next(); }
    }
    // 并发 3 个，平衡速度与带宽
    next(); next(); next();
  }
  // 预生成 mp3 映射（audio_map.js 注入 window.AUDIO_MAP）：清理后文本 -> 文件名
  function _prebuiltAudio(clean) {
    var map = (typeof window !== "undefined" && window.AUDIO_MAP) ? window.AUDIO_MAP : null;
    if (!map) return null;
    if (map[clean]) return map[clean];
    // 大小写兜底
    var lk = clean.toLowerCase();
    for (var k in map) { if (Object.prototype.hasOwnProperty.call(map, k) && k.toLowerCase() === lk) return map[k]; }
    return null;
  }
  function speak(text) {
    if (!text) return;
    var raw = String(text).trim();
    var clean = _cleanForSpeech(raw) || raw;
    var mySeq = ++_seq;
    // 停掉上一次的播放与合成
    try { if (TTS_OK) window.speechSynthesis.cancel(); } catch (e) {}
    if (_audio) { try { _audio.pause(); } catch (e) {} _audio = null; }

    var settled = false;
    var toLocal = function () {
      if (settled) return; settled = true;
      if (mySeq === _seq) _localSpeak(clean);   // 最终降级 B 合成音
    };
    var ok = function () { settled = true; };

    // ===== 中间层：预生成 mp3（托管在本站，平板也能读）=====
    // 有道读不出的词组已离线生成真人 mp3；优先播放，平板（无 speechSynthesis、无法访问有道）也能发音
    var pre = _prebuiltAudio(clean);
    if (pre) {
      try {
        // 命中预取缓存 → 用 blob URL 秒播；否则直连文件
        var src = _audioCache[pre] ? _audioCache[pre] : ("audio/" + pre);
        var pa = new Audio(src); _audio = pa; pa.preload = "auto";
        pa.addEventListener("canplay", ok);
        pa.addEventListener("playing", ok);
        pa.addEventListener("error", function () { _tryYoudao(clean, mySeq, function(){return settled;}, function(v){settled=v;}, ok, toLocal); });
        try { pa.load(); } catch (e) {}   // 显式触发加载，缩短首次响应
        var pp = pa.play();
        if (pp && typeof pp.then === "function") {
          pp.catch(function () { _tryYoudao(clean, mySeq, function(){return settled;}, function(v){settled=v;}, ok, toLocal); });
        }
        // 缓存命中走得很快；未命中给 3.5s 后降级有道
        setTimeout(function () { if (!settled && mySeq === _seq) _tryYoudao(clean, mySeq, function(){return settled;}, function(v){settled=v;}, ok, toLocal); }, 3500);
        return;
      } catch (e) { /* 落到有道 */ }
    }
    // ===== 方案 A：有道真人发音 =====
    _tryYoudao(clean, mySeq, function(){return settled;}, function(v){settled=v;}, ok, toLocal);
  }
  // 方案 A：有道 <audio>（不受 CORS 限制）。读不出 → error/JSON → 降级 B
  function _tryYoudao(clean, mySeq, getSettled, setSettled, ok, toLocal) {
    if (getSettled()) return;
    var url = _onlineAudioUrl(clean);
    try {
      var a = new Audio(url); _audio = a; a.preload = "auto";
      a.addEventListener("canplay", ok);
      a.addEventListener("playing", ok);
      a.addEventListener("error", toLocal);
      setTimeout(function () { if (!getSettled() && mySeq === _seq) toLocal(); }, 4000);
      var p = a.play();
      if (p && typeof p.then === "function") {
        p.catch(function () { toLocal(); });
      }
    } catch (e) { toLocal(); }
  }
  function speakBtnHtml(word, big) {
    // 方案 B 不依赖本地语音包，按钮始终显示
    return '<button class="speak-btn' + (big ? ' speak-btn-lg' : '') + '" type="button" data-speak="' + esc(word) + '" title="点击发音" aria-label="发音">🔊</button>';
  }

  // ---- Word modal ----
  function openModal(word) {
    var w = WORDS.filter(function (x) { return x.word === word; })[0]; if (!w) return;
    var isM = !!prog.mastered[w.word];
    $("modalBody").innerHTML =
      '<div class="big-word">' + esc(w.word) + ' ' + speakBtnHtml(w.word, true) + '</div>' +
      '<div><span class="tag tag-pos">' + esc(w.pos || "—") + '</span> <span class="muted">📖 ' + esc(w.book) + '</span></div>' +
      '<div class="row"><div class="label">中文释义</div><div style="font-weight:800;font-size:var(--text-lg)">' + esc(w.meaning) + '</div></div>' +
      (w.example ? '<div class="row"><div class="label">例句</div><div class="ex">' + esc(w.example) + '</div>' +
        (w.exampleZh ? '<div class="ex ex-zh">' + esc(w.exampleZh) + '</div>' : '') + '</div>' : '') +
      (w.note ? '<div class="row"><div class="label">用法备注</div><div class="muted">' + esc(w.note) + '</div></div>' : '') +
      '<button class="btn ' + (isM ? "btn-ghost" : "btn-leaf") + ' btn-block gap" id="toggleMaster">' +
        (isM ? "↩️ 标记为未掌握" : "⭐ 标记为已掌握") + '</button>';
    $("toggleMaster").addEventListener("click", function () {
      if (prog.mastered[w.word]) delete prog.mastered[w.word]; else prog.mastered[w.word] = true;
      saveProg(prog); refreshStats(); renderBrowse(); openModal(word);
    });
    $("overlay").classList.add("open");
  }
  function closeModal() { $("overlay").classList.remove("open"); }

  // ===================== QUIZ =====================
  var quiz = null, selectedMode = "zh2en";

  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }

  function quizPool() {
    var book = $("qBook").value, pool = $("qPool").value;
    var list = WORDS.filter(function (w) {
      if (book && w.book !== book) return false;
      if (pool === "unmastered" && prog.mastered[w.word]) return false;
      if (pool === "mistakes" && !prog.mistakes[w.word]) return false;
      return true;
    });
    return list;
  }
  // Return a case-insensitive regex that matches the word or any common
  // inflected form (-s/-es/-ed/-ing/-ies/doubled-consonant/irregular past).
  // Phrases inflect the first content token; we also allow a possessive noun
  // or short interposed noun phrase between phrase tokens (e.g. "take X's picture",
  // "put skates on him"). We also inflect noun tokens like "mask" → "masks".
  var IRREGULAR_PAST = {
    be: ["was", "were", "been", "being"],
    beat: ["beat", "beaten"],
    become: ["became"],
    begin: ["began", "begun"],
    bite: ["bit", "bitten"],
    blow: ["blew", "blown"],
    break: ["broke", "broken"],
    bring: ["brought"],
    build: ["built"],
    buy: ["bought"],
    catch: ["caught"],
    choose: ["chose", "chosen"],
    come: ["came"],
    cost: ["cost"],
    creep: ["crept"],
    cut: ["cut"],
    dig: ["dug"],
    do: ["did", "done", "does"],
    draw: ["drew", "drawn"],
    drink: ["drank", "drunk"],
    drive: ["drove", "driven"],
    eat: ["ate", "eaten"],
    fall: ["fell", "fallen"],
    feed: ["fed"],
    feel: ["felt"],
    fight: ["fought"],
    find: ["found"],
    fly: ["flew", "flown"],
    forget: ["forgot", "forgotten"],
    get: ["got", "gotten"],
    give: ["gave", "given"],
    go: ["went", "gone", "goes"],
    grow: ["grew", "grown"],
    hang: ["hung"],
    have: ["had", "has"],
    hear: ["heard"],
    hide: ["hid", "hidden"],
    hit: ["hit"],
    hold: ["held"],
    keep: ["kept"],
    know: ["knew", "known"],
    lay: ["laid"],
    lead: ["led"],
    leave: ["left"],
    lend: ["lent"],
    let: ["let"],
    lie: ["lay", "lain"],
    lose: ["lost"],
    make: ["made"],
    mean: ["meant"],
    meet: ["met"],
    pay: ["paid"],
    put: ["put"],
    read: ["read"],
    ride: ["rode", "ridden"],
    ring: ["rang", "rung"],
    rise: ["rose", "risen"],
    run: ["ran", "run"],
    say: ["said"],
    see: ["saw", "seen"],
    seek: ["sought"],
    sell: ["sold"],
    send: ["sent"],
    set: ["set"],
    shake: ["shook", "shaken"],
    shine: ["shone"],
    shoot: ["shot"],
    show: ["showed", "shown"],
    shut: ["shut"],
    sing: ["sang", "sung"],
    spit: ["spat", "spat"],
    sit: ["sat"],
    sleep: ["slept"],
    speak: ["spoke", "spoken"],
    spend: ["spent"],
    spring: ["sprang", "sprung"],
    stand: ["stood"],
    sweep: ["swept"],
    steal: ["stole", "stolen"],
    sting: ["stung"],
    swim: ["swam", "swum"],
    take: ["took", "taken"],
    teach: ["taught"],
    tear: ["tore", "torn"],
    tell: ["told"],
    think: ["thought"],
    throw: ["threw", "thrown"],
    understand: ["understood"],
    wake: ["woke", "woken"],
    wear: ["wore", "worn"],
    win: ["won"],
    write: ["wrote", "written"]
  };
  function wordFormRegex(word) {
    if (!word) return null;
    word = String(word).replace(/[…]+|\.\.\.+/g, " ").replace(/\s+/g, " ").trim();
    var esc = function (s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); };
    var toks = String(word).trim().split(/\s+/);
    function variants(tok) {
      // one’s/one's in glossary phrases is a possessive placeholder:
      // match my/your/his/her/our/their or a noun possessive such as dinosaur's.
      if (/^one['\u2019]s$/i.test(tok)) {
        return ["my", "your", "his", "her", "our", "their", "[A-Za-z][A-Za-z-]*['\u2019]s"];
      }
      if (!/^[a-zA-Z]+$/.test(tok)) return [esc(tok)];
      var t = tok.toLowerCase();
      var v = [t];
      // -s / -es
      v.push(t + "s");
      if (/(s|x|z|ch|sh|o)$/.test(t)) v.push(t + "es");
      // consonant + y → ies
      if (/[^aeiou]y$/.test(t)) v.push(t.slice(0, -1) + "ies");
      // -ed / -d / -ied / doubled + ed
      if (!/ed$/.test(t)) {
        v.push(t + "ed");
        if (/e$/.test(t)) v.push(t + "d");
        if (/[^aeiou]y$/.test(t)) v.push(t.slice(0, -1) + "ied");
        // Doubled consonant + ed: CVC where last letter isn't w/x/y and t length >=3
        if (/[^aeiouwxy]$/.test(t) && /[aeiou][^aeiouwxy]$/.test(t) && !/[aeiou][aeiou][^aeiouwxy]$/.test(t) && t.length >= 3) {
          v.push(t + t.slice(-1) + "ed");
        }
      }
      // -ing / doubled + ing
      if (!/ing$/.test(t)) {
        v.push(t + "ing");
        if (/e$/.test(t) && t.length > 2) v.push(t.slice(0, -1) + "ing");
        if (/[^aeiouwxy]$/.test(t) && /[aeiou][^aeiouwxy]$/.test(t) && !/[aeiou][aeiou][^aeiouwxy]$/.test(t) && t.length >= 3) {
          v.push(t + t.slice(-1) + "ing");
        }
      }
      // Irregular past/participle
      if (IRREGULAR_PAST[t]) v = v.concat(IRREGULAR_PAST[t]);
      // dedupe
      var seen = {}; var out = [];
      v.forEach(function (x) { if (!seen[x]) { seen[x] = 1; out.push(x); } });
      return out.map(esc);
    }
    // Between phrase tokens, allow optional short filler (0-3 short words:
    // possessives / determiners / pronouns) that stay within the same clause.
    // Filler tokens exclude punctuation so we don't cross sentence boundaries.
    var GAP = "\\s+(?:[A-Za-z][A-Za-z'\u2019-]{0,20}\\s+){0,3}";
    var pattern;
    if (toks.length === 1) {
      pattern = "(?:" + variants(toks[0]).join("|") + ")";
    } else {
      // Each intermediate token allowed variants; connectors allow small gaps.
      var parts = toks.map(function (tk) { return "(?:" + variants(tk).join("|") + ")"; });
      pattern = parts.join(GAP);
    }
    var pre = /^[a-zA-Z]/.test(word) ? "\\b" : "";
    var post = /[a-zA-Z]$/.test(word) ? "\\b" : "";
    return new RegExp(pre + pattern + post, "i");
  }
  function exampleHasWord(w) {
    if (!w || !w.example || !w.word) return false;
    var re = wordFormRegex(w.word);
    return re ? re.test(w.example) : false;
  }
  function updateQuizPoolInfo() {
    var n = quizPool().length;
    var needEx = selectedMode === "cloze";
    var usable = needEx ? quizPool().filter(exampleHasWord).length : n;
    var msg = "当前题库共 " + n + " 个单词";
    if (needEx) msg += "（其中 " + usable + " 个带可用例句）";
    $("quizPoolInfo").textContent = msg;
  }

  function buildQuestions() {
    var mode = selectedMode;
    var pool = quizPool();
    if (mode === "cloze") {
      pool = pool.filter(exampleHasWord);
    }
    if (pool.length < 1) return null;
    var count = parseInt($("qCount").value, 10);
    var picked = shuffle(pool);
    if (count > 0) picked = picked.slice(0, count);

    // guard: skip entries whose word field is actually a part-of-speech token (bad data)
    var POS_ONLY = /^(v|n|adj|adv|prep|conj|pron|phr|int|num|art|aux)\.?$/i;
    // distractor pool by meaning/word
    return picked.map(function (w) {
      var q = { w: w, mode: mode };
      if (mode === "zh2en" || mode === "en2zh") {
        var others = shuffle(WORDS.filter(function (x) {
          if (POS_ONLY.test(String(x.word).trim())) return false;
          return x.word !== w.word && (mode === "zh2en" ? x.word !== w.word : x.meaning && x.meaning !== w.meaning);
        })).slice(0, 3);
        var opts = others.map(function (x) { return mode === "zh2en" ? x.word : x.meaning; });
        opts.push(mode === "zh2en" ? w.word : w.meaning);
        q.options = shuffle(opts);
        q.answer = mode === "zh2en" ? w.word : w.meaning;
      }
      return q;
    });
  }

  function startQuiz() {
    var qs = buildQuestions();
    if (!qs || !qs.length) { alert("这个题库里没有足够的单词，换个范围试试～"); return; }
    quiz = { qs: qs, i: 0, score: 0, wrong: [] };
    $("quizSetup").classList.add("hidden");
    $("quizResult").classList.add("hidden");
    $("quizPlay").classList.remove("hidden");
    renderQuestion();
  }

  function renderQuestion() {
    var q = quiz.qs[quiz.i], w = q.w, body = $("qBody"), fb = $("qFeedback");
    fb.className = "feedback"; fb.innerHTML = ""; $("qNext").classList.add("hidden");
    $("qIndex").textContent = (quiz.i + 1) + " / " + quiz.qs.length;
    $("qScore").textContent = quiz.score;
    $("qProgress").style.width = (quiz.i / quiz.qs.length * 100) + "%";

    if (q.mode === "zh2en") {
      body.innerHTML = '<div class="q-prompt center">下面哪个单词是这个意思？</div>' +
        '<div class="q-word">' + esc(w.meaning) + '</div>' +
        '<div class="q-sub">' + esc(w.pos || "") + '</div>' +
        '<div class="options" id="opts"></div>';
      renderOptions(q);
    } else if (q.mode === "en2zh") {
      body.innerHTML = '<div class="q-prompt center">这个单词是什么意思？</div>' +
        '<div class="q-word">' + esc(w.word) + '</div>' +
        '<div class="q-sub">' + esc(w.pos || "") + '</div>' +
        '<div class="options" id="opts"></div>';
      renderOptions(q);
    } else if (q.mode === "cloze") {
      var re = wordFormRegex(w.word);
      // Capture the actual matched form so we can accept it as an answer too
      var matched = w.example.match(re);
      q.matchedForm = matched ? matched[0] : w.word;
      var sentence = w.example.replace(re, '<span class="blank">____</span>');
      body.innerHTML = '<div class="q-prompt center">在句子空格里填入正确的单词</div>' +
        '<div class="q-example">' + sentence + '</div>' +
        (w.exampleZh ? '<div class="q-sub">' + esc(w.exampleZh) + '</div>' : '') +
        '<div class="type-row"><input class="type-input" id="typeIn" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="在这里输入…" /></div>' +
        '<button class="btn btn-primary btn-block mt4" id="typeSubmit">检查 ✓</button>';
      setupTyping(q);
    } else if (q.mode === "spell") {
      var hint = w.word.split(/\s+/).map(function (tok) {
        if (tok.length <= 1) return tok;
        if (tok.length === 2) return tok[0] + " ·";
        return tok[0] + " " + new Array(tok.length - 1).join("· ") + tok[tok.length - 1];
      }).join("  /  ");
      var letterCount = (w.word.match(/[a-zA-Z]/g) || []).length;
      hint += "   (" + letterCount + " 个字母)";
      body.innerHTML = '<div class="q-prompt center">看中文，拼出英文单词</div>' +
        '<div class="q-word">' + esc(w.meaning) + '</div>' +
        '<div class="q-sub">' + esc(w.pos || "") + '</div>' +
        '<div class="spell-hint">' + esc(hint) + '</div>' +
        '<div class="type-row"><input class="type-input" id="typeIn" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="拼写单词…" /></div>' +
        '<button class="btn btn-primary btn-block mt4" id="typeSubmit">检查 ✓</button>';
      setupTyping(q);
    }
  }

  function renderOptions(q) {
    var box = $("opts");
    box.innerHTML = q.options.map(function (o, j) { return '<button class="option" data-i="' + j + '">' + esc(o) + '</button>'; }).join("");
    Array.prototype.forEach.call(box.querySelectorAll(".option"), function (btn) {
      btn.addEventListener("click", function () {
        var chosen = q.options[+btn.getAttribute("data-i")];
        var correct = chosen === q.answer;
        Array.prototype.forEach.call(box.querySelectorAll(".option"), function (b) {
          b.disabled = true;
          if (q.options[+b.getAttribute("data-i")] === q.answer) b.classList.add("correct");
        });
        if (!correct) btn.classList.add("wrong");
        finishAnswer(q, correct, q.answer);
      });
    });
  }

  function setupTyping(q) {
    var input = $("typeIn"), submit = $("typeSubmit");
    input.focus();
    function go() {
      if (input.disabled) return;
      var val = input.value.trim().toLowerCase().replace(/\s+/g, " ");
      var ans = q.w.word.trim().toLowerCase();
      var correct = val === ans;
      // For cloze, also accept the exact inflected form present in the example
      if (!correct && q.mode === "cloze" && q.matchedForm) {
        var mf = q.matchedForm.trim().toLowerCase().replace(/\s+/g, " ");
        if (val === mf) correct = true;
      }
      input.disabled = true; submit.classList.add("hidden");
      input.style.borderColor = correct ? "var(--leaf)" : "var(--error)";
      finishAnswer(q, correct, q.w.word);
    }
    submit.addEventListener("click", go);
    input.addEventListener("keydown", function (e) { if (e.key === "Enter") go(); });
  }

  function finishAnswer(q, correct, answer) {
    var fb = $("qFeedback");
    if (correct) {
      quiz.score++; $("qScore").textContent = quiz.score;
      fb.className = "feedback ok"; fb.innerHTML = "🎉 答对了！";
      // typed-correct & not previously mistaken → auto mark mastered progress is not auto; keep manual
    } else {
      quiz.wrong.push(q.w);
      prog.mistakes[q.w.word] = (prog.mistakes[q.w.word] || 0) + 1;
      saveProg(prog); updateMistakeBadge();
      fb.className = "feedback no";
      fb.innerHTML = "💪 正确答案：<strong>" + esc(answer) + "</strong>" +
        "<small>" + esc(q.w.word) + " " + esc(q.w.pos) + " — " + esc(q.w.meaning) + "</small>";
    }
    var next = $("qNext");
    next.classList.remove("hidden");
    next.textContent = (quiz.i + 1 >= quiz.qs.length) ? "查看成绩 🏆" : "下一题 →";
  }

  function nextQuestion() {
    quiz.i++;
    if (quiz.i >= quiz.qs.length) showResult();
    else renderQuestion();
  }

  function showResult() {
    $("quizPlay").classList.add("hidden");
    $("quizResult").classList.remove("hidden");
    var total = quiz.qs.length, score = quiz.score, pct = Math.round(score / total * 100);
    $("rPct").textContent = pct + "%";
    $("rRing").style.setProperty("--pct", pct);
    $("rDetail").textContent = "答对 " + score + " / " + total + " 题" + (quiz.wrong.length ? "，错题已加入错题本" : "");
    var emoji = "🎉", title = "太棒了！";
    if (pct === 100) { emoji = "🏆"; title = "满分！完美！"; }
    else if (pct >= 80) { emoji = "🌟"; title = "非常棒！"; }
    else if (pct >= 60) { emoji = "👍"; title = "做得不错！"; }
    else { emoji = "💪"; title = "继续加油！"; }
    $("rEmoji").textContent = emoji; $("rTitle").textContent = title;
    refreshStats(); renderBrowse();
  }

  // ===================== MISTAKES =====================
  function renderMistakes() {
    var list = $("mistakeList"), words = Object.keys(prog.mistakes);
    if (!words.length) { list.innerHTML = ""; $("mistakeEmpty").classList.remove("hidden"); return; }
    $("mistakeEmpty").classList.add("hidden");
    var items = words.map(function (wd) {
      var w = WORDS.filter(function (x) { return x.word === wd; })[0] || { word: wd, meaning: "", pos: "" };
      return { w: w, c: prog.mistakes[wd] };
    }).sort(function (a, b) { return b.c - a.c; });
    list.innerHTML = items.map(function (it) {
      return '<div class="mistake-item" data-word="' + esc(it.w.word) + '" style="cursor:pointer">' +
        '<div><div class="m-word">' + esc(it.w.word) + '</div>' +
        '<div class="m-meaning">' + esc(it.w.pos) + ' ' + esc(it.w.meaning) + '</div></div>' +
        '<div class="m-count">错 ' + it.c + ' 次</div></div>';
    }).join("");
  }
  function updateMistakeBadge() {
    var n = Object.keys(prog.mistakes).length;
    $("mistakeCount").textContent = n ? "(" + n + ")" : "";
  }

  // ===================== Views / nav =====================
  function showView(v) {
    ["browse", "quiz", "mistakes"].forEach(function (name) {
      $("view-" + name).classList.toggle("hidden", name !== v);
    });
    Array.prototype.forEach.call(document.querySelectorAll(".tab"), function (t) {
      t.classList.toggle("active", t.getAttribute("data-view") === v);
    });
    if (v === "quiz") { $("quizSetup").classList.remove("hidden"); $("quizPlay").classList.add("hidden"); $("quizResult").classList.add("hidden"); updateQuizPoolInfo(); }
    if (v === "mistakes") renderMistakes();
  }

  // ===================== Events =====================
  document.addEventListener("click", function (e) {
    var sp = e.target.closest && e.target.closest(".speak-btn");
    if (sp) { e.preventDefault(); e.stopPropagation(); speak(sp.getAttribute("data-speak")); return; }
    var card = e.target.closest && e.target.closest(".wcard"); if (card) openModal(card.getAttribute("data-word"));
    var mi = e.target.closest && e.target.closest(".mistake-item"); if (mi) openModal(mi.getAttribute("data-word"));
    var tab = e.target.closest && e.target.closest(".tab"); if (tab) showView(tab.getAttribute("data-view"));
    var mode = e.target.closest && e.target.closest(".mode-card");
    if (mode) {
      selectedMode = mode.getAttribute("data-mode");
      Array.prototype.forEach.call(document.querySelectorAll(".mode-card"), function (m) { m.classList.toggle("sel", m === mode); });
      updateQuizPoolInfo();
    }
  });
  ["search", "fBook", "fPos", "fMastery", "fSort"].forEach(function (id) {
    $(id).addEventListener("input", renderBrowse);
    $(id).addEventListener("change", renderBrowse);
  });
  ["qBook", "qPool", "qCount"].forEach(function (id) { $(id).addEventListener("change", updateQuizPoolInfo); });
  $("startQuiz").addEventListener("click", startQuiz);
  $("qNext").addEventListener("click", nextQuestion);
  $("rAgain").addEventListener("click", function () { showView("quiz"); });
  $("rReview").addEventListener("click", function () { showView("mistakes"); });
  // 清空错题本需管理员密码（密码以 SHA-256 哈希形式存放，源码中不出现明文）
  var CLEAR_PWD_HASH = "b5fcd904c8f3b83a326f5f594cbd7cc114408a8485a0c4754d78998c177d3554";
  function sha256Hex(str) {
    if (window.crypto && window.crypto.subtle) {
      var data = new TextEncoder().encode(str);
      return window.crypto.subtle.digest("SHA-256", data).then(function (buf) {
        return Array.prototype.map.call(new Uint8Array(buf), function (b) {
          return b.toString(16).padStart(2, "0");
        }).join("");
      });
    }
    return Promise.reject(new Error("no-subtle-crypto"));
  }
  $("clearMistakes").addEventListener("click", function () {
    if (!Object.keys(prog.mistakes).length) { alert("错题本已经是空的啦～"); return; }
    var pwd = prompt("清空错题本需要管理员密码：");
    if (pwd === null) return; // 用户取消
    sha256Hex(pwd).then(function (h) {
      if (h === CLEAR_PWD_HASH) {
        prog.mistakes = {}; saveProg(prog); renderMistakes(); updateMistakeBadge();
        alert("错题本已清空。");
      } else {
        alert("密码不正确，错题本未清空。");
      }
    }).catch(function () {
      alert("当前浏览器不支持密码校验，错题本未清空。");
    });
  });
  $("modalClose").addEventListener("click", closeModal);
  $("overlay").addEventListener("click", function (e) { if (e.target === $("overlay")) closeModal(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeModal(); });
  $("refreshBtn").addEventListener("click", function () {
    var btn = $("refreshBtn"); btn.style.opacity = ".5";
    tryLive().then(function (live) { WORDS = live; setSource("live"); }).catch(function () { setSource(dataSource); })
      .then(function () { buildFilters_reset(); renderBrowse(); refreshStats(); updateQuizPoolInfo(); btn.style.opacity = "1"; });
  });
  function buildFilters_reset() {
    ["fBook", "qBook", "fPos"].forEach(function (id) {
      var keep = $(id).firstElementChild; $(id).innerHTML = ""; $(id).appendChild(keep);
    });
    buildFilters();
  }

  init();
})();
