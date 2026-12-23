// ── STATE ─────────────────────────────────────────────────────────────────────
var lang = 'ru';
var stepHistory = [];   // steps in current analysis
var nodeHistory = [];   // node IDs visited (for Back button)
var current = 'start';
var currentWord = '';   // word currently being analyzed
var wordLog = [];       // [{word, result, steps, verdict}]  verdict: 'correct'|'wrong'|null
var startTime = Date.now();  // timer for analysis duration
var adminMode = false;
var adminRefWord = '';
var adminRefResult = '';

// ── LANGUAGE ──────────────────────────────────────────────────────────────────
function setLang(l) {
  lang = l;
  // Rebuild the active breadcrumbs only. Keep the original session export.
  stepHistory = stepHistory.map(function(s) {
    var node = NODES[s.nodeId];
    return s.jump ? s : makeStep(s.nodeId, s.nextId, answerLabel(node, s.nextId), s.yes);
  });
  try { var u=new URL(location.href); u.searchParams.set('lang',l); history.replaceState(null,'',u); } catch(e) {}
  document.getElementById('btn-ru').classList.toggle('active', l==='ru');
  document.getElementById('btn-en').classList.toggle('active', l==='en');
  document.getElementById('hdr-title').textContent = l==='ru' ? 'Samāsa в санскрите — дерево решений' : 'Samāsa in Sanskrit — decision tree';
  document.getElementById('hdr-sub-text').textContent  = l==='ru' ? '¾ всех слов — сложные слова, определитель их типов' : '¾ of all words are compounds — identify their types';
  document.getElementById('hist-lbl').textContent = l==='ru' ? 'Шаги' : 'Steps';
  document.getElementById('log-lbl').textContent  = l==='ru' ? 'Слова сессии' : 'Session log';
  var exLbl = document.getElementById('examples-lbl');
  if (exLbl) exLbl.textContent = l==='ru' ? 'Примеры samāsa' : 'Samāsa examples';
  document.getElementById('admin-toggle').textContent = (l==='ru' ? '⚙ Адм.' : '⚙ Admin');
  if (isResultState && currentWord === lastAnalyzedWord && wordLog.length) {
    renderWordInput();
    drawResult(wordLog[wordLog.length - 1]);
  } else {
    render();
  }
  renderWordLog();
  if (adminMode) renderAdmin();
}
(function(){
  try { var p=new URLSearchParams(location.search).get('lang'); if(p==='en') lang='en'; } catch(e) {}
})();

function L(ru, en) { return lang === 'en' ? (en || ru) : ru; }

// ── ADMIN ─────────────────────────────────────────────────────────────────────
function toggleAdmin() {
  adminMode = !adminMode;
  document.getElementById('admin-toggle').classList.toggle('active', adminMode);
  if (adminMode) renderAdmin(); else document.getElementById('admin-area').style.display='none';
}

function renderAdmin() {
  var el = document.getElementById('admin-area');
  el.style.display = 'block';
  var total = wordLog.length;
  var correct = wordLog.filter(function(w){ return w.verdict === 'correct'; }).length;
  var wrong   = wordLog.filter(function(w){ return w.verdict === 'wrong'; }).length;
  var pending = total - correct - wrong;

  var rows = wordLog.map(function(w, i) {
    var stepsStr = w.steps.map(function(s){ return s.label; }).join(' › ');
    var verdictBtn = '';
    if (w.verdict === 'correct') {
      verdictBtn = '<span class="badge-correct">✓ ' + (lang==='ru'?'верно':'correct') + '</span>'
                + ' <button class="mark-wrong" onclick="setVerdict('+i+',\'wrong\')">' + (lang==='ru'?'✗ ошибка':'✗ wrong') + '</button>';
    } else if (w.verdict === 'wrong') {
      verdictBtn = '<span class="badge-wrong">✗ ' + (lang==='ru'?'ошибка':'wrong') + '</span>'
                + ' <button class="mark-correct" onclick="setVerdict('+i+',\'correct\')">' + (lang==='ru'?'✓ верно':'✓ correct') + '</button>';
    } else {
      verdictBtn = '<button class="mark-correct" onclick="setVerdict('+i+',\'correct\')">' + (lang==='ru'?'✓ верно':'✓ correct') + '</button>'
                + ' <button class="mark-wrong" onclick="setVerdict('+i+',\'wrong\')">' + (lang==='ru'?'✗ ошибка':'✗ wrong') + '</button>';
    }
    var ref = w.refResult ? ('<br><span style="font-size:.7rem;color:#888">' + (lang==='ru'?'Эталон: ':'Ref: ') + w.refResult + '</span>') : '';
    return '<tr><td style="font-style:italic;color:var(--accent)">'
         + (w.word || '—')
         + '<br><span style="font-size:.65rem;color:#bbb">#' + w.id.substr(0,8)
         + ' · ' + new Date(w.timestamp).toLocaleString() + '</span></td>'
         + '<td>' + w.result + ref + '</td>'
         + '<td style="color:#888;font-size:.72rem">' + stepsStr + '</td>'
         + '<td>' + verdictBtn + '</td></tr>';
  }).join('');

  var refOptions = Object.keys(RESULTS).map(function(k){
    return '<option value="' + k + '">' + RESULTS[k].type() + '</option>';
  }).join('');

  el.innerHTML = '<div class="admin-panel">'
    + '<div class="admin-title">⚙ ' + (lang==='ru'?'Панель преподавателя':'Admin / Teacher Panel')
    + ' &nbsp;<span style="font-size:.75rem;font-weight:normal;color:#888">'
    + total + ' ' + (lang==='ru'?'слов':'words') + ' · '
    + correct + ' ✓ · ' + wrong + ' ✗ · ' + pending + ' ' + (lang==='ru'?'не проверено':'unchecked')
    + '</span></div>'
    + '<div class="admin-row"><label>' + (lang==='ru'?'Слово:':'Word:') + '</label>'
    + '<input class="admin-input" id="adm-word" placeholder="' + (lang==='ru'?'самаса для проверки':'compound to verify') + '" value="' + adminRefWord + '" oninput="adminRefWord=this.value">'
    + '<label style="margin-left:8px">' + (lang==='ru'?'Эталон:':'Reference:') + '</label>'
    + '<select class="admin-select" id="adm-ref" onchange="adminRefResult=this.value"><option value="">' + (lang==='ru'?'— выбрать —':'— select —') + '</option>' + refOptions + '</select>'
    + '<button class="admin-verify-btn" onclick="applyRef()">' + (lang==='ru'?'Применить':'Apply') + '</button></div>'
    + (rows ? '<table class="admin-log-table"><thead><tr>'
      + '<th>' + (lang==='ru'?'Слово':'Word') + '</th>'
      + '<th>' + (lang==='ru'?'Результат':'Result') + '</th>'
      + '<th>' + (lang==='ru'?'Шаги':'Steps') + '</th>'
      + '<th>' + (lang==='ru'?'Оценка':'Verdict') + '</th>'
      + '</tr></thead><tbody>' + rows + '</tbody></table>' : '<div style="color:#999;font-size:.82rem;padding:8px 0">' + (lang==='ru'?'Журнал пуст. Начните анализировать слова.':'Log empty. Start analyzing words.') + '</div>')
    + '<br><button class="export-btn" onclick="exportLog()">' + (lang==='ru'?'⬇ Экспорт JSON':'⬇ Export JSON') + '</button>'
    + '</div>';
}

function setVerdict(i, verdict) {
  wordLog[i].verdict = verdict;
  renderAdmin();
  renderWordLog();
}

function applyRef() {
  var word = document.getElementById('adm-word').value.trim();
  var ref  = document.getElementById('adm-ref').value;
  if (!word || !ref) return;
  // Find matching word in log and set refResult + auto-verdict
  var found = false;
  wordLog.forEach(function(w) {
    if (w.word === word) {
      w.refResult = RESULTS[ref] ? RESULTS[ref].type() : ref;
      w.refKey = ref;
      w.teacherRef = true;
      var wrong = findWrongStep(w.resultKey, ref, w.steps, w.word);
      w.wrongStep = wrong ? wrong.stepNum : null;
      w.wrongNode = wrong ? wrong.nodeId : null;
      // auto-verdict: correct if result key matches
      w.verdict = (w.resultKey === ref) ? 'correct' : 'wrong';
      found = true;
    }
  });
  if (!found) { alert(lang==='ru'?'Слово не найдено в журнале':'Word not found in log'); return; }
  adminRefWord = ''; adminRefResult = '';
  renderAdmin(); renderWordLog();
}

function exportLog() {
  var data = JSON.stringify(wordLog, null, 2);
  var blob = new Blob([data], {type:'application/json'});
  var url = URL.createObjectURL(blob);
  var a = document.createElement('a');
  a.href = url; a.download = 'samasa_log.json'; a.click();
  URL.revokeObjectURL(url);
}

// ── WORD INPUT ────────────────────────────────────────────────────────────────
function renderWordInput() {
  var iconCls = currentWord ? 'word-check-on' : 'word-check-off';
  var backDisabled = nodeHistory.length === 0;
  document.getElementById('word-input-area').innerHTML =
    '<div class="word-input-row">'
    + '<span class="word-lbl">' + (lang==='ru'?'Слово:':'Word:') + '</span>'
    + '<div class="word-wrap">'
    + '<span class="word-check-icon ' + iconCls + '">✓</span>'
    + '<input class="word-input" id="word-field" type="text" '
    + 'placeholder="' + (lang==='ru'?'rājaputraḥ …':'rājaputraḥ …') + '" '
    + 'value="' + currentWord + '" '
    + 'oninput="onWordInput(this.value)">'
    + '</div>'
    + '<button class="btn-back" onclick="goBack()"' + (backDisabled ? ' disabled' : '') + '>'
    + '← ' + L('Назад','Back') + '</button>'
    + '<button class="btn-jump" id="btn-know" onclick="toggleQuickNav()">' + (currentWord ? '☑' : '☐') + ' ' + L('Узнал тип','Know type') + '</button>'
    + (current !== 'start' ? '<button class="btn-back" onclick="restart(true)">↺</button>' : '')
    + '</div>';
}

var _wordInputTimer = null;
function cancelWordRender() {
  if (_wordInputTimer !== null) clearTimeout(_wordInputTimer);
  _wordInputTimer = null;
}
function onWordInput(val) {
  var newWord = val.trim().normalize('NFC');
  currentWord = newWord;
  // Toggle checkmark class in-place without full re-render
  var icon = document.querySelector('.word-check-icon');
  if (icon) {
    icon.className = 'word-check-icon ' + (newWord ? 'word-check-on' : 'word-check-off');
  }
  var knowBtn = document.getElementById('btn-know');
  if (knowBtn) {
    var btnText = newWord ? '☑' : '☐';
    knowBtn.innerHTML = btnText + ' ' + (lang==='ru' ? 'Узнал тип' : 'Know type');
  }
  // Start the next analysis without dropping the first keystroke. A delayed
  // restart used to clear even a newly selected example, once per typed key.
  cancelWordRender();
  if (isResultState) {
    if (newWord === lastAnalyzedWord) return;
    restart(true);
    focusWordField();
    return;
  }
  _wordInputTimer = setTimeout(function() {
    render();
    focusWordField();
  }, 120);
}

function focusWordField() {
  var field = document.getElementById('word-field');
  if (field) { field.focus(); field.selectionStart = field.selectionEnd = field.value.length; }
}

function clearWord() {
  currentWord = '';
  renderWordInput();
}

// ── CORE ──────────────────────────────────────────────────────────────────────
function bcHtml() {
  if (!stepHistory.length) return '';
  return '<div class="bc">' + stepHistory.map(function(h, i){
    return '<span class="bc-item bc-link" onclick="bcJump('+i+')" title="' + h.qShort.replace(/"/g,'&quot;') + '">' + h.label + '</span>';
  }).join('<span class="bc-sep">›</span>') + '</div>';
}

function bcJump(idx) {
  // Jump back to the node that was active at step idx
  if (idx < 0 || idx >= nodeHistory.length) return;
  hintRevealed = false;
  current = nodeHistory[idx];
  stepHistory = stepHistory.slice(0, idx);
  nodeHistory = nodeHistory.slice(0, idx);
  isResultState = false;
  render();
}

function renderStepHistory() {
  document.getElementById('step-history').innerHTML = stepHistory.map(function(h){
    return '<div class="hist-item"><span>' + h.qShort + '</span><br>'
      + '<span class="' + (h.yes?'hi-yes':'hi-no') + '">' + h.label + '</span></div>';
  }).join('');
}

function answerCountLabel(n) {
  var last = n % 10;
  var ru = n % 100 >= 11 && n % 100 <= 14 ? 'шагов'
    : last === 1 ? 'шаг' : last >= 2 && last <= 4 ? 'шага' : 'шагов';
  return n + ' ' + L(ru, n === 1 ? 'step' : 'steps');
}

function renderWordLog() {
  function sBtn(ord, lbl) {
    var active = sortOrder === ord;
    return '<button style="font-size:.68rem;padding:2px 7px;border-radius:8px;border:1px solid var(--border);cursor:pointer;background:'
      +(active?'var(--accent)':'#f5f0e6')+';color:'+(active?'#fff':'#555')
      +'" onclick="setSortOrder(\'' + ord + '\')">' + lbl + '</button>';
  }
  var sortBtns = '<div style="display:flex;gap:5px;flex-wrap:wrap;margin-bottom:8px">'
    +'<span style="font-size:.68rem;color:#999;align-self:center">' + L('Сортировка:','Sort:') + '</span>'
    + sBtn('desc', L('Новые','Newest'))
    + sBtn('asc',  L('Старые','Oldest'))
    + sBtn('alpha','A–Z')
    +'</div>';

  var sorted = wordLog.slice();
  if (sortOrder === 'desc')  sorted.sort(function(a,b){return b.timestamp - a.timestamp;});
  else if (sortOrder === 'asc') sorted.sort(function(a,b){return a.timestamp - b.timestamp;});
  else sorted.sort(function(a,b){return (a.word||'').localeCompare(b.word||'');});

  var items = sorted.map(function(w) {
    var vcls = w.verdict === 'correct' ? 'badge-correct' : w.verdict === 'wrong' ? 'badge-wrong' : 'badge-pending';
    var vlbl = w.verdict === 'correct' ? '✓' : w.verdict === 'wrong' ? '✗' : '?';
    var origIdx = wordLog.indexOf(w);
    var dt = new Date(w.timestamp);
    var timeStr = dt.toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'});
    var dateStr = dt.toLocaleDateString([], {day:'2-digit', month:'2-digit'});
    var elapsedStr = '';
    if (w.elapsed != null) {
      elapsedStr = w.elapsed < 60 ? ' · ⏱' + w.elapsed + L('с','s') : ' · ⏱' + Math.floor(w.elapsed/60) + L('м','m') + (w.elapsed%60) + L('с','s');
    }
    return '<div class="word-log-item" onclick="reviewWord('+origIdx+')">'
      +'<div class="wl-word">' + (w.word || '('+L('без слова','no word')+')') + ' <span class="'+vcls+'">'+vlbl+'</span>'
      +'<span style="font-size:.65rem;color:#aaa;float:right">#'+w.id.substr(0,6)+'</span></div>'
      +'<div class="wl-result" style="font-size:.76rem">'+w.result+'</div>'
      +'<div class="wl-steps" style="display:flex;justify-content:space-between">'
      +'<span>'+answerCountLabel(w.answers)+elapsedStr+'</span>'
      +'<span style="font-size:.65rem;color:#bbb">'+dateStr+' '+timeStr+'</span>'
      +'</div>'
      +'</div>';
  }).join('');

  document.getElementById('word-log').innerHTML = sortBtns
    + (items || '<div style="font-size:.75rem;color:#bbb">' + L('Пока пусто','Empty so far') + '</div>');
}

function setSortOrder(order) {
  sortOrder = order;
  renderWordLog();
}


function reviewWord(i) {
  var w = wordLog[i];
  var el = document.getElementById('main-area');
  var dt = new Date(w.timestamp);
  var dtStr = dt.toLocaleString([], {day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit'});
  var answer = 0;
  el.innerHTML = '<div class="card">'
    + '<div style="text-align:right;font-size:.65rem;color:#aaa;margin-bottom:4px">#' + w.id + ' · ' + dtStr + '</div>'
    + '<div class="step-label">' + (lang==='ru'?'Просмотр записи':'Review entry') + '</div>'
    + '<div class="question" style="font-style:italic">' + (w.word || '(' + (lang==='ru'?'без слова':'no word') + ')') + '</div>'
    + '<div style="font-size:.9rem;margin:8px 0">' + (lang==='ru'?'Результат:':'Result:') + ' <strong>' + w.result + '</strong></div>'
    + (w.refResult ? '<div style="font-size:.82rem;color:#888">' + (lang==='ru'?'Эталон:':'Reference:') + ' ' + w.refResult
      + ' <span class="' + (w.verdict==='correct'?'badge-correct':'badge-wrong') + '">' + (w.verdict==='correct'?'✓':'✗') + '</span></div>' : '')
    + '<div style="font-size:.78rem;color:#888;margin-top:10px">' + (lang==='ru'?'Шаги:':'Steps:') + '</div>'
    + '<div style="font-size:.78rem;color:#666;margin-top:4px">' + w.steps.map(function(s){
        if (s.jump) return '<em>' + s.qShort + '</em>';
        return (++answer) + '. <em>' + s.qShort + '</em> → <span class="' + (s.yes?'hi-yes':'hi-no') + '">' + s.label + '</span>';
      }).join('<br>') + '</div>'
    + '<button class="btn-restart" onclick="restart()">' + (lang==='ru'?'↺ Новое слово':'↺ New word') + '</button></div>';
}


// ── KNOWN CORRECT SPLITS (Samāsa examples) ───────────────────────────────────
var KNOWN_SPLITS = {
  'abhāryaḥ':['a','bhārya'],
  'abrāhmaṇaḥ':['a','brāhmaṇa'],
  'adhihari':['adhi','hari'],
  'ajñānam':['a','jñāna'],
  'akāraṇam':['a','kāraṇa'],
  'akṣadhūrtaḥ':['akṣa','dhūrta'],
  'akṣaśauṇḍaḥ':['akṣa','śauṇḍa'],
  'anugaṅgam':['anu','gaṅgā'],
  'anumānam':['anu','māna'],
  'aputraḥ':['a','putra'],
  'ardhapippalī':['ardha','pippalī'],
  'arthakuśalaḥ':['artha','kuśala'],
  'arthopārjanam':['artha','upārjana'],
  'bhikṣāṭanam':['bhikṣā','aṭana'],
  'bhūtabaliḥ':['bhūta','bali'],
  'brāhmaṇahitam':['brāhmaṇa','hita'],
  'cakrapāṇiḥ':['cakra','pāṇi'],
  'candramukham':['candra','mukha'],
  'candratārakam':['candra','tārakā'],
  'caturānanaḥ':['catur','ānana'],
  'caurabhayam':['caura','bhaya'],
  'daśarathaputraḥ':['daśaratha','putra'],
  'devabrāhmaṇaḥ':['deva(pūjaka)','brāhmaṇa'],
  'devadattaḥ':['deva','datta'],
  'devamandiram':['deva','mandira'],
  'devapūjā':['deva','pūjā'],
  'dhanalobhaḥ':['dhana','lobha'],
  'dharmabhraṣṭaḥ':['dharma','bhraṣṭa'],
  'dharmalakṣaṇam':['dharma','lakṣaṇa'],
  'dharmaśīlaḥ':['dharma','śīla'],
  'dharmārthakāmamokṣāḥ':['dharma','artha+kāma+mokṣa'],
  'dhānyārthaḥ':['dhānya','artha'],
  'divijaḥ':['divi','ja'],
  'durganipuṇaḥ':['durga','nipuṇa'],
  'duḥkhātītaḥ':['duḥkha','atīta'],
  'dīrghabāhuḥ':['dīrgha','bāhu'],
  'gataprāṇaḥ':['gata','prāṇa'],
  'gaṇeśaḥ':['gaṇa','īśa'],
  'gorakṣitam':['go','rakṣita'],
  'gosukham':['go','sukha'],
  'grāmagataḥ':['grāma','gata'],
  'grāmevāsī':['grāme','vāsin'],
  'guṇabuddhiḥ':['guṇa','buddhi'],
  'gṛhajātaḥ':['gṛha','jāta'],
  'haritrātaḥ':['hari','trāta'],
  'haritāruṇam':['harita','aruṇa'],
  'hastyaśvāḥ':['hastin','aśva'],
  'himālayaḥ':['hima','ālaya'],
  'hṛdayagrāhī':['hṛdaya','grāhin'],
  'indraviṣṇū':['indra','viṣṇu'],
  'indriyanigrahaḥ':['indriya','nigraha'],
  'kalpanāpoḍhaḥ':['kalpanā','apoḍha'],
  'kalāpravīṇaḥ':['kalā','pravīṇa'],
  'karmaśūraḥ':['karman','śūra'],
  'kaṇṭhābharaṇam':['kaṇṭha','ābharaṇa'],
  'kulaguruḥ':['kula','guru'],
  'kulapatiḥ':['kula','pati'],
  'kumbhakāraḥ':['kumbha','kāra'],
  'kumbhamṛttikā':['kumbha','mṛttikā'],
  'kākabaliḥ':['kāka','bali'],
  'kṛṣṇasarpaḥ':['kṛṣṇa','sarpa'],
  'kṛṣṇaśritaḥ':['kṛṣṇa','śrita'],
  'lokanāthaḥ':['loka','nātha'],
  'mahābāhuḥ':['mahā','bāhu'],
  'mahārājaḥ':['mahā','rājan'],
  'mahāvīraḥ':['mahā','vīra'],
  'manujaḥ':['manu','ja'],
  'meghaśyāmaḥ':['megha','śyāma'],
  'muhūrtasukham':['muhūrta','sukha'],
  'mātāpitarau':['mātṛ','pitṛ'],
  'mūrtipūjā':['mūrti','pūjā'],
  'nagaragāmī':['nagara','gāmin'],
  'nagaḥ':['na','ga'],
  'nirjitakāmaḥ':['nirjita','kāma'],
  'nirjitaḥ':['nir','jita'],
  'nirmakṣikam':['nir','makṣikā'],
  'nīlameghaḥ':['nīla','megha'],
  'nīlotpalam':['nīla','utpala'],
  'nṛpabhītiḥ':['nṛpa','bhīti'],
  'nṛpahitam':['nṛpa','hita'],
  'padmanābhaḥ':['padma','nābha'],
  'praparṇaḥ':['pra','parṇa'],
  'prapitāmahaḥ':['pra','pitāmaha'],
  'pratiagniṣṭomam':['prati','agniṣṭoma'],
  'pravrājitaḥ':['pra','vrājita'],
  'pravātaḥ':['pra','vāta'],
  'premadhūrtaḥ':['preman','dhūrta'],
  'priyadattaḥ':['priya','datta'],
  'prācāryaḥ':['pra','ācārya'],
  'prāñjaliḥ':['pra','añjali'],
  'puruṣavyāghraḥ':['puruṣa','vyāghra'],
  'pācikābhāryaḥ':['pācikā','bhārya'],
  'pāpabhīruḥ':['pāpa','bhīru'],
  'pāṇipādamukham':['pāṇi','pāda+mukha'],
  'pāṭhaśālā':['pāṭha','śālā'],
  'pītāmbaram':['pīta','ambara'],
  'pītāmbaraḥ':['pīta','ambara'],
  'pūrvakāyaḥ':['pūrva','kāya'],
  'raṇapaṇḍitaḥ':['raṇa','paṇḍita'],
  'rājalakṣmīḥ':['rājan','lakṣmī'],
  'rājaparicārakaḥ':['rājan','paricāraka'],
  'rājapuruṣaḥ':['rājan','puruṣa'],
  'rājaputraḥ':['rājan','putra'],
  'rājarṣiḥ':['rājan','ṛṣi'],
  'rājasevakaḥ':['rājan','sevaka'],
  'rāmadūtaḥ':['rāma','dūta'],
  'rāmakṛṣṇau':['rāma','kṛṣṇa'],
  'rāmalakṣmaṇau':['rāma','lakṣmaṇa'],
  'rāmavacanam':['rāma','vacana'],
  'sakṛṣṇaḥ':['sa','kṛṣṇa'],
  'samadhvaḥ':['sam','adhvan'],
  'saptarṣayaḥ':['sapta','ṛṣi'],
  'saputraḥ':['sa','putra'],
  'sarāmaḥ':['sa','rāma'],
  'satyadhṛtiḥ':['satya','dhṛti'],
  'saṃjñā':['sam','jñā'],
  'saṃkaṭamuktaḥ':['saṃkaṭa','mukta'],
  'saṃsārārṇavaḥ':['saṃsāra','arṇava'],
  'siṃhabhayam':['siṃha','bhaya'],
  'snānārtham':['snāna','artha'],
  'sukāpetaḥ':['sukha','apeta'],
  'sureśaḥ':['sura','īśa'],
  'svargagataḥ':['svarga','gata'],
  'svargapatitaḥ':['svarga','patita'],
  'sūryacandrou':['sūrya','candra'],
  'trilokaḥ':['tri','loka'],
  'upagaṅgam':['upa','gaṅgā'],
  'upaviṣṭaḥ':['upa','viṣṭa'],
  'vanavāsaḥ':['vana','vāsa'],
  'vidyādhanam':['vidyā','dhana'],
  'vidyālayaḥ':['vidyā','ālaya'],
  'vidyāpraṇītaḥ':['vidyā','praṇīta'],
  'vijñānam':['vi','jñāna'],
  'vyāghrabhītaḥ':['vyāghra','bhīta'],
  'vākkalahaḥ':['vāc','kalaha'],
  'vākyapadīyam':['vākya','pada'],
  'vīrapuruṣaḥ':['vīra','puruṣa'],
  'vṛkabhītiḥ':['vṛka','bhīti'],
  'vṛkṣapatitaḥ':['vṛkṣa','patita'],
  'yajñadīkṣitaḥ':['yajña','dīkṣita'],
  'yathāśakti':['yathā','śakti'],
  'yogaśālā':['yoga','śālā'],
  'yuddhanipuṇaḥ':['yuddha','nipuṇa'],
  'yudhiṣṭhiraḥ':['yudhi','sthira'],
  'yūpadāruḥ':['yūpa','dāru'],
  'yūthapatiḥ':['yūtha','pati'],
  'ātmaviśvāsaḥ':['ātman','viśvāsa'],
  'śivabhaktaḥ':['śiva','bhakta'],
  'śivābhaktaḥ':['śiva','bhakta'],
  'śmaśānaḥ':['śava','śayana'],
  'śākapārthivaḥ':['śāka(priya)','pārthiva'],
  'śāstrakuśalaḥ':['śāstra','kuśala'],
  'śītoṣṇam':['śīta','uṣṇa'],
  'brahmarṣiḥ':['brahman','ṛṣi'],
  'jalamagnaḥ':['jala','magna'],
  'kāryacaturaḥ':['kārya','catura'],
  'kāryadakṣaḥ':['kārya','dakṣa'],
  'nyāyapaṇḍitaḥ':['nyāya','paṇḍita'],
  'nītinipuṇaḥ':['nīti','nipuṇa'],
  'puraḥphalaḥ':['puras','phala'],
  'raktalatā':['rakta','latā'],
  'sthālīpakvaḥ':['sthālī','pakva'],
  'sundarakanyā':['sundara','kanyā'],
  'tuṅgavṛkṣaḥ':['tuṅga','vṛkṣa'],
  'vanadevī':['vana','devī'],
  'vākpaṭuḥ':['vāc','paṭu'],
  'yogasiddhiḥ':['yoga','siddhi'],
  'ātapaśuṣkaḥ':['ātapa','śuṣka'],
  'īśvarādhīnaḥ':['īśvara','adhīna'],
};

// ── CANONICAL DATABASE ────────────────────────────────────────────────────────
// Keys: lowercase IAST (no case ending variants), value: {key, src, note?}
var CANONICAL_DB = {
  // AVYAYĪBHĀVA
  'upagaṅgam': {key:'r_avyayibhava', src:'Leitan §7.2', trans:'gaṅgāyāḥ samīpam — близ Ганги'},
  'nirmakṣikam': {key:'r_avyayibhava', src:'Leitan §7.5', trans:'makṣikāṇām abhāvaḥ — безмушно: нет мух'},
  'yathāśakti':       {key:'r_avyayibhava', src:'Leitan §7.10'},
  'anugaṅgam':        {key:'r_avyayibhava', src:'Leitan §7.9'},
  'pratiagniṣṭomam':  {key:'r_avyayibhava', src:'Leitan §7.3'},
  'adhihari':         {key:'r_avyayibhava', src:'Leitan §7.1'},
  // DVANDVA — itaretara
  'rāmakṛṣṇau': {key:'r_dv_itaretara', src:'Leitan §6.1.1', trans:'rāmaś ca kṛṣṇaś ca — Рама и Кришна'},
  'sūryacandrou':     {key:'r_dv_itaretara', src:'Zaliznyak §192'},
  'hastyaśvāḥ':       {key:'r_dv_itaretara', src:'Zaliznyak §192'},
  'mātāpitarau':      {key:'r_dv_itaretara', src:'Ruppel p.141'},
  'rāmalakṣmaṇau':    {key:'r_dv_itaretara', src:'Sandhan 2019'},
  'dharmārthakāmamokṣāḥ': {key:'r_dv_itaretara', src:'Leitan §6.1.4'},
  'indraviṣṇū':       {key:'r_dv_itaretara', src:'Ruppel p.141 (Vedic)'},
  // DVANDVA — samāhāra
  'pāṇipādamukham': {key:'r_dv_samahara', src:'Leitan §6.2.2', trans:'pāṇī ca pādau ca mukhaṃ ca — руки, ноги и лицо'},
  'candratārakam':    {key:'r_dv_samahara', src:'Zaliznyak §192'},
  'vākyapadīyam':     {key:'r_dv_samahara', src:'standard example'},
  // BAHUVRĪHI
  'pītāmbaraḥ': {key:'r_bahuvrishi', src:'Leitan §5.1.5', trans:'pītam ambaraṃ yasya saḥ — тот, чья одежда жёлтая'},
  'pītāmbaram':       {key:'r_bahuvrishi', src:'Leitan §5.1.5', note:'same compound, neuter form'},
  'dīrghabāhuḥ': {key:'r_bahuvrishi', src:'Zaliznyak §194', trans:'dīrghāḥ bāhavo yasya saḥ — длиннорукий'},
  'abhāryaḥ':         {key:'r_bahuvrishi', src:'Leitan §5.1.7 (nañ-bv)'},
  'cakrapāṇiḥ':       {key:'r_bahuvrishi', src:'Leitan §5.2.1'},
  'gataprāṇaḥ':       {key:'r_bahuvrishi', src:'Zaliznyak §194'},
  'nirjitakāmaḥ':     {key:'r_bahuvrishi', src:'Leitan §5.1.2'},
  'mahābāhuḥ':        {key:'r_bahuvrishi', src:'Ruppel p.140'},
  'caturānanaḥ':      {key:'r_bahuvrishi', src:'Leitan §5.1 (Brahmā)'},
  'pācikābhāryaḥ':    {key:'r_bahuvrishi', src:'Sandhan 2019'},
  'aputraḥ':          {key:'r_bahuvrishi', src:'Leitan §5.1.7', note:'context-dependent: also nañ-tp possible'},
  'nīlotpalam':       {key:'r_bahuvrishi', src:'Leitan §4.2', note:'also karmadhāraya — context decides'},
  // KARMADHĀRAYA — viśeṣaṇapūrvapada
  'meghaśyāmaḥ': {key:'r_km_adj', src:'Leitan §4.2.5', trans:'megha iva śyāmaḥ — тёмный как туча'},
  'mahārājaḥ': {key:'r_km_adj', src:'Leitan §4.2.1', trans:'mahāṃś cāsau rājā ca — великий царь'},
  'mahāvīraḥ':        {key:'r_km_adj', src:'Zaliznyak §193'},
  'kṛṣṇasarpaḥ':      {key:'r_km_adj', src:'Leitan §4.2.1', trans:'kṛṣṇaś cāsau sarpaś ca — чёрная змея (особый вид кобры)'},
  'nīlameghaḥ':       {key:'r_km_adj', src:'Ruppel p.138'},
  'śītoṣṇam': {key:'r_km_adj', src:'Leitan §4.2.4 (ubhayapada)', trans:'śītaṃ ca tad uṣṇaṃ ca — тёплый-холодный'},
  'priyadattaḥ':      {key:'r_km_adj', src:'Leitan §4.2.1'},
  // KARMADHĀRAYA — apposition
  'rājarṣiḥ': {key:'r_km_appos', src:'Leitan §4.2.2', trans:'rājā ca sa ṛṣiś ca — царь-провидец'},
  'vīrapuruṣaḥ':      {key:'r_km_appos', src:'Zaliznyak §193'},
  'rājalakṣmīḥ':      {key:'r_km_appos', src:'Leitan §4.2.2'},
  // KARMADHĀRAYA — upamāna
  'candramukham':     {key:'r_km_upamana', src:'Leitan §4.2.5'},
  'puruṣavyāghraḥ':   {key:'r_km_upamana', src:'Ruppel p.139'},
  'padmanābhaḥ':      {key:'r_km_upamana', src:'Leitan §4.2.5', note:'lotus-navel'},
  // KARMADHĀRAYA — rūpaka
  'vidyādhanam': {key:'r_km_rupaka', src:'Leitan §4.2.7', trans:'vidyā eva dhanam — знание есть богатство'},
  'saṃsārārṇavaḥ':    {key:'r_km_rupaka', src:'Leitan §4.2.7', trans:'saṃsāra eva arṇavaḥ — бытие есть океан', note:'rūpaka: X eva Y — отождествление через eva, НЕ координация'},
  // TATPURUṢA — ṣaṣṭhī (T6, 40.56%)
  'rājaputraḥ': {key:'r_tp_gen', src:'Leitan §4.1.6', trans:'rājñaḥ putraḥ — сын царя'},
  'himālayaḥ': {key:'r_tp_gen', src:'Leitan §4.1.6', trans:'himasya ālayaḥ — обитель снега'},
  'devadattaḥ':       {key:'r_tp_gen', src:'Zaliznyak §193'},
  'rājapuruṣaḥ':      {key:'r_tp_gen', src:'Leitan §4.1.6 (also ambig. bv)'},
  'śivabhaktaḥ':      {key:'r_tp_gen', src:'standard example: śivasya bhaktaḥ'},
  'śivābhaktaḥ': {key:'r_tp_gen', src:'standard example: śivasya bhaktaḥ', trans:'śivasya bhaktaḥ — почитатель Шивы', trans:'śivasya bhaktaḥ — почитатель Шивы'},
  'indriyanigrahaḥ':  {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'daśarathaputraḥ':  {key:'r_tp_gen', src:'Sandhan 2019'},
  'devapūjā':         {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'mūrtipūjā':        {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'devamandiram':     {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'vidyālayaḥ':       {key:'r_tp_gen', src:'Leitan §4.1.6: vidyāyāḥ ālayaḥ'},
  'kulaguruḥ':        {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'kulapatiḥ':        {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'yūthapatiḥ':       {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'sureśaḥ':          {key:'r_tp_gen', src:'Leitan §4.1.6: surāṇām īśaḥ'},
  'gaṇeśaḥ':          {key:'r_tp_gen', src:'Leitan §4.1.6: gaṇānām īśaḥ'},
  'rājasevakaḥ':      {key:'r_tp_gen', src:'Leitan §4.1.6: rājñaḥ sevakaḥ'},
  'rāmadūtaḥ':        {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'rājaparicārakaḥ':  {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'rāmavacanam':      {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'arthopārjanam':    {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'kaṇṭhābharaṇam':   {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'dharmalakṣaṇam':   {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'pūrvakāyaḥ':       {key:'r_tp_gen', src:'Leitan §prathamā: pūrvaṃ kāyasya'},
  'ardhapippalī':     {key:'r_tp_gen', src:'Leitan §prathamā: ardhaṃ pippalyāḥ'},
  // TATPURUṢA dvitīyā
  'duḥkhātītaḥ':      {key:'r_tp_acc', src:'Leitan §4.1.2: duḥkham atītaḥ'},
  'kṛṣṇaśritaḥ':      {key:'r_tp_acc', src:'Leitan §4.1.2: kṛṣṇaṃ śritaḥ'},
  'muhūrtasukham':    {key:'r_tp_acc', src:'Leitan §4.1.2: muhūrtaṃ sukham'},
  'svargagataḥ':      {key:'r_tp_acc', src:'Leitan §4.1.2'},
  // TATPURUṢA tṛtīyā
  'haritrātaḥ':       {key:'r_tp_inst', src:'Leitan §4.1.3: hariṇā trātaḥ'},
  // TATPURUṢA caturthī
  'yūpadāruḥ':        {key:'r_tp_dat', src:'Leitan §4.1.4: yūpāya dāruḥ'},
  'kumbhamṛttikā':    {key:'r_tp_dat', src:'Leitan §4.1.4: kumbhāya mṛttikā'},
  'snānārtham':       {key:'r_tp_dat', src:'Leitan §4.1.4: snānāya idam'},
  'bhūtabaliḥ':       {key:'r_tp_dat', src:'Leitan §4.1.4: bhūtebhyaḥ baliḥ'},
  'gosukham':         {key:'r_tp_dat', src:'Leitan §4.1.4: gave sukham'},
  'nṛpahitam':        {key:'r_tp_dat', src:'Leitan §4.1.4: nṛpāya hitam'},
  'gorakṣitam':       {key:'r_tp_dat', src:'Leitan §4.1.4: gobhyaḥ rakṣitam'},
  'yogaśālā':         {key:'r_tp_dat', src:'Leitan §4.1.4: yogāya śālā'},
  'dhanalobhaḥ':      {key:'r_tp_dat', src:'Leitan §4.1.4: dhanāya lobhaḥ'},
  // TATPURUṢA pañcamī
  'vyāghrabhītaḥ':    {key:'r_tp_abl', src:'Leitan §4.1.5: vyāghrād bhītaḥ'},
  'vṛkabhītiḥ':       {key:'r_tp_abl', src:'Leitan §4.1.5'},
  'nṛpabhītiḥ':       {key:'r_tp_abl', src:'Leitan §4.1.5'},
  'sukāpetaḥ':        {key:'r_tp_abl', src:'Leitan §4.1.5: sukhād apetaḥ'},
  'kalpanāpoḍhaḥ':    {key:'r_tp_abl', src:'Leitan §4.1.5'},
  'saṃkaṭamuktaḥ':    {key:'r_tp_abl', src:'Leitan §4.1.5'},
  'vṛkṣapatitaḥ':     {key:'r_tp_abl', src:'Leitan §4.1.5'},
  'dharmabhraṣṭaḥ':   {key:'r_tp_abl', src:'Leitan §4.1.5'},
  // TATPURUṢA saptamī
  'premadhūrtaḥ':     {key:'r_tp_loc', src:'Leitan §4.1.7: premṇi dhūrtaḥ'},
  'akṣadhūrtaḥ':      {key:'r_tp_loc', src:'Leitan §4.1.7'},
  'vidyāpraṇītaḥ':    {key:'r_tp_loc', src:'Leitan §4.1.7'},
  'kalāpravīṇaḥ':     {key:'r_tp_loc', src:'Leitan §4.1.7'},
  'kāryacaturaḥ':     {key:'r_tp_loc', src:'Leitan §4.1.7'},
  'vākpaṭuḥ':         {key:'r_tp_loc', src:'Leitan §4.1.7'},
  'kāryadakṣaḥ':      {key:'r_tp_loc', src:'Leitan §4.1.7'},
  'nītinipuṇaḥ':      {key:'r_tp_loc', src:'Leitan §4.1.7'},
  'nyāyapaṇḍitaḥ':    {key:'r_tp_loc', src:'Leitan §4.1.7'},
  'ātapaśuṣkaḥ':      {key:'r_tp_loc', src:'Leitan §4.1.7'},
  'jalamagnaḥ':       {key:'r_tp_loc', src:'Leitan §4.1.7'},
  'sthālīpakvaḥ':     {key:'r_tp_loc', src:'Leitan §4.1.7'},
  'yogasiddhiḥ':      {key:'r_tp_loc', src:'Leitan §4.1.7'},
  'vanavāsaḥ':        {key:'r_tp_loc', src:'Leitan §4.1.7'},
  'īśvarādhīnaḥ':     {key:'r_tp_loc', src:'Leitan §4.1.7'},
  // KARMADHĀRAYA
  'sundarakanyā': {key:'r_km_adj', src:'Leitan §4.2.1: sundarā ca asau kanyā ca', trans:'sundarā ca asau kanyā ca — красивая девушка'},
  'tuṅgavṛkṣaḥ': {key:'r_km_adj', src:'Leitan §4.2.1: tuṅgaś ca asau vṛkṣaś ca', trans:'tuṅgaś ca asau vṛkṣaś ca — высокое дерево'},
  'raktalatā': {key:'r_km_adj', src:'Leitan §4.2.1: raktā cāsau latā ca', trans:'raktā cāsau latā ca — красная лиана'},
  'brahmarṣiḥ':       {key:'r_km_appos', src:'Leitan §4.2.2: brahmā ca ṛṣiś ca'},
  'śītoṣṇam':         {key:'r_km_ubhaya', src:'Leitan §4.2.4: śītaṃ ca tad uṣṇaṃ ca'},
  'haritāruṇam':      {key:'r_km_ubhaya', src:'Leitan §4.2.4'},
  'guṇabuddhiḥ': {key:'r_km_sambhavana', src:'Leitan §sambhāvanā: guṇa iti buddhiḥ', trans:'guṇa iti buddhiḥ — познание качества (вайшешика)'},
  'śākapārthivaḥ': {key:'r_km_madhyama', src:'Leitan §madhyamapada: śākapriyaḥ pārthivaḥ', trans:'śākapriyaḥ pārthivaḥ — царь-любитель овощей'},
  'devabrāhmaṇaḥ':    {key:'r_km_madhyama', src:'Leitan §madhyamapada: devapūjako brāhmaṇaḥ'},
  // DVIGU
  'trilokaḥ': {key:'r_km_dvigu', src:'Leitan §I.3', trans:'trayāṇāṃ lokānāṃ samāhāraḥ — три мира'},
  'saptarṣayaḥ':      {key:'r_km_dvigu', src:'Leitan §I.3'},
  // BAHUVRĪHI saha
  'saputraḥ': {key:'r_bv_saha', src:'Leitan §5.1.4: saha putreṇa', trans:'saha putreṇa iti — пребывающий с сыном'},
  'sakṛṣṇaḥ': {key:'r_bv_saha', src:'Leitan §5.1.4', trans:'saha kṛṣṇena iti — пребывающий с Кришной'},
  'sarāmaḥ':          {key:'r_bv_saha', src:'Leitan §5.1.4'},
  // BAHUVRĪHI prādi
  'prāñjaliḥ':        {key:'r_bv_pradi', src:'Leitan §5.1.3'},
  'praparṇaḥ':        {key:'r_bv_pradi', src:'Leitan §5.1.3'},
  // BAHUVRĪHI
  'puraḥphalaḥ':      {key:'r_bahuvrishi', src:'Leitan §5: pratyāsannāni phalāni yasya'},
  'caturānanaḥ':      {key:'r_bahuvrishi', src:'Leitan §5 (Brahmā, four-faced)'},
  'mahābāhuḥ':        {key:'r_bahuvrishi', src:'Leitan §5.1'},
  // DVANDVA
  'rāmalakṣmaṇau':    {key:'r_dv_itaretara', src:'Sandhan 2019'},
  'indraviṣṇū':       {key:'r_dv_itaretara', src:'Ruppel p.141 (Vedic natural pair)'},

  'lokanāthaḥ':       {key:'r_tp_gen', src:'Leitan §9 (ambig. bv)', note:'also bahuvrīhi — context decides'},
  'rāmadūtaḥ':        {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'vanadevī':         {key:'r_tp_gen', src:'Leitan §4.1.6'},
  'kumbhakāraḥ': {key:'r_tp_gen', src:'Leitan §4.1.11 (upapada)', trans:'kuṃbhaṃ karoti iti — горшечник'},
  // TATPURUṢA — dvitīyā
  'grāmagataḥ':       {key:'r_tp_acc', src:'Leitan §4.1.2'},
  'gṛhajātaḥ':        {key:'r_tp_acc', src:'Zaliznyak §193'},
  'svargagataḥ':      {key:'r_tp_acc', src:'Leitan §4.1.2'},
  // TATPURUṢA — tṛtīyā
  'vākkalahaḥ':       {key:'r_tp_inst', src:'Leitan §4.1.3'},
  'dhānyārthaḥ':      {key:'r_tp_inst', src:'Leitan §4.1.3'},
  // TATPURUṢA — caturthī
  'pāṭhaśālā':        {key:'r_tp_dat', src:'Leitan §4.1.4'},
  'brāhmaṇahitam':    {key:'r_tp_dat', src:'Leitan §4.1.4'},
  'kākabaliḥ':        {key:'r_tp_dat', src:'Leitan §4.1.4'},
  // TATPURUṢA — pañcamī
  'caurabhayam': {key:'r_tp_abl', src:'Leitan §4.1.5', trans:'caurād bhayam — страх перед вором'},
  'svargapatitaḥ':    {key:'r_tp_abl', src:'Leitan §4.1.5'},
  'siṃhabhayam':      {key:'r_tp_abl', src:'Leitan §4.1.5'},
  // TATPURUṢA — saptamī
  'yuddhanipuṇaḥ': {key:'r_tp_loc', src:'Leitan §4.1.7', trans:'yuddhe nipuṇaḥ — искусный в бою'},
  'akṣaśauṇḍaḥ':      {key:'r_tp_loc', src:'Leitan §4.1.7'},
  'śāstrakuśalaḥ':    {key:'r_tp_loc', src:'Leitan §4.1.7'},
  // TATPURUṢA — nañ (F=99.3%!)
  'abrāhmaṇaḥ': {key:'r_tp_nan', src:'Leitan §4.1.8', trans:'na brāhmaṇaḥ — не-брахман'},
  'nagaḥ':            {key:'r_tp_nan', src:'Leitan §4.1.8'},
  'ajñānam':          {key:'r_tp_nan', src:'Sandhan 2019'},
  'akāraṇam':         {key:'r_tp_nan', src:'Sandhan 2019 (ambig. nañ-bv)'},
  // UPAPADA
  'kumbhakāraḥ':      {key:'r_tp_upapada', src:'Leitan §4.1.11: kuṃbhaṃ karoti iti'},
  'manujaḥ': {key:'r_tp_upapada', src:'Leitan §4.1.11: manoḥ jātaḥ', trans:'manoḥ jātaḥ iti manujaḥ — человек (рождённый от Ману)'},
  'nagaragāmī': {key:'r_tp_upapada', src:'Leitan §4.1.11', trans:'nagaraṃ gacchati iti — идущий в город'},
  'śmaśānaḥ':         {key:'r_tp_upapada', src:'Leitan §aluk/upapada: śavāḥ śerate atra'},
  'grāmevāsī': {key:'r_tp_aluk',    src:'Leitan §aluk: grāme vasati', trans:'grāme vasati iti — живущий в деревне'},
  // ALUK-SAMĀSA
  'yudhiṣṭhiraḥ': {key:'r_tp_aluk', src:'Leitan §aluk: yudhi sthiraḥ', trans:'yudhi sthiraḥ — стойкий в битве'},
  'divijaḥ': {key:'r_tp_aluk', src:'Leitan §aluk: divi jātaḥ', trans:'divi jātaḥ — рождённый на небе'},
  // PRĀDI-tatpuruṣa (preposition first component)
  // Note: in our 5-node tree, prādi-tp is reached via:
  //   step1=No (user misses that pra- IS avyaya) → ... → ask_tp_case
  //   OR step1=Yes, step2=No (not adverb), dvandva_2=No → ask_bv_role...
  // Canonical key is r_tp_gen as closest; note explains prādi
  'pravātaḥ': {key:'r_tp_pradi', src:'Leitan §4.1.9: prakṛṣṭaḥ vātaḥ', trans:'prakṛṣṭaḥ vātaḥ — сильный ветер'},
  'prācāryaḥ':        {key:'r_tp_pradi', src:'Leitan §4.1.9: pragataḥ ācāryaḥ'},
  'samadhvaḥ':        {key:'r_tp_pradi', src:'Leitan §4.1.9: saṃgataḥ adhvānam'},
  'prapitāmahaḥ': {key:'r_tp_pradi', src:'Leitan §4.1.9: pragataḥ pitāmahaḥ', trans:'pragataḥ pitāmahaḥ — прадед'},
  'anumānam':         {key:'r_tp_pradi', src:'Leitan §4.1.9: [arthasya] paścān mānam'},
  'vijñānam': {key:'r_tp_pradi', src:'Leitan §4.1.10 (gati): viśiṣṭaṃ jñānam', trans:'viśiṣṭaṃ jñānam — особое знание'},
  'pravrājitaḥ':      {key:'r_tp_pradi', src:'prādi-tatpuruṣa'},
  'upaviṣṭaḥ':        {key:'r_tp_pradi', src:'prādi-tatpuruṣa: upa- + viṣṭa-'},
  'nirjitaḥ':         {key:'r_tp_pradi', src:'prādi-tatpuruṣa: nir- + jita-'},
  'saṃjñā':           {key:'r_tp_pradi', src:'prādi-tatpuruṣa: sam- + jñā-'},
  'arthakuśalaḥ':  {key:'r_tp_loc',     src:'Leitan §4.1.7 (kuśala-rule)',       vigraha:'arthe kuśalaḥ'},
  'bhikṣāṭanam':   {key:'r_tp_dat',     src:'Leitan §4.1.4',                     vigraha:'bhikṣāyai aṭanam'},
  'dharmaśīlaḥ':   {key:'r_bahuvrishi', src:'MW: mfn. of a virtuous disposition; DCS cmps: bahuvrihi', vigraha:'dharmaḥ śīlaṃ yasya saḥ'},
  'durganipuṇaḥ':  {key:'r_tp_loc',     src:'Leitan §4.1.7 (nipuṇa-rule)',       vigraha:'durge nipuṇaḥ'},
  'hṛdayagrāhī':   {key:'r_tp_upapada', src:'Leitan §4.1.11 (upapada: kṛdanta)', vigraha:'hṛdayaṃ gṛhṇāti iti'},
  'pāpabhīruḥ':    {key:'r_tp_abl',     src:'Leitan §4.1.5 (fear-rule: bhī-)',   vigraha:'pāpād bhīruḥ'},
  'raṇapaṇḍitaḥ':  {key:'r_tp_loc',     src:'Leitan §4.1.7 (paṇḍita-rule)',      vigraha:'raṇe paṇḍitaḥ'},
  'ātmaviśvāsaḥ':  {key:'r_tp_gen',     src:'ṣaṣṭhī default',                   vigraha:'ātmanaḥ viśvāsaḥ'},
  'pratidinam':       {key:'r_avyayibhava', src:'Leitan §7.4: dine dine iti', trans:'dine dine iti — каждый день'},
  'puruṣavyāghraḥ':   {key:'r_km_upamana', src:'Leitan §4.2.3: puruṣaḥ vyāghra iva', trans:'puruṣaḥ vyāghra iva — муж-тигр'},
  'śākapārthivaḥ':    {key:'r_km_madhyama', src:'Leitan §4.2.6: śākapriyaḥ pārthivaḥ', trans:'śākapriyaḥ pārthivaḥ — царь-вегетарианец'},
  'pītāmbaraḥ':       {key:'r_bahuvrishi', src:'Leitan §5.1.1: pītam ambaraṃ yasya saḥ', trans:'pītam ambaraṃ yasya saḥ — в жёлтых одеждах'},
  'aputraḥ':          {key:'r_bahuvrishi', src:'Leitan §5.1.6: na vidyate putro yasya saḥ', trans:'na vidyate putro yasya saḥ — бездетный'},
  'praparṇaḥ':        {key:'r_bv_pradi', src:'Leitan §5.2.2: prapatitāni parṇāni yasya saḥ', trans:'prapatitāni parṇāni yasya saḥ — безлистный'},
  'ardharātraḥ':      {key:'r_tp_gen', src:'Leitan §4.1.1: ardhaṃ rātreḥ', trans:'ardhaṃ rātreḥ — полночь'},
  'nīlotpalam':       {key:'r_km_adj', src:'Leitan §4.2.5: nīlam utpalam', trans:'nīlam utpalam — синий лотос'},
  'pañcagavam':       {key:'r_km_dvigu', src:'Leitan §4.2.8: pañcānāṃ gavāṃ samāhāraḥ', trans:'pañcānāṃ gavāṃ samāhāraḥ — пять коров'},
  'saputraḥ':         {key:'r_bv_saha', src:'Leitan §5.1.8: putreṇa saha', trans:'putreṇa saha — с сыном'},
  'pāṇipādam':        {key:'r_dv_samahara', src:'Leitan §6.1.3: pāṇī ca pādau ca', trans:'pāṇī ca pādau ca — руки и ноги'},
  'rāmalakṣmaṇau':    {key:'r_dv_itaretara', src:'Leitan §6.2.3: rāmaś ca lakṣmaṇaś ca', trans:'rāmaś ca lakṣmaṇaś ca — Рама и Лакшмана'},
  'pratyakṣam':       {key:'r_avyayibhava', src:'Leitan §7.7: akṣṇoḥ prati', trans:'akṣṇoḥ prati — наглядно, перед глазами'},
  'anurūpam':         {key:'r_avyayibhava', src:'Leitan §7.8: rūpasya yogyam', trans:'rūpasya yogyam — соответственно'},
  'daṇḍādaṇḍi':       {key:'r_bahuvrishi', src:'Leitan §8: daṇḍaiś ca daṇḍaiś ca prahṛtya', trans:'daṇḍaiś ca daṇḍaiś ca — палка на палку'},
  'nṛpatiḥ':          {key:'r_tp_gen', src:'Leitan §1: nṝṇāṃ patiḥ', trans:'nṝṇāṃ patiḥ — владыка людей'},
  'devadattaḥ':       {key:'r_tp_inst', src:'Leitan §2: devena dattaḥ', trans:'devena dattaḥ — данный богом'},
  'rāmaputraḥ':       {key:'r_tp_gen', src:'Leitan §3: rāmasya putraḥ', trans:'rāmasya putraḥ — сын Рамы'},
  'kṛṣṇāśritaḥ':      {key:'r_tp_acc', src:'Leitan §4.1.2: kṛṣṇam āśritaḥ', trans:'kṛṣṇam āśritaḥ — прибегнувший к Кришне'},
  'agnihotram':       {key:'r_tp_dat', src:'Leitan §4.1.4: agnaye hotram', trans:'agnaye hotram — жертва Агни'},
  'rājapuruṣaḥ':      {key:'r_tp_gen', src:'Leitan §4.1.6: rājñaḥ puruṣaḥ', trans:'rājñaḥ puruṣaḥ — слуга царя'},
  'ghanaśyāmaḥ':      {key:'r_km_upamana', src:'Leitan §4.2.2: ghana iva śyāmaḥ', trans:'ghana iva śyāmaḥ — тёмный как туча'},
  'vidyādhanaṃ':      {key:'r_km_rupaka', src:'Leitan §4.2.4: vidyā eva dhanam', trans:'vidyā eva dhanam — знание-богатство'},
  'śītoṣṇam':         {key:'r_dv_samahara', src:'Leitan §6.1.1: śītaṃ ca uṣṇaṃ ca', trans:'śītaṃ ca uṣṇaṃ ca — холод и жар'},
  'upakṛṣṇam':        {key:'r_avyayibhava', src:'Leitan §7.1: kṛṣṇasya samīpam', trans:'kṛṣṇasya samīpam — близ Кришны'},
  'haritrātaḥ':       {key:'r_tp_inst', src:'Leitan §4.1.3: hariṇā trātaḥ', trans:'hariṇā trātaḥ — спасённый Хари'},
  'corabhayam':       {key:'r_tp_abl', src:'Leitan §4.1.5: corād bhayam', trans:'corād bhayam — страх перед вором'},
  'akṣaśauṇḍaḥ':      {key:'r_tp_loc', src:'Leitan §4.1.7: akṣeṣu śauṇḍaḥ', trans:'akṣeṣu śauṇḍaḥ — искусный в игре в кости'},
  'cakrapāṇiḥ':       {key:'r_bahuvrishi', src:'Leitan §5.1.2: cakraṃ pāṇau yasya saḥ', trans:'cakraṃ pāṇau yasya saḥ — с диском в руке'},
  'caturmukhaḥ':      {key:'r_bahuvrishi', src:'Leitan §5.1.3: catvāri mukhāni yasya saḥ', trans:'catvāri mukhāni yasya saḥ — четырёхликий'},
  'nirmakṣikam':      {key:'r_avyayibhava', src:'Leitan §7.2: makṣikāṇām abhāvaḥ', trans:'makṣikāṇām abhāvaḥ — без мух'},
  'yudhiṣṭhiraḥ':     {key:'r_tp_aluk', src:'Leitan §4.1.8: yudhi sthiraḥ', trans:'yudhi sthiraḥ — стойкий в бою'},
  'kṛṣṇasarpaḥ':      {key:'r_km_adj', src:'Leitan §4.2.1: kṛṣṇaḥ sarpaḥ', trans:'kṛṣṇaḥ sarpaḥ — чёрная змея'},
  'śītoṣṇaḥ':         {key:'r_km_ubhaya', src:'Leitan §4.2.7: śītaś ca uṣṇaś ca', trans:'śītaś ca uṣṇaś ca — холодно-горячий'},
  'mahābāhuḥ':        {key:'r_bahuvrishi', src:'Leitan §5.1.4: mahāntau bāhū yasya saḥ', trans:'mahāntau bāhū yasya saḥ — могучерукий'},
  'yathāśakti':       {key:'r_avyayibhava', src:'Leitan §7.3: śaktim anatikramya', trans:'śaktim anatikramya — по мере сил'},
  'atimālaḥ':         {key:'r_tp_pradi', src:'Leitan §4.1.9: atikrānto mālām', trans:'atikrānto mālām — превзошедший гирлянду'},
  'kumbhakāraḥ':      {key:'r_tp_upapada', src:'Leitan §4.1.11: kumbhaṃ karoti iti', trans:'kumbhaṃ karoti iti — горшечник'},
  'vīrapuruṣakaḥ':    {key:'r_bahuvrishi', src:'Leitan §5.1.5: vīrāḥ puruṣāḥ yasmin saḥ', trans:'vīrāḥ puruṣāḥ yasmin — с храбрыми мужами'},
  'sukhaduḥkham':     {key:'r_dv_samahara', src:'Leitan §6.1.4: sukhaṃ ca duḥkhaṃ ca', trans:'sukhaṃ ca duḥkhaṃ ca — счастье и горе'},
  'putrādiḥ':         {key:'r_bahuvrishi', src:'Leitan §5.1.7: putra ādiḥ yeṣāṃ te', trans:'putra ādiḥ yeṣāṃ te — сыновья и прочие'},
  'vyāghrapādaḥ':     {key:'r_bahuvrishi', src:'Leitan §5.2.1: vyāghrasya pādau iva pādau yasya saḥ', trans:'vyāghrasya pādau iva — с тигриными лапами'},
  'devāsurāḥ':        {key:'r_dv_itaretara', src:'Leitan §6.2.2: devāś ca asurāś ca', trans:'devāś ca asurāś ca — боги и асуры'},
  'parasmaipadam':    {key:'r_tp_aluk',      src:'Leitan §4.1.12: parasmai padam', trans:'parasmai padam — слово для другого (активный залог)'},
  'chāyātaruḥ':       {key:'r_km_madhyama',  src:'Leitan §4.1.13: chāyāpradhānas taruḥ', trans:'chāyāpradhānas taruḥ — тенистое дерево'},
  'trilokī':          {key:'r_km_dvigu',     src:'Leitan §4.3: trayāṇāṃ lokānāṃ samāhāraḥ', trans:'trayāṇāṃ lokānāṃ samāhāraḥ — три мира'},
  'sabhāryaḥ':        {key:'r_bahuvrishi',   src:'Leitan §5.1.9: bhāryayā saha', trans:'bhāryayā saha — с женой'},
  'indrādiḥ':         {key:'r_bahuvrishi',   src:'Leitan §5.4: indra ādiḥ yeṣāṃ te', trans:'indra ādiḥ yeṣāṃ te — Индра и прочие'},
  'dhyānaparaḥ':      {key:'r_bahuvrishi',   src:'Leitan §5.5: dhyānaṃ paro yasya saḥ', trans:'dhyānaṃ paro yasya saḥ — погружённый в созерцание'},
  'jalamātram':       {key:'r_bahuvrishi',   src:'Leitan §5.6: jalam eva mātraṃ yasya tat', trans:'jalam eva mātram — всего лишь вода'},
  'kiṃrūpaḥ':         {key:'r_bahuvrishi',   src:'Leitan §5.7: kiṃ rūpaṃ yasya saḥ', trans:'kiṃ rūpaṃ yasya saḥ — какого вида?'},
  'nirvighnam':       {key:'r_avyayibhava',  src:'Leitan §7.5: vighnānām abhāvaḥ', trans:'vighnānām abhāvaḥ — без препятствий'},
  'atihimam':         {key:'r_avyayibhava',  src:'Leitan §7.6: himasya atyayaḥ', trans:'himasya atyayaḥ — по прошествии зимы'},
  'yathāmati':        {key:'r_avyayibhava',  src:'Leitan §7.10: matim anatikramya', trans:'matim anatikramya — по мере разумения'},
  'prativarṣam':      {key:'r_avyayibhava',  src:'Leitan §7.11: varṣaṃ varṣaṃ prati', trans:'varṣaṃ varṣaṃ prati — ежегодно'},
};

// ── CANONICAL DB · editorial sublist (draft references) ──────────────────────
// Examples from KNOWN_SPLITS that had no reference answer. `vigraha` is the
// proposed analysis, `conf` the editor's confidence. A row sourced to a
// Leitan § follows his rule for the uttarapada (the compound itself may not be
// listed there); 'editorial draft' rows are NOT from Leitan and await MG's
// review before they count as teaching truth.
// MG @DECIDE-C verdict (21-12-2026, consolidated review sheet): all 3 ACCEPTED
// into CANONICAL_DB — src updated from 'editorial draft' to 'MG-approved'.
var CANONICAL_DB_EDITORIAL = {
  'karmaśūraḥ':    {key:'r_tp_loc',     src:'MG-approved',                       vigraha:'karmaṇi śūraḥ',          conf:'medium'},
  'satyadhṛtiḥ':   {key:'r_bahuvrishi', src:'MG-approved',                       vigraha:'satyā dhṛtir yasya saḥ', conf:'medium'},
  'yajñadīkṣitaḥ': {key:'r_tp_loc',     src:'MG-approved',                       vigraha:'yajñe dīkṣitaḥ',         conf:'medium'},
};
// Merge into the lookup table; the sublist object stays introspectable so the
// click-through test can report (and MG can review) it separately.
Object.keys(CANONICAL_DB_EDITORIAL).forEach(function(k){
  if (!CANONICAL_DB[k]) CANONICAL_DB[k] = CANONICAL_DB_EDITORIAL[k];
});

// ── FORMAL STATUS CHECK ───────────────────────────────────────────────────────
// Returns {status:'ok'|'impossible'|'unlikely', reason: string}
function getFormalStatus(optionKey, word) {
  if (!word || word.length < 2) return {status:'ok'};
  var w = word.trim().toLowerCase();

  if (optionKey === 'r_tp_nan') {
    // nañ normally surfaces as a-/an-; na- is allowed only when the known split
    // confirms na- as the first member (nagaḥ = na + gaḥ, Leitan §4.1.8).
    var nanSplit = (typeof KNOWN_SPLITS !== 'undefined') && (KNOWN_SPLITS[word.trim()] || KNOWN_SPLITS[w]);
    var naFirst = !!(nanSplit && nanSplit[0] === 'na');
    if (!naFirst && !/^an?[bcdfghjklmnpqrstvwyzāīūṛśṣṭḍṇñṅḥṃ]/.test(w) && !/^a[^aāiīuūṛe]/.test(w)) {
      return {status:'impossible',
        reason: L('Слово не начинается с a-/an- → nañ формально невозможен',
                  'Word does not start with a-/an- → nañ formally excluded')};
    }
  }
  if (optionKey === 'r_avyayibhava') {
    if (!w.match(/am$|m$/)) {
      return {status:'unlikely',
        reason: L('Авьяибхава — всегда acc.sg.nt. (-am); это слово может не подходить',
                  'Avyayībhāva is always acc.sg.nt. (-am); this word may not qualify')};
    }
  }
  if (optionKey === 'r_dv_samahara') {
    if (!w.match(/am$|m$/)) {
      return {status:'unlikely',
        reason: L('Samāhāra-dvandva — sg.nt. (-am); форма не совпадает',
                  'Samāhāra-dvandva is sg.nt. (-am); form does not match')};
    }
  }
  if (optionKey === 'r_dv_itaretara') {
    if (w.match(/am$|aḥ$/) && !w.match(/au$/)) {
      return {status:'unlikely',
        reason: L('Itaretara-dvandva — обычно du. (-au) или pl. (-āḥ)',
                  'Itaretara-dvandva is usually du. (-au) or pl. (-āḥ)')};
    }
  }
  return {status:'ok'};
}

// ── WORD ANALYSIS HINTS ───────────────────────────────────────────────────────
// Returns array of hint strings about the word's morphological signals
function getWordHints(word) {
  if (!word || word.length < 2) return [];
  var w = word.trim().toLowerCase();
  var hints = [];

  // Prefix analysis
  var preverbs = [
    ['pra','pra- (prefix: forth, away, very) → likely prādi-tatpuruṣa or avyayībhāva'],
    ['upa','upa- (prefix: near, toward) → likely avyayībhāva'],
    ['nir','nir- (prefix: out, without) → likely avyayībhāva'],
    ['sam','sam- (prefix: together, fully) → likely prādi/gati-tatpuruṣa'],
    ['ati','ati- (prefix: over, very) → avyayībhāva OR prādi-tatpuruṣa'],
    ['adhi','adhi- (prefix: above, over) → likely avyayībhāva'],
    ['anu','anu- (prefix: along, after) → likely avyayībhāva'],
    ['abhi','abhi- (prefix: toward, against) → avyayībhāva or prādi'],
    ['pari','pari- (prefix: around, fully) → avyayībhāva or prādi'],
    ['vi','vi- (prefix: apart, without) → prādi-tatpuruṣa'],
    ['su','su- (prefix: good, well) → karmadhāraya or avyayībhāva'],
    ['dur','dur-/duḥ- (prefix: bad, hard) → karmadhāraya'],
    ['niḥ','niḥ-/nis- (prefix: without) → avyayībhāva or nañ-like'],
  ];
  var nañ = /^an?[^aāiīuūṛ]/.test(w) || /^a[bcdfghjklmnpqrstvwyzśṣṭḍṇñṅ]/.test(w);
  // Suppress nañ hint if compound splits with a known first member not starting with a-/an-
  if (nañ) {
    var ks = KNOWN_SPLITS[w] || KNOWN_SPLITS[word.trim()];
    var atsN = (typeof ATTESTED_SPLITS !== 'undefined') && (ATTESTED_SPLITS[w] || ATTESTED_SPLITS[word.trim()]);
    var ksFirst = ks ? ks[0] : (atsN ? atsN[0] : null);
    if (ksFirst && ksFirst.length > 1 && !/^an?[^aāiīuūṛeēo]/.test(ksFirst)) {
      nañ = false; // e.g. anu+māna, ardha+pippalī — not nañ
    } else if (!ks && !atsN && typeof splitCompound === 'function') {
      var sp = splitCompound(word);
      if (sp && sp[0] && sp[0].first.length > 1 && !/^an?[^aāiīuūṛeēo]/.test(sp[0].first)) {
        nañ = false;
      }
    }
  }
  if (nañ) hints.push(L('Начинается с a-/an- → возможен nañ-tatpuruṣa или nañ-bahuvrīhi',
                         'Starts with a-/an- → possible nañ-tatpuruṣa or nañ-bahuvrīhi'));
  else {
    for (var i=0; i<preverbs.length; i++) {
      if (w.startsWith(preverbs[i][0])) { hints.push(preverbs[i][1]); break; }
    }
  }

  // Ending analysis
  var endings = [
    [/am$/,  L('Оканч. -am → Acc.sg.n. или adverb → возможна avyayībhāva',
               'Ends -am → Acc.sg.n. / adverb → possible avyayībhāva')],
    [/aḥ$/,  L('Оканч. -aḥ → Nom.sg.m. → не avyayībhāva',
               'Ends -aḥ → Nom.sg.m. → not avyayībhāva')],
    [/au$/,  L('Оканч. -au → Nom./Acc. du. → возможна itaretara-dvandva',
               'Ends -au → Nom./Acc. du. → possible itaretara-dvandva')],
    [/āḥ$/,  L('Оканч. -āḥ → Nom.pl.m. или Nom.sg.f. → возможна dvandva (pl.)',
               'Ends -āḥ → Nom.pl.m. or Nom.sg.f. → possible dvandva (pl.)')],
    [/iḥ$/,  L('Оканч. -iḥ → Nom.sg.m. (i-основа) → скорее всего существительное',
               'Ends -iḥ → Nom.sg.m. (i-stem) → likely noun')],
  ];
  for (var j=0; j<endings.length; j++) {
    if (endings[j][0].test(w)) { hints.push(endings[j][1]); break; }
  }

  // Compound splitting: known splits for Samāsa examples, else MW database heuristic
  var knownSplit = KNOWN_SPLITS[w] || KNOWN_SPLITS[word.trim()];
  if (knownSplit) {
    var splitMsg = L('Разбиение сложного слова ', 'Compound split ');
    splitMsg += mwLink(word) + ': ';
    splitMsg += mwLink(knownSplit[0]) + ' + ' + mwLink(knownSplit[1]);
    hints.unshift(splitMsg);
  } else if (typeof ATTESTED_SPLITS !== 'undefined' && (ATTESTED_SPLITS[w] || ATTESTED_SPLITS[word.trim()])) {
    var attestedSplit = ATTESTED_SPLITS[w] || ATTESTED_SPLITS[word.trim()];
    var attestedMsg = L('Разбиение сложного слова ', 'Compound split ');
    attestedMsg += mwLink(word) + ': ';
    attestedMsg += mwLink(attestedSplit[0]) + ' + ' + mwLink(attestedSplit[1]);
    hints.unshift(attestedMsg);
  } else if (typeof splitCompound === 'function') {
    var splits = splitCompound(word);
    if (splits && splits.length > 0) {
      var best = splits[0];
      var splitMsg = L('Вероятное разбиение сложного слова ', 'Probable compound split ');
      splitMsg += mwLink(word) + ': ';
      splitMsg += mwLink(best.first) + ' + ' + mwLink(best.second);
      if (splits.length > 1) {
        var alt = splits[1];
        splitMsg += L(' или ', ' or ') + mwLink(alt.first) + ' + ' + mwLink(alt.second);
      }
      hints.unshift(splitMsg);
    }
  }

  // Attested slot-mates from MWderivations/DCS (scripts/leitan_mw_exchange.py,
  // inlined into this page by build_drumam.mjs): neighbours sharing one
  // member (a = same second member, b = same first member), shown as
  // examples only - they never become a suggestion.
  if (typeof MW_SLOT_MATES !== 'undefined') {
    var mates = MW_SLOT_MATES[word.trim()] || MW_SLOT_MATES[w]
      || MW_SLOT_MATES[w.replace(/\s*\[.*?\]\s*/, '').trim()];
    if (mates) {
      var fmtMates = function(list) {
        return list.slice(0, 4).map(function(m) { return mwLink(m[1]); }).join(', ');
      };
      if (mates.a && mates.a.length) {
        hints.push(L('Тот же второй член, другие первые (MW/DCS): ', 'Same second member, other first members (MW/DCS): ') + fmtMates(mates.a));
      }
      if (mates.b && mates.b.length) {
        hints.push(L('Тот же первый член, другие вторые (MW/DCS): ', 'Same first member, other second members (MW/DCS): ') + fmtMates(mates.b));
      }
    }
  }

  return hints;
}

// ── IAST → SLP1 conversion & MW dictionary link ─────────────────────────────
function iastToSlp1(s) {
  if (typeof window !== 'undefined' && window.sanskritUtil && typeof window.sanskritUtil.to_slp1 === 'function') {
    return window.sanskritUtil.to_slp1(s.toLowerCase());
  }
  var map = [
    // Multi-char first (order matters!)
    ['ai','E'],['au','O'],['kh','K'],['gh','G'],['ch','C'],['jh','J'],
    ['ṭh','W'],['ḍh','Q'],['th','T'],['dh','D'],['ph','P'],['bh','B'],
    // Single-char diacritics
    ['ā','A'],['ī','I'],['ū','U'],['ṛ','f'],['ṝ','F'],['ḷ','x'],['ḹ','X'],
    ['ṃ','M'],['ṁ','M'],['ḥ','H'],['ṅ','N'],['ñ','Y'],
    ['ṭ','w'],['ḍ','q'],['ṇ','R'],['ś','S'],['ṣ','z']
  ];
  var r = s.toLowerCase();
  for (var i = 0; i < map.length; i++) {
    r = r.split(map[i][0]).join(map[i][1]);
  }
  return r;
}

function mwLink(iastWord) {
  // Strip common case endings for MW lookup (MW indexes stems, not inflected forms)
  var stem = iastWord.replace(/[ḥṃ]$/, '').replace(/au$/, 'a').replace(/āḥ$/, 'ā').replace(/aḥ$/, 'a').replace(/am$/, 'a').replace(/iḥ$/, 'i').replace(/uḥ$/, 'u');
  var slp = iastToSlp1(stem);
  var url = 'https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=' + encodeURIComponent(slp);
  return '<a href="' + url + '" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" '
    + 'style="color:var(--accent2);text-decoration:none;border-bottom:1px dotted var(--accent2);font-weight:600"'
    + ' title="MW: ' + stem + ' (' + slp + ')">'
    + iastWord + '</a>';
}

function dcsLink(iastWord) {
  var stem = iastWord.replace(/[ḥṃ]$/, '').replace(/au$/, 'a').replace(/āḥ$/, 'ā').replace(/aḥ$/, 'a').replace(/am$/, 'a').replace(/iḥ$/, 'i').replace(/uḥ$/, 'u');
  var url = 'https://www.sanskrit-linguistics.org/dcs/index.php?contents=search&search=' + encodeURIComponent(stem);
  return '<a href="' + url + '" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" '
    + 'style="font-size:.72rem;color:#666;text-decoration:none;border-bottom:1px dotted #999;margin-left:4px" '
    + 'title="DCS corpus search: ' + stem + '">DCS</a>';
}

function iastToVelthuis(s) {
  var map = [
    ['ṭh','.th'],['ḍh','.dh'],
    ['ai','ai'],['au','au'],
    ['ā','aa'],['ī','ii'],['ū','uu'],
    ['ṛ','.r'],['ṝ','.R'],['ḷ','.l'],
    ['ṃ','.m'],['ṁ','.m'],['ḥ','.h'],
    ['ṅ','"n'],['ñ','~n'],
    ['ṭ','.t'],['ḍ','.d'],['ṇ','.n'],
    ['ś','"s'],['ṣ','.s'],
  ];
  var r = s;
  for (var i = 0; i < map.length; i++) {
    r = r.split(map[i][0]).join(map[i][1]);
  }
  return r;
}

function inriaLink(vigrahaText) {
  var velthuis = iastToVelthuis(vigrahaText);
  var url = 'https://sanskrit.inria.fr/cgi-bin/SKT/sktgraph2.cgi?lex=SH&st=t&us=f&font=roma&text='
    + encodeURIComponent(velthuis).replace(/%20/g,'+')
    + '&t=VH&topic=&mode=f&corpmode=&corpdir=&sentno=';
  return '<a href="' + url + '" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" '
    + 'style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" '
    + 'title="Sanskrit Heritage: ' + vigrahaText + '">' + vigrahaText + '</a>';
}



// Sort state
var sortOrder = 'desc';
// Result state tracking
var isResultState = false;
var lastAnalyzedWord = ''; // 'desc'=newest first, 'asc'=oldest first, 'alpha'=A-Z

// Generate short unique ID
function genId() {
  return Date.now().toString(36) + Math.random().toString(36).substr(2, 4);
}

// Lookup word in canonical DB (try exact + strip endings)
function iastNormalize(s) {
  // Normalize IAST: map diacritics to base letters, remove ḥ (visarga)
  return s.toLowerCase()
    .replace(/ṛ/g,'r').replace(/ḥ/g,'').replace(/ṃ/g,'m')
    .replace(/ś/g,'s').replace(/ṣ/g,'s').replace(/ñ/g,'n').replace(/ṅ/g,'n').replace(/ṇ/g,'n')
    .replace(/ṭ/g,'t').replace(/ḍ/g,'d')
    .replace(/ā/g,'a').replace(/ī/g,'i').replace(/ū/g,'u')
    .replace(/[^a-z]/g,'');
}

function lookupCanonical(word) {
  if (!word) return null;
  var w = word.trim().normalize('NFC').toLowerCase();

  // 1. Exact match
  if (Object.prototype.hasOwnProperty.call(CANONICAL_DB, w)) return CANONICAL_DB[w];

  // 2. Strip common case endings and retry exact
  var endings = [
    /[ḥṃ]$/, /am$/, /au$/, /āḥ$/, /iḥ$/, /uḥ$/, /āḥ$/, /ā$/, /aḥ$/, /iṃ$/, /im$/
  ];
  for (var i = 0; i < endings.length; i++) {
    var stem = w.replace(endings[i], '');
    if (stem && Object.prototype.hasOwnProperty.call(CANONICAL_DB, stem)) return CANONICAL_DB[stem];
    if (stem && CANONICAL_DB[stem+'ḥ']) return CANONICAL_DB[stem+'ḥ'];
    if (stem && CANONICAL_DB[stem+'aḥ']) return CANONICAL_DB[stem+'aḥ'];
  }

  // 3. Normalized fuzzy match (ignores diacritics)
  var wNorm = iastNormalize(w);
  if (wNorm.length < 3) return null;
  var keys = Object.keys(CANONICAL_DB);
  for (var k = 0; k < keys.length; k++) {
    if (iastNormalize(keys[k]) === wNorm) return CANONICAL_DB[keys[k]];
  }
  // 4. Fuzzy with endings stripped
  var wStem = w.replace(/[aeiouāīū]ḥ$|ḥ$|m$|ṃ$/,'');
  var wStemNorm = iastNormalize(wStem);
  if (wStemNorm.length >= 3) {
    for (var k = 0; k < keys.length; k++) {
      var kStemNorm = iastNormalize(keys[k].replace(/[aeiouāīū]ḥ$|ḥ$|m$|ṃ$/,''));
      if (kStemNorm === wStemNorm) return CANONICAL_DB[keys[k]];
    }
  }
  // 5. Consonant-skeleton match (handles vowel diacritic variants: kraṣṇa / kṛṣṇa)
  function consOnly(s) { return iastNormalize(s).replace(/[aeiou]/g,''); }
  var wCons = consOnly(w);
  if (wCons.length >= 3) {
    for (var k = 0; k < keys.length; k++) {
      if (consOnly(keys[k]) === wCons) return CANONICAL_DB[keys[k]];
    }
  }
  return null;
}

// ── NODES ─────────────────────────────────────────────────────────────────────
// Helper: get first member stem for dynamic case examples (a-stem assumed)

// Lexical reality of a candidate split's second member (folded vowel length,
// stem-final vowel drop) — splits are ranked by evidence on BOTH members, not
// by first-member length alone.
function secondMemberLexical(secondRaw) {
  var s = foldStem((secondRaw || '').toLowerCase().replace(/[ḥṃ]$/, ''));
  if (!s) return false;
  var last = s.charAt(s.length - 1);
  var tries = [s, last && 'aāiīūūḥṃ'.indexOf(last) >= 0 ? s.slice(0, -1) : s];
  // The split's second member usually carries a case inflection (artham, balaṃ,
  // balas): also try the form with the final m/ṃ/s/ḥ dropped, so inflected
  // members still meet their stem (artha) in FIRST_MEMBERS.
  if (/[ṃms]$/.test(s)) tries.push(s.slice(0, -1));
  if (/s$/.test(s)) tries.push(s.slice(0, -1) + 'ḥ');
  for (var i = 0; i < tries.length; i++) {
    var r = tries[i];
    if (FIRST_MEMBERS.has(r)) return true;
    if (typeof ATTESTED_SPLITS !== 'undefined' && (ATTESTED_SPLITS[r] || ATTESTED_SPLITS[r + 'ḥ'])) return true;
    if (typeof KNOWN_SPLITS !== 'undefined' && (KNOWN_SPLITS[r] || KNOWN_SPLITS[r + 'ḥ'])) return true;
    if (CANONICAL_DB[r] || CANONICAL_DB[r + 'ḥ']) return true;
  }
  return false;
}

function suggestCaseByUttarapada(word) {
  if (!word) return null;
  var sp = typeof splitCompound === 'function' ? splitCompound(word) : null;
  if (!sp || !sp.length) return null;
  var results = [];
  // Keys must match the keys of UTTARAPADA_MARKERS (Pāṇini case names).
  var caseNames = {
    dvitīyā: {ru:'dvitīyā (Acc.)', en:'dvitīyā (Acc.)', key:'r_tp_acc'},
    tṛtīyā:  {ru:'tṛtīyā (Inst.)', en:'tṛtīyā (Inst.)', key:'r_tp_inst'},
    caturthī:{ru:'caturthī (Dat.)', en:'caturthī (Dat.)', key:'r_tp_dat'},
    pañcamī: {ru:'pañcamī (Abl.)', en:'pañcamī (Abl.)', key:'r_tp_abl'},
    saptamī: {ru:'saptamī (Loc.)', en:'saptamī (Loc.)', key:'r_tp_loc'},
  };
  // Marker hints derive from the BEST split only. "Best" = first candidate
  // whose SECOND member has lexical evidence, tie-broken by longest first
  // member (H9109, W3.2 Axis-3 audit): iterating ALL candidates fired markers
  // off garbage splits (evamukta* via eva+mukta, svādurasā via svā+durasā),
  // while blind longest-first hijacks madartham into mada+rtham and loses the
  // genuine mad+artha split — both members must be lexically real.
  var best = null;
  for (var si = 0; si < sp.length; si++) {
    if (!secondMemberLexical(sp[si].second)) continue;
    best = sp[si]; break;
  }
  if (!best) best = sp[0]; // no fully-lexical candidate — fall back to longest
  var second = best.second.toLowerCase().replace(/[ḥṃ]$/, '');
  for (var c in UTTARAPADA_MARKERS) {
    if (!caseNames[c]) continue; // marker group without a display name — skip, never crash
    var words = UTTARAPADA_MARKERS[c];
    for (var i = 0; i < words.length; i++) {
      if (second === words[i] || second.startsWith(words[i])) {
        results.push({case_key: c, marker: words[i], info: caseNames[c], split: best});
        break;
      }
    }
  }
  // Deduplicate by case_key
  var seen = {};
  results = results.filter(function(r) { if (seen[r.case_key]) return false; seen[r.case_key] = true; return true; });
  return results.length ? results : null;
}

function _caseStem() {
  if (typeof splitCompound === 'function' && currentWord) {
    var sp = splitCompound(currentWord);
    if (sp && sp[0] && sp[0].first.length >= 3) return sp[0].first;
  }
  return 'kṛṣṇa';
}

var NODES = {
  start:{
    q:function(){return L('Первый компонент (<em>pūrvapada</em>) — неизменяемое слово (<em>avyaya</em>)?',
                          'Is the first member (<em>pūrvapada</em>) an indeclinable (<em>avyaya</em>)?')},
    hint:function(){
      var p = detectPrefix(currentWord);
      var detected = p
        ? L('Обнаружен префикс <strong>' + p.label + '</strong>'
              + (p.note ? ' (' + p.note + ')' : '') + '.',
            'Detected prefix <strong>' + p.label + '</strong>'
              + (p.note ? ' (' + p.note + ')' : '') + '.')
        : L('Avyaya-слова: <em>upa-, adhi-, anu-, yathā-, prati-, su-,</em><br><em>dur-, nir-, iti-, ā-, ati-</em>. Итог = наречие → сильный сигнал.',
            'Avyaya words: <em>upa-, adhi-, anu-, yathā-, prati-, su-,</em><br><em>dur-, nir-, iti-, ā-, ati-</em>. Compound functions as adverb → strong signal.');
      return detected;
    },
    freq:[],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/6" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.6</a>','Лейтан §§1–3','Зализняк §191','Ruppel p.142','~2.4% корпуса'],
          en:['<a href="https://ashtadhyayi.com/sutraani/2/1/6" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.6</a>','Leitan §§1–3','Zaliznyak §191','Ruppel p.142','~2.4% corpus']},
    yes:'check_avyayi', no:'ask_dvandva', step:1, total:6
  },
  check_avyayi:{
    q:function(){return L('Итог стоит в acc.sg.nt. и используется как наречие?',
                          'Does the compound stand in acc.sg.nt. and function as an adverb?')},
    hint:function(){return L('Типично: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=upagaNga" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: upagaṅga">upagaṅgam</a></em>, <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=nirmakzika" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: nirmakṣika">nirmakṣikam</a></em>, <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=yaTASakti" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: yathāśakti">yathāśakti</a></em>. Всегда ср.р. вин.пад. ед.ч.<br>✅ <strong>Да → avyayībhāva</strong>. ❌ <strong>Нет → далее dvandva? bahuvrīhi? tatpuruṣa?</strong>',
                             'Typical: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=upagaNga" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: upagaṅga">upagaṅgam</a></em>, <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=nirmakzika" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: nirmakṣika">nirmakṣikam</a></em>, <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=yaTASakti" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: yathāśakti">yathāśakti</a></em>. Always acc.sg.nt.<br>✅ <strong>Yes → avyayībhāva</strong>. ❌ <strong>No → next: dvandva? bahuvrīhi? tatpuruṣa?</strong>')},
    freq:[['A1 F-score: 93.1%','fh'],['Отличается от prādi-tatpuruṣa!','fm']],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/6" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.6</a>','Лейтан §7','Ruppel p.142'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/6" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.6</a>','Leitan §7','Ruppel p.142']},
    yes:'r_avyayibhava', no:'ask_dvandva_2', step:2, total:6
  },
  ask_dvandva_2:{
    q:function(){return L(
      'Обе части — самостоятельные равноправные члены, сочиняемые (не отождествляемые) друг с другом?',
      'Are both members coordinated as independent equals — neither identified with nor predicated of the other?')},
    hint:function(){return L(
      'Dvandva: оба компонента — разные самостоятельные объекты (<em>X ca Y ca</em>).'
      + ' Если левая часть отождествляется с правой через <em>eva</em> → это rūpaka-karmadhāraya, НЕ dvandva.'
      + ' Если не dvandva и не avyayībhāva → tatpuruṣa с превербом.'
      + '<br>✅ <strong>Да → dvandva</strong> (далее: samāhāra = собирательное, sg.nt.; или itaretara = перечисление, du./pl.). ❌ <strong>Нет → bahuvrīhi или tatpuruṣa</strong>.',
      'Dvandva: both members are independent objects (<em>X ca Y ca</em>).'
      + ' If the left member is identified with the right via <em>eva</em> → rūpaka-karmadhāraya, NOT dvandva.'
      + ' If not dvandva and not avyayībhāva → tatpuruṣa with preverb.'
      + '<br>✅ <strong>Yes → dvandva</strong> (next: samāhāra = collective, sg.nt.; or itaretara = enumeration, du./pl.). ❌ <strong>No → bahuvrīhi or tatpuruṣa</strong>.')},
    freq:[['prādi-tatpuruṣa: avyaya модифицирует правую часть','fm']],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/1/4/58" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 1.4.58</a>','Лейтан §4.1.9'],en:['<a href="https://ashtadhyayi.com/sutraani/1/4/58" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 1.4.58</a>','Leitan §4.1.9']},
    yes:'ask_dvandva_or_ubhaya', no:'ask_bv_role', step:3, total:6
  },
  ask_dvandva:{
    q:function(){return L(
      'Обе части — самостоятельные равноправные члены, <strong>сочиняемые</strong> (не отождествляемые, не приравниваемые)?',
      'Are both members <strong>coordinated</strong> as independent equals — neither identified with nor predicated of the other?')},
    hint:function(){return L(
      '<strong>Dvandva</strong> (<a href="https://ashtadhyayi.com/sutraani/2/2/29" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.2.29</a>): оба компонента существуют независимо и перечисляются рядом. Виграха: <em>X ca Y ca</em>.'
      + '<br>❌ <strong>Нет</strong>, если левая часть <em>отождествляется</em> с правой:'
      + '<br>  • rūpaka: <em>vidyā <strong>eva</strong> dhanam</em> — знание <em>есть</em> богатство (eva = именно, отождествление)'
      + '<br>  • karmadhāraya adj: <em>mahāṃś ca asau rājā</em> — [он же] великий и [он же] царь'
      + '<br>❌ <strong>Нет</strong>, если оба — прилагательные одного предмета (ubhayapada): <em>haritam ca tad aruṇaṃ ca</em>'
      + '<br>✅ <strong>Да → dvandva</strong> (далее: samāhāra = собирательное, sg.nt.; или itaretara = перечисление, du./pl.). ❌ <strong>Нет → bahuvrīhi или tatpuruṣa/karmadhāraya</strong>.',
      '<strong>Dvandva</strong> (<a href="https://ashtadhyayi.com/sutraani/2/2/29" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.2.29</a>): both members exist independently and are listed side by side. Vigraha: <em>X ca Y ca</em>.'
      + '<br>❌ <strong>No</strong> if the left member is <em>identified</em> with the right:'
      + '<br>  • rūpaka: <em>vidyā <strong>eva</strong> dhanam</em> — knowledge <em>is</em> wealth (eva = identification, equation)'
      + '<br>  • karmadhāraya adj: <em>mahāṃś ca asau rājā</em> — [the same one who is] great is [also] king'
      + '<br>❌ <strong>No</strong> if both are adjectives of one thing (ubhayapada): <em>haritam ca tad aruṇaṃ ca</em>'
      + '<br>✅ <strong>Yes → dvandva</strong> (next: samāhāra = collective, sg.nt.; or itaretara = enumeration, du./pl.). ❌ <strong>No → bahuvrīhi or tatpuruṣa/karmadhāraya</strong>.')},
        freq:[['D = 11.8% dataset','fm'],['Не путается с avyayībhāva','fh']],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/2/29" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.2.29</a>','Лейтан §6','Зализняк §192','Ruppel p.141'],
          en:['<a href="https://ashtadhyayi.com/sutraani/2/2/29" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.2.29</a>','Leitan §6','Zaliznyak §192','Ruppel p.141']},
    yes:'ask_dvandva_or_ubhaya', no:'ask_bv_role', step:2, total:6
  },
  ask_dvandva_or_ubhaya:{
    q:function(){return L(
      'Оба компонента — <strong>прилагательные</strong>, описывающие <strong>одну и ту же</strong> вещь?',
      'Are both members <strong>adjectives</strong> describing <strong>the same</strong> thing?')},
    hint:function(){return L(
      '<strong>Если да → viśeṣaṇobhayapada-karmadhāraya</strong>, а не dvandva. Формула: <em>X ca tad Y ca</em> (слово «tad» = «тот же самый»).'
      + ' Пример: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=SItozRa" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: śītoṣṇa">śītoṣṇam</a></em> (тёплый-холодный), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=haritAruRa" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: haritāruṇa">haritāruṇam</a></em> (зелёно-красный).'
      + '<br><strong>Если нет → dvandva</strong>: обе части — существительные или имена, обозначающие разные предметы/лица.',
      '<strong>If yes → viśeṣaṇobhayapada-karmadhāraya</strong>, NOT dvandva. Formula: <em>X ca tad Y ca</em> ("tad" = that same thing).'
      + ' Examples: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=SItozRa" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: śītoṣṇa">śītoṣṇam</a></em> (warm-cold), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=haritAruRa" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: haritāruṇa">haritāruṇam</a></em> (green-red).'
      + '<br><strong>If no → dvandva</strong>: both members are nouns or names denoting different entities.')},
    freq:[['viśeṣaṇobhayapada-km: оба = прилагательные','fm'],['dvandva: оба = существительные/имена','fm']],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/69" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.69</a> varṇo varṇena','Лейтан §4.2.4'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/69" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.69</a> varṇo varṇena','Leitan §4.2.4']},
    yes:'r_km_ubhaya', no:'ask_samahara', step:3, total:6
  },
  ask_samahara:{
    q:function(){return L('Итог — ед. число, средний род (собирательное значение)?',
                          'Does the compound stand in sg.nt. with collective meaning?')},
    hint:function(){return L('<em>Samāhāra</em>: части тела, войско → sg.nt. Пример: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=pARipAdamuKa" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: pāṇipādamukha">pāṇipādamukham</a></em>. <em>Itaretara</em>: du. или pl.',
                             '<em>Samāhāra</em>: body parts, army → sg.nt. Example: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=pARipAdamuKa" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: pāṇipādamukha">pāṇipādamukham</a></em>. <em>Itaretara</em>: du. or pl.')},
    freq:[['Samāhāra — редкий','fl'],['Itaretara = типичная dvandva','fh']],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/4/2" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.4.2</a>','Лейтан §§6.1–6.2','Зализняк §192'],
          en:['<a href="https://ashtadhyayi.com/sutraani/2/4/2" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.4.2</a>','Leitan §§6.1–6.2','Zaliznyak §192']},
    yes:'r_dv_samahara', no:'r_dv_itaretara', step:3, total:6
  },
  ask_bv_role:{
    q:function(){return L('Весь композит — прилагательное (род ≠ роду правого компонента)?',
                          'Does the compound function as an adjective (gender ≠ gender of final member)?')},
    hint:function(){return L('Критерий Ruppel (p.141): <em>mukha-</em> (ср.р.), но <em>aśvamukhāḥ narāḥ</em> (м.р.) → bahuvrīhi. Ср. «⁠длиннорукий⁠», «⁠barefoot⁠».<br>✅ <strong>Да → bahuvrīhi</strong> (далее: sa-/prādi-/обычный). ❌ <strong>Нет → karmadhāraya или tatpuruṣa</strong>.',
                             'Ruppel\'s key (p.141): <em>mukha-</em> (nt.), but <em>aśvamukhāḥ narāḥ</em> (m.) → bahuvrīhi. Cf. "barefoot".'
                             + '<br>✅ <strong>Yes → bahuvrīhi</strong> (next: sa-/prādi-/regular). ❌ <strong>No → karmadhāraya or tatpuruṣa</strong>.')},
    freq:[['B = 42.9% dataset','fm'],['Главный конфликт с T: 600+ общих компонентов','fl']],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/2/23" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.2.23–24</a>','Лейтан §5','Зализняк §194','Ruppel pp.139–141'],
          en:['<a href="https://ashtadhyayi.com/sutraani/2/2/23" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.2.23–24</a>','Leitan §5','Zaliznyak §194','Ruppel pp.139–141']},
    yes:'ask_bv_sub', no:'ask_same_case', step:3, total:6
  },
  ask_same_case:{
    q:function(){return L('При виграхе обе части — в одном падеже (номинатив)?',
                          'In the vigraha, do both members stand in the same case (nominative)?')},
    hint:function(){return L('<em>samānādhikaraṇa-tatpuruṣa</em> = karmadhāraya. Виграха: «⁠X ca asau Y ca⁠».<br>✅ <strong>Да → karmadhāraya</strong> (далее: выбор подтипа). ❌ <strong>Нет → tatpuruṣa</strong> (upapada/dvigu/prādi/aluk/vibhakti).',
                             '<em>samānādhikaraṇa-tatpuruṣa</em> = karmadhāraya. Vigraha: «⁠X ca asau Y ca⁠».<br>✅ <strong>Yes → karmadhāraya</strong> (next: select subtype). ❌ <strong>No → tatpuruṣa</strong> (upapada/dvigu/prādi/aluk/vibhakti).')},
    freq:[['K1 = 12.29% corpus (2nd most frequent)','fh'],['Pāṇini rules: F=46.5%','fm']],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/49" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.49–72</a>','Лейтан §4.2','Зализняк §193','Ruppel p.138'],
          en:['<a href="https://ashtadhyayi.com/sutraani/2/1/49" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.49–72</a>','Leitan §4.2','Zaliznyak §193','Ruppel p.138']},
    yes:'ask_km_type', no:'ask_tp_numeral', step:4, total:6
  },
  ask_tp_numeral:{
    q:function(){return L('Первая часть — числительное, а слово целиком обозначает совокупность или цену (dvigu)?',
                          'Is the first member a numeral and does the whole compound denote a collection or price (dvigu)?')},
    hint:function(){return L('<em>Samāhāra-dvigu</em> (напр. <em>trilokaḥ</em> = <em>trayāṇāṃ lokānāṃ samāhāraḥ</em>) в виграхе имеет генетив, поэтому попадает сюда. Если это не совокупность/цена → <strong>Нет</strong>.',
                             '<em>Samāhāra-dvigu</em> (e.g. <em>trilokaḥ</em> = <em>trayāṇāṃ lokānāṃ samāhāraḥ</em>) has a genitive vigraha, so it lands here. If not a collection/price → <strong>No</strong>.')},
    freq:[['Pāṇ. 2.1.51–52','fm']],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/51" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.51–52</a>','Лейтан §I.3'],
          en:['<a href="https://ashtadhyayi.com/sutraani/2/1/51" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.51–52</a>','Leitan §I.3']},
    yes:'r_km_dvigu', no:'ask_tp_special', step:5, total:6
  },
  ask_km_type:{
    q:function(){return L('Выберите подтип karmadhāraya:','Select the karmadhāraya subtype:')},
    hint:function(){return L('K1 = 12.29% — наиболее частый. <a href="https://ashtadhyayi.com/sutraani/2/1/49" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.49–72</a>.',
                             'K1 = 12.29% — most frequent. <a href="https://ashtadhyayi.com/sutraani/2/1/49" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.49–72</a>.')},
    freq:[['K1 = 12.29% ★','fh'],['Метафора (rūpaka) часта в kāvya','fm']],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/51" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.51–69</a>','Лейтан §§4.2.1–4.2.8'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/51" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.51–69</a>','Leitan §§4.2.1–4.2.8']},
    options:[
      {label:function(){return L('Прилаг. + сущ. (X описывает Y) ★ 12.29%','Adj. + noun (X describes Y) ★ 12.29%')}, next:'r_km_adj'},
      {label:function(){return L('Сущ. + сущ. в аппозиции','Noun + noun in apposition')}, next:'r_km_appos'},
      {label:function(){return L('Сравнение (iva) — upamāna','Comparison (iva) — upamāna')}, next:'r_km_upamana'},
      {label:function(){return L('Метафора (eva) — rūpaka','Metaphor (eva) — rūpaka')}, next:'r_km_rupaka'},
      {label:function(){return L('Оба прилагательных (X и Y) — viśeṣaṇobhayapada','Both adj. (X and Y) — viśeṣaṇobhayapada')}, next:'r_km_ubhaya'},
      {label:function(){return L('Предположение (iti) — sambhāvanā','Supposition (iti) — sambhāvanā')}, next:'r_km_sambhavana'},
      {label:function(){return L('С выпавшим средним элементом — madhyamapadalopi','Elided middle element — madhyamapadalopi')}, next:'r_km_madhyama'},
      {label:function(){return L('Числительное в первой части (совокупность/цена) — dvigu','Numeral first member (collection/price) — dvigu')}, next:'r_km_dvigu'},
    ],
    step:5, total:6
  },

  ask_tp_special:{
    q:function(){return L(
      'Правая часть — первичное отглагольное образование (kṛdanta: √gam→gāmin, √kṛ→kāra, √jan→ja…), смысл которого раскрывается только вместе с левой частью?',
      'Is the right member a primary verbal noun (kṛdanta: √gam→gāmin, √kṛ→kāra, √jan→ja…) whose meaning completes only with the left member?')},
    hint:function(){return L(
      'Сигнал: правая часть образована от корня глагола (+kṛt-суффикс), а левая — его обязательное дополнение. Примеры: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=kumBakAra" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: kumbhakāra">kumbha-kāra</a></em> (делающий горшки), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=manuja" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: manuja">manu-ja</a></em> (рождённый от Ману), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=nagaragAmin" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: nagaragāmin">nagara-gāmin</a></em> (идущий в город). В т.ч. причастия прош. вр. (p.p.p.): <em>kṛṣṇa-<strong>śrita</strong></em> (√śri → śrita, «прибегнувший к Кришне»), <em>hari-<strong>trāta</strong></em> (√trā → trāta, «спасённый Хари»).<br><span style="font-size:.74rem;color:#666">⚙ kṛdanta (कृदन्त) — слова от глагольных корней (dhātu) + kṛt-суффикс. Превращают глагол в сущ., прил. или avyaya.</span><br>✅ <strong>Да → upapada-tatpuruṣa</strong>. ❌ <strong>Нет → dvigu? prādi? aluk? vibhakti?</strong>',
      'Signal: right member derived from verbal root (+kṛt suffix), left is its required complement. Examples: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=kumBakAra" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: kumbhakāra">kumbha-kāra</a></em> (pot-maker), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=manuja" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: manuja">manu-ja</a></em> (born of Manu), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=nagaragAmin" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: nagaragāmin">nagara-gāmin</a></em> (city-goer). Incl. past participles (p.p.p.): <em>kṛṣṇa-<strong>śrita</strong></em> (√śri → śrita, "one who resorted to Kṛṣṇa"), <em>hari-<strong>trāta</strong></em> (√trā → trāta, "saved by Hari").<br><span style="font-size:.74rem;color:#666">⚙ kṛdanta (कृदन्त) — words from verbal roots (dhātu) + kṛt suffix. Converts verbs into nouns, adjectives or avyaya.</span><br>✅ <strong>Yes → upapada-tatpuruṣa</strong>. ❌ <strong>No → dvigu? prādi? aluk? vibhakti?</strong>')},
    freq:[['upapada-tp: ~4.3% корпуса','fm']],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/2/19" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.2.19</a>','Лейтан §4.1.11'],en:['<a href="https://ashtadhyayi.com/sutraani/2/2/19" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.2.19</a>','Leitan §4.1.11']},
    yes:'r_tp_upapada', no:'ask_tp_prefix', step:5, total:6
  },
  ask_tp_prefix:{
    q:function(){return L(
      'Первая часть — это превербальный префикс (prādi: pra-, parā-, apa-, sam-, anu-; или gati: vi-, ut-, nis-…)?',
      'Is the first member a preverb/prefix (prādi: pra-, parā-, apa-, sam-, anu-; or gati: vi-, ut-, nis-…)?')},
    hint:function(){return L(
      'Prādi (<a href="https://ashtadhyayi.com/sutraani/1/4/58" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 1.4.58</a>): pra-, parā-, apa-, sam-, anu-, ava-, nis-, dur-, vi-, pari-, abhi-, prati-… Если результат = наречие → шаг 1 был Да (avyayībhāva). Если нет → prādi/gati-tatpuruṣa. Примеры: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=pravAta" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: pravāta">pravātaḥ</a></em> (сильный ветер), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=vijYAna" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: vijñāna">vijñānam</a></em> (особое знание), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=prapitAmaha" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: prapitāmaha">prapitāmahaḥ</a></em> (прадед).',
      'Prādi (<a href="https://ashtadhyayi.com/sutraani/1/4/58" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 1.4.58</a>): pra-, parā-, apa-, sam-, anu-, ava-, nis-, dur-, vi-, pari-, abhi-, prati-… If result = adverb → step 1 should have been Yes (avyayībhāva). If noun → prādi/gati-tatpuruṣa. Examples: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=pravAta" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: pravāta">pravātaḥ</a></em> (strong wind), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=vijYAna" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: vijñāna">vijñānam</a></em> (special knowledge), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=prapitAmaha" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: prapitāmaha">prapitāmahaḥ</a></em> (great-grandfather).')},
    freq:[['prādi-tp: преверб модифицирует uttarapada','fm']],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/1/4/58" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 1.4.58–79</a>','Лейтан §§4.1.9–4.1.10'],en:['<a href="https://ashtadhyayi.com/sutraani/1/4/58" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 1.4.58–79</a>','Leitan §§4.1.9–4.1.10']},
    yes:'r_tp_pradi', no:'ask_tp_aluk', step:5, total:6
  },
  ask_tp_aluk:{
    q:function(){return L(
      'Первая часть сохраняет падежное окончание внутри композита (<em>aluk-samāsa</em>)?',
      'Does the first member retain its case ending inside the compound (<em>aluk-samāsa</em>)?')},
    hint:function(){return L(
      'В обычной самасе первая часть теряет окончание. В aluk-samāsa оно сохраняется: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=yuDizWira" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: yudhiṣṭhira">yudhi-ṣṭhiraḥ</a></em> (yudhi = loc. sg. «⁠в битве⁠»), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=divija" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: divija">divi-jaḥ</a></em> (divi = loc. sg. «⁠на небе⁠»), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=grAmevAsI" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: grāmevāsī">grāme-vāsī</a></em> (grāme = loc. sg. «⁠в деревне⁠»).',
      'Normally first members lose case endings. In aluk-samāsa the ending is preserved: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=yuDizWira" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: yudhiṣṭhira">yudhi-ṣṭhiraḥ</a></em> (yudhi = loc. sg. "in battle"), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=divija" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: divija">divi-jaḥ</a></em> (divi = loc. "in heaven"), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=grAmevAsI" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: grāmevāsī">grāme-vāsī</a></em> (grāme = loc.).')},
    freq:[['Aluk-samāsa — редок','fl'],['Главный признак: видимое падежное окончание слева','fh']],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/6/3/1" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 6.3.1</a>','Лейтан §aluk'],en:['<a href="https://ashtadhyayi.com/sutraani/6/3/1" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 6.3.1</a>','Leitan §aluk']},
    yes:'r_tp_aluk', no:'ask_tp_case', step:6, total:6
  },
  ask_bv_sub:{
    q:function(){return L(
      'Первая часть — sa- (= «⁠совместно с⁠»), или прикладной префикс из группы prādi?',
      'Is the first member sa- (= "together with"), or a prādi preposition?')},
    hint:function(){return L(
      '<em>saha-bahuvrīhi</em>: sa- + X = «⁠пребывающий вместе с X⁠». Пр.: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=saputra" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: saputra">saputraḥ</a></em> (вместе с сыном), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=sakfzRa" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: sakṛṣṇa">sakṛṣṇaḥ</a></em> (вместе с Кришной). <em>prādi-bahuvrīhi</em>: превербальный префикс + компонент. Пр.: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=prAYjali" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: prāñjali">prāñjaliḥ</a></em>, <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=praparRa" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: praparṇa">praparṇaḥ</a></em>. Если нет — обычный bahuvrīhi.',
      '<em>saha-bahuvrīhi</em>: sa- + X = "one who is together with X". Cf. <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=saputra" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: saputra">saputraḥ</a></em> (with his son), <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=sakfzRa" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: sakṛṣṇa">sakṛṣṇaḥ</a></em> (with Kṛṣṇa). <em>prādi-bahuvrīhi</em>: preverb + component. Cf. <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=prAYjali" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: prāñjali">prāñjaliḥ</a></em>, <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=praparRa" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: praparṇa">praparṇaḥ</a></em>.')},
    freq:[['saha-bv + prādi-bv — редкие подтипы','fm']],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/2/24" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.2.24</a>','Лейтан §5.1.3–5.1.4'],en:['<a href="https://ashtadhyayi.com/sutraani/2/2/24" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.2.24</a>','Leitan §5.1.3–5.1.4']},
    options:[
      {label:function(){return L('sa- (saha-bahuvrīhi): «⁠пребывающий вместе с X⁠»','sa- (saha-bahuvrīhi): "one together with X"')}, next:'r_bv_saha'},
      {label:function(){return L('Прикладной префикс (prādi-bahuvrīhi)','Prādi prefix (prādi-bahuvrīhi)')}, next:'r_bv_pradi'},
      {label:function(){return L('Обычный bahuvrīhi (без sa- и prādi)','Regular bahuvrīhi (no sa- or prādi)')}, next:'r_bahuvrishi'},
    ],
    step:4, total:6
  },
  ask_tp_case:{
    q:function(){return L('Какой падеж принимает левая часть при виграхе?',
                          'What case does the first member take in the vigraha?')},
    hint:function(){return L('<strong>Генетив (ṣaṣṭhī) = 40.56% — НАИБОЛЕЕ ЧАСТЫЙ!</strong> Tṛtīyā/saptamī < 2% — правила не работают без семантики (F &lt; 5%).',
                             '<strong>Genitive (ṣaṣṭhī) = 40.56% — MOST FREQUENT!</strong> Tṛtīyā/saptamī < 2% — rules fail without semantics (F &lt; 5%).')},
    freq:[['T6 ṣaṣṭhī = 40.56% ★★','fh'],['T3 tṛtīyā: F=5%','fl'],['Tn nañ: F=99%','fh']],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/24" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.24–48</a>; 2.2.6–22','Лейтан §§4.1.1–4.1.13','Зализняк §193','Ruppel p.139'],
          en:['<a href="https://ashtadhyayi.com/sutraani/2/1/24" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.24–48</a>; 2.2.6–22','Leitan §§4.1.1–4.1.13','Zaliznyak §193','Ruppel p.139']},
    options:[
      {label:function(){var s=_caseStem();return L('ṣaṣṭhī-tp · Генетив ('+s+'<strong>sya</strong> / '+s.replace(/a$/,'ā')+'n<strong>ām</strong>) ★ 40.56%','ṣaṣṭhī-tp · Genitive ('+s+'<strong>sya</strong> / '+s.replace(/a$/,'ā')+'n<strong>ām</strong>) ★ 40.56%')}, next:'r_tp_gen'},
      {label:function(){var s=_caseStem();return L('dvitīyā-tp · Аккузатив ('+s+'<strong>m</strong>) <span style="float:right;font-size:.72rem;color:#888">ktānta (p.p.p.) справа</span>','dvitīyā-tp · Accusative ('+s+'<strong>m</strong>) <span style="float:right;font-size:.72rem;color:#888">ktānta (p.p.p.) on right</span>')}, next:'r_tp_acc'},
      {label:function(){var s=_caseStem();return L('tṛtīyā-tp · Инструменталис ('+s.replace(/a$/,'')+'<strong>ena</strong>)','tṛtīyā-tp · Instrumental ('+s.replace(/a$/,'')+'<strong>ena</strong>)')}, next:'r_tp_inst'},
      {label:function(){var s=_caseStem();return L('caturthī-tp · Датив ('+s.replace(/a$/,'')+'<strong>āya</strong>) <span style="float:right;font-size:.72rem;color:#888">artha/hita/bali ★ F=87%</span>','caturthī-tp · Dative ('+s.replace(/a$/,'')+'<strong>āya</strong>) <span style="float:right;font-size:.72rem;color:#888">artha/hita/bali ★ F=87%</span>')}, next:'r_tp_dat'},
      {label:function(){var s=_caseStem();return L('pañcamī-tp · Аблатив ('+s.replace(/a$/,'')+'<strong>āt</strong>) <span style="float:right;font-size:.72rem;color:#888">bhaya/mukta</span>','pañcamī-tp · Ablative ('+s.replace(/a$/,'')+'<strong>āt</strong>) <span style="float:right;font-size:.72rem;color:#888">bhaya/mukta</span>')}, next:'r_tp_abl'},
      {label:function(){var s=_caseStem();return L('saptamī-tp · Локатив ('+s.replace(/a$/,'')+'<strong>e</strong> / '+s.replace(/a$/,'')+'<strong>eṣu</strong>) <span style="float:right;font-size:.72rem;color:#888">kuśala/nipuṇa</span>','saptamī-tp · Locative ('+s.replace(/a$/,'')+'<strong>e</strong> / '+s.replace(/a$/,'')+'<strong>eṣu</strong>) <span style="float:right;font-size:.72rem;color:#888">kuśala/nipuṇa</span>')}, next:'r_tp_loc'},
      {label:function(){return L('nañ-tp · Отрицание a-/an- ★★ F=99%','nañ-tp · Negation a-/an- ★★ F=99%')}, next:'r_tp_nan'},
    ],
    step:6, total:6
  }
};


// Remaining answers (including this one). The topology is a DAG; a shared
// node need not have a single step number. Keep this marker for extract_rules.py.
var REMAINING = {};

function nextTargets(nodeId, word) {
  var node = NODES[nodeId];
  if (!node.options) return [node.yes, node.no];
  return node.options.filter(function(opt) {
    return !word || getFormalStatus(opt.next, word).status !== 'impossible';
  }).map(function(opt) { return opt.next; });
}

function remainingSteps(nodeId) {
  if (nodeId.startsWith('r_')) return {min:0, max:0};
  if (!REMAINING[nodeId]) {
    var tails = nextTargets(nodeId).map(remainingSteps);
    REMAINING[nodeId] = {
      min: 1 + Math.min.apply(null, tails.map(function(t) { return t.min; })),
      max: 1 + Math.max.apply(null, tails.map(function(t) { return t.max; }))
    };
  }
  return REMAINING[nodeId];
}
Object.keys(NODES).forEach(remainingSteps);

function answerCount(steps) {
  return steps.filter(function(s) { return !s.jump; }).length;
}

function getStepLabel(nodeId, stepNum) {
  var r = REMAINING[nodeId];
  var base = L('Шаг','Step') + ' ' + stepNum;
  if (!r) return base;
  if (r.min === 1 && r.max === 1) {
    return base + ' <span style="font-size:.67rem;color:#2d6a4f;font-style:normal;margin-left:4px">('
      + L('последний','final') + ')</span>';
  }
  if (r.min === r.max) {
    return base + ' <span style="font-size:.67rem;color:#888;font-style:normal;margin-left:4px">('
      + r.min + ' ' + L('шага','steps') + ')</span>';
  }
  // Show range only when it narrows to ≤3 options remaining
  if (r.max <= 3) {
    return base + ' <span style="font-size:.67rem;color:#888;font-style:normal;margin-left:4px">('
      + L('осталось','left') + ' ' + r.min + (r.min !== r.max ? '–' + r.max : '') + ')</span>';
  }
  return base;
}

// ── RESULTS ───────────────────────────────────────────────────────────────────
var RESULTS = {
  r_avyayibhava:{theme:'theme-av',
    type:function(){return 'AVYAYĪBHĀVA'},
    alt:function(){return L('indeclinable compound · левая часть главная','indeclinable compound · first member is head')},
    pat:'pūrvapadārthapradhānaḥ',
    def:function(){return L('Первая часть (avyaya) — смысловой центр. Итог — наречие (acc.sg.nt.). В MW: «⁠indecl.⁠».',
                            'The first member (avyaya) is the semantic head. The result is an adverb (acc.sg.nt.). Marked «⁠indecl.⁠» in MW.')},
    formula:function(){return 'avyaya + X → acc.sg.nt.'},
    freq:function(){return L('~2.4% датасета; F правил = 93.1%','~2.4% dataset; rule F = 93.1%')},
    fdiff:'fh',
    examples:[
      {iast:'upagaṅgam',comp:function(){return L('upa (рядом) + gaṅgā','upa (near) + gaṅgā')},v:'gaṅgāyāḥ samīpam',t:function(){return L('близ Ганги','near the Ganges')},src:'§7.2'},
      {iast:'nirmakṣikam',comp:function(){return L('nir (без) + makṣikā (муха)','nir (without) + makṣikā (fly)')},v:'makṣikāṇām abhāvaḥ',t:function(){return L('безмушно','fly-free')},src:'§7.5'},
      {iast:'yathāśakti',comp:function(){return L('yathā (согласно) + śakti (сила)','yathā (according to) + śakti (strength)')},v:'śaktim anatikramya',t:function(){return L('по силам','according to ability')},src:'§7.10'},
    ],
    pairs:[{with:'prādi-tatpuruṣa',note:function(){return L('<em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=ativana" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: ativana">ativanam</a></em>: avyayībhāva = «⁠vanasya atyayaḥ⁠» / tatpuruṣa = «⁠vanam atikrāntaḥ⁠».',
                                                            '<em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=ativana" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: ativana">ativanam</a></em>: avyayībhāva = «⁠vanasya atyayaḥ⁠» / tatpuruṣa = «⁠vanam atikrāntaḥ⁠».')}}],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/6" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.6</a>','Лейтан §§7.1–7.11','Ruppel p.142'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/6" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.6</a>','Leitan §§7.1–7.11','Ruppel p.142']}},

  r_dv_itaretara:{theme:'theme-dv',
    type:function(){return 'DVANDVA — itaretara'},
    alt:function(){return L('coordinative compound · du./pl.','coordinative compound · du./pl.')},
    pat:'ubhayapadārthapradhānaḥ',
    def:function(){return L('Обе части равноправны. Форма: du. (2) или pl. (3+). Ср. «⁠хлеб-соль⁠» (Зализняк §192), «⁠bitter-sweet⁠» (Ruppel).',
                            'Both members coordinate. Form: du. (2) or pl. (3+). Cf. "bitter-sweet" (Ruppel), "хлеб-соль" (Zaliznyak §192).')},
    formula:function(){return 'X ca Y ca → X-Y (du./pl.)'},
    freq:function(){return 'D = 11.8% dataset'},
    fdiff:'fm',
    examples:[
      {iast:'rāmakṛṣṇau',comp:function(){return L('rāma + kṛṣṇa (два имени)','rāma + kṛṣṇa (two names)')},v:'rāmaś ca kṛṣṇaś ca',t:function(){return L('Рама и Кришна (du.)','Rāma and Kṛṣṇa (du.)')},src:'§6.1.1'},
      {iast:'sūryacandrou',comp:function(){return L('sūrya (солнце) + candra (луна)','sūrya (sun) + candra (moon)')},v:'sūryaś ca candraś ca',t:function(){return L('Солнце и Луна (Зализняк §192)','sun and moon (Zaliznyak §192)')},src:'Zal.§192'},
    ],
    pairs:[],refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/2/29" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.2.29</a>','Лейтан §6.1','Зализняк §192','Ruppel p.141'],en:['<a href="https://ashtadhyayi.com/sutraani/2/2/29" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.2.29</a>','Leitan §6.1','Zaliznyak §192','Ruppel p.141']}},

  r_dv_samahara:{theme:'theme-dv',
    type:function(){return 'DVANDVA — samāhāra'},
    alt:function(){return L('collective · sg.nt.','collective · sg.nt.')},
    pat:'ubhayapadārthapradhānaḥ (samāhāre)',
    def:function(){return L('Элементы — смысловая общность (части тела, войско). Форма: sg.nt.','Members form a semantic unity (body parts, army). Form: sg.nt.')},
    formula:function(){return 'X ca Y ca → X-Y-m sg.nt.'},
    freq:function(){return L('Редкий подтип dvandva','Rare dvandva subtype')},
    fdiff:'fh',
    examples:[
      {iast:'pāṇipādamukham',comp:function(){return L('pāṇi (рука) + pāda (нога) + mukha (лицо)','pāṇi (hand) + pāda (foot) + mukha (face)')},v:'pāṇī ca pādau ca mukhaṃ ca',t:function(){return L('руки, ноги и лицо (sg.nt.)','hands, feet and face (sg.nt.)')},src:'§6.2.2'},
    ],
    pairs:[],refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/4/2" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.4.2</a>','Лейтан §6.2','Зализняк §192'],en:['<a href="https://ashtadhyayi.com/sutraani/2/4/2" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.4.2</a>','Leitan §6.2','Zaliznyak §192']}},


  r_tp_upapada:{theme:'theme-tp',
    type:function(){return 'TATPURUṢA — upapada'},
    alt:function(){return L('kṛdanta в правой части + upapada слева','kṛdanta right + upapada left')},
    pat:'uttarapadārthapradhānaḥ (upapadamatiṅ)',
    def:function(){return L(
      'Правая часть — первичное отглагольное образование (kṛdanta), левая — необходимое дополнение (upapada). Виграха строится с iti: «⁠X karoti iti⁠». Нельзя понять из компонентов без контекста.',
      'Right member is a kṛdanta (verbal noun); left is the required upapada. Vigraha uses iti: «⁠X karoti iti⁠». Cannot be understood from components alone.')},
    formula:function(){return 'X [√verb]-kṛt iti → «⁠one who [verbs] X⁠»'},
    freq:function(){return 'upapada-tp: ~4.3% corpus (U-tag); <a href="https://ashtadhyayi.com/sutraani/2/2/19" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.2.19</a>'},
    fdiff:'fm',
    examples:[
      {iast:'kumbhakāraḥ',comp:function(){return L('kumbha (горшок) + kāra (√kṛ, делающий)','kumbha (pot) + kāra (√kṛ, maker)')},
       v:'kuṃbhaṃ karoti iti kumbhakāraḥ',t:function(){return L('горшечник: тот, кто делает горшки','potter: one who makes pots')},src:'§4.1.11'},
      {iast:'manujaḥ',comp:function(){return L('manu (первочеловек Ману) + ja (√jan, рождённый)','manu (Manu, progenitor) + ja (√jan, born)')},
       v:'manoḥ jātaḥ iti manujaḥ',t:function(){return L('рождённый от Ману = человек','born of Manu = human being')},src:'§4.1.11'},
      {iast:'nagaragāmī',comp:function(){return L('nagara (город) + gāmin (√gam, идущий)','nagara (city) + gāmin (√gam, going)')},
       v:'nagaraṃ gacchati iti nagaragāmī',t:function(){return L('идущий в город','one who goes to the city')},src:'§4.1.11'},
    ],
    pairs:[],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/2/19" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.2.19</a>','Лейтан §4.1.11'],en:['<a href="https://ashtadhyayi.com/sutraani/2/2/19" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.2.19</a>','Leitan §4.1.11']}},

  r_tp_pradi:{theme:'theme-tp',
    type:function(){return 'TATPURUṢA — prādi / gati'},
    alt:function(){return L('превербальный префикс + основа','preposition/prefix + noun stem')},
    pat:'uttarapadārthapradhānaḥ',
    def:function(){return L(
      'Первая часть — превербальный префикс из группы prādi (<a href="https://ashtadhyayi.com/sutraani/1/4/58" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 1.4.58</a>: pra-, parā-, apa-, sam-, anu-…) или gati (vi-, ut-…). Виграха: prefix заменяется описательным прилагательным или наречием.',
      'First member is a prādi preposition (<a href="https://ashtadhyayi.com/sutraani/1/4/58" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 1.4.58</a>: pra-, parā-, apa-, sam-, anu-…) or gati prefix (vi-, ut-…). Vigraha: prefix replaced by descriptive adjective or adverb.')},
    formula:function(){return 'pra-/vi-/sam- + X → «⁠intensified/directed X⁠»'},
    freq:function(){return L('prādi-tp: преверб модифицирует uttarapada','prādi-tp: preverb modifies uttarapada')},
    fdiff:'fm',
    examples:[
      {iast:'pravātaḥ',comp:function(){return L('pra- (интенсив) + vāta (ветер)','pra- (intensive) + vāta (wind)')},
       v:'prakṛṣṭaḥ vātaḥ',t:function(){return L('сильный ветер','strong wind')},src:'§4.1.9 (Leitan)'},
      {iast:'vijñānam',comp:function(){return L('vi- (особый, специфический) + jñāna (знание)','vi- (specific, special) + jñāna (knowledge)')},
       v:'viśiṣṭaṃ jñānam',t:function(){return L('особое/специфическое знание','special/specific knowledge')},src:'§4.1.10'},
      {iast:'prapitāmahaḥ',comp:function(){return L('pra- (предшествующий) + pitāmaha (дед)','pra- (preceding) + pitāmaha (grandfather)')},
       v:'pragataḥ pitāmahaḥ',t:function(){return L('предшествующий дед = прадед','preceding grandfather = great-grandfather')},src:'§4.1.9'},
    ],
    pairs:[{with:'avyayībhāva',note:function(){return L(
      'Оба: avyaya в первой части. Если результат = наречие (acc.sg.nt.) → avyayībhāva. Если существительное/прилагательное → prādi-tatpuruṣa.',
      'Both have avyaya first. If result = adverb (acc.sg.nt.) → avyayībhāva. If noun/adjective → prādi-tatpuruṣa.')}}],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/1/4/58" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 1.4.58</a>; 1.4.60–79','Лейтан §§4.1.9–4.1.10'],en:['<a href="https://ashtadhyayi.com/sutraani/1/4/58" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 1.4.58</a>; 1.4.60–79','Leitan §§4.1.9–4.1.10']}},

  r_tp_aluk:{theme:'theme-tp',
    type:function(){return 'TATPURUṢA — aluk-samāsa'},
    alt:function(){return L('сохранившееся падежное окончание слева','preserved case ending in first member')},
    pat:'uttarapadārthapradhānaḥ (a-luk = no-deletion)',
    def:function(){return L(
      'В обычной самасе левая часть теряет падежное окончание. Aluk-samāsa — исключение: окончание сохраняется (aluk = «⁠без элизии⁠»). Нередко локативная связь.',
      'Normally the case ending of the first member is deleted (luk). In aluk-samāsa the ending is preserved (a-luk = "no deletion"). Often locative relation.')},
    formula:function(){return 'X[case] + Y → «⁠Y in/at/of X⁠» (ending preserved)'},
    freq:function(){return L('Редко; <a href="https://ashtadhyayi.com/sutraani/6/3/1" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 6.3.1</a> и далее','Rare; <a href="https://ashtadhyayi.com/sutraani/6/3/1" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 6.3.1</a> and seq.')},
    fdiff:'fl',
    examples:[
      {iast:'yudhiṣṭhiraḥ',comp:function(){return L('yudhi (loc. «⁠в битве⁠») + sthira (стойкий)','yudhi (loc. "in battle") + sthira (steady)')},
       v:'yudhi sthiraḥ',t:function(){return L('стойкий в битве — Юдхиштхира','steady in battle — Yudhiṣṭhira')},src:'§aluk (Leitan)'},
      {iast:'divijaḥ',comp:function(){return L('divi (loc. «⁠на небе⁠») + ja (√jan, рождённый)','divi (loc. "in heaven") + ja (√jan, born)')},
       v:'divi jātaḥ',t:function(){return L('рождённый на небе','born in heaven')},src:'§aluk (Leitan)'},
    ],
    pairs:[],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/6/3/1" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 6.3.1</a>','Лейтан §aluk'],en:['<a href="https://ashtadhyayi.com/sutraani/6/3/1" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 6.3.1</a>','Leitan §aluk']}},

  r_km_dvigu:{theme:'theme-km',
    type:function(){return 'KARMADHĀRAYA — dvigu'},
    alt:function(){return L('числительное в первой части · подтип karmadhāraya','numeral first member · karmadhāraya subtype')},
    pat:'samānādhikaraṇa-tatpuruṣaḥ (dvigu)',
    def:function(){return L(
      'Первая часть — числительное (<a href="https://ashtadhyayi.com/sutraani/2/1/52" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.52</a>: saṃkhyāpūrvo dviguḥ). Результат обозначает совокупность (samāhāra) или имеет значение таддхиты. Ср. «⁠семиглавый⁠», «⁠двурогий⁠».',
      'First member is a numeral (<a href="https://ashtadhyayi.com/sutraani/2/1/52" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.52</a>: saṃkhyāpūrvo dviguḥ). Denotes a collection (samāhāra) or has taddhita meaning. Cf. "seven-headed", "two-horned".')},
    formula:function(){return 'numeral + X → «⁠collection/set of X⁠»'},
    freq:function(){return L('Особый подтип karmadhāraya; <a href="https://ashtadhyayi.com/sutraani/2/1/52" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.52</a>','Special karmadhāraya subtype; <a href="https://ashtadhyayi.com/sutraani/2/1/52" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.52</a>')},
    fdiff:'fm',
    examples:[
      {iast:'trilokaḥ',comp:function(){return L('tri (три) + loka (мир)','tri (three) + loka (world)')},
       v:'trayāṇāṃ lokānāṃ samāhāraḥ',t:function(){return L('три мира (совокупность)','the three worlds (collection)')},src:'§I.3 (Leitan)'},
      {iast:'saptarṣayaḥ',comp:function(){return L('sapta (семь) + ṛṣi (провидец)','sapta (seven) + ṛṣi (sage)')},
       v:'saptānāṃ ṛṣīṇāṃ samāhāraḥ',t:function(){return L('семь провидцев','seven sages')},src:'§I.3 (Leitan)'},
    ],
    pairs:[{with:'dvandva-samāhāra',note:function(){return L(
      'Оба = sg.nt. Dvandva: X ca Y ca (равноправие). Dvigu: числительное + существительное (иерархия).',
      'Both sg.nt. Dvandva: X ca Y ca (coordination). Dvigu: numeral + noun (hierarchy).')}}],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/52" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.52</a>','Лейтан §I.3'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/52" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.52</a>','Leitan §I.3']}},

  r_bv_saha:{theme:'theme-bv',
    type:function(){return 'BAHUVRĪHI — saha-pūrvapada'},
    alt:function(){return L('sahapūrvapada-bahuvrīhi · «⁠пребывающий вместе с⁠»','sahapūrvapada-bahuvrīhi · "one together with"')},
    pat:'anyapadārthapradhānaḥ',
    def:function(){return L(
      'Первая часть sa- (= saha «⁠вместе с⁠»). Виграха: saha X-ena iti. Результат — прилагательное.',
      'First member sa- (= saha "together with"). Vigraha: saha X-ena iti. Result is an adjective.')},
    formula:function(){return 'sa- + X → saha X-ena (inst.) iti'},
    freq:function(){return L('Менее частый подтип bahuvrīhi','Less frequent bahuvrīhi subtype')},
    fdiff:'fm',
    examples:[
      {iast:'saputraḥ',comp:function(){return L('sa- (вместе с) + putra (сын)','sa- (together with) + putra (son)')},
       v:'saha putreṇa vartate iti saputraḥ',t:function(){return L('тот, кто пребывает вместе с сыном','one who is together with his son')},src:'§5.1.4 (Leitan)'},
      {iast:'sakṛṣṇaḥ',comp:function(){return L('sa- (вместе с) + kṛṣṇa (Кришна)','sa- (together with) + kṛṣṇa (Kṛṣṇa)')},
       v:'saha kṛṣṇena vartate iti sakṛṣṇaḥ',t:function(){return L('тот, кто пребывает вместе с Кришной','one who is with Kṛṣṇa')},src:'§5.1.4 (Leitan)'},
    ],
    pairs:[],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/2/28" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.2.28</a>','Лейтан §5.1.4'],en:['<a href="https://ashtadhyayi.com/sutraani/2/2/28" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.2.28</a>','Leitan §5.1.4']}},

  r_bv_pradi:{theme:'theme-bv',
    type:function(){return 'BAHUVRĪHI — prādi-bahuvrīhi'},
    alt:function(){return L('превербальный префикс + компонент','preposition prefix + component')},
    pat:'anyapadārthapradhānaḥ',
    def:function(){return L(
      'Первая часть — превербальный префикс из группы prādi. Виграха: префикс заменяется причастием p.p.p. Результат — прилагательное.',
      'First member is a prādi preposition. Vigraha: prefix replaced by p.p.p. Result is always an adjective.')},
    formula:function(){return 'pra-/nir-/ut- + X → prefix-ktānta X yasya saḥ'},
    freq:function(){return L('Менее частый подтип bahuvrīhi','Less frequent bahuvrīhi subtype')},
    fdiff:'fm',
    examples:[
      {iast:'prāñjaliḥ',comp:function(){return L('pra- (сложен/простёрт) + añjali (сложенные руки)','pra- (extended) + añjali (cupped hands)')},
       v:'prabaddho\u2019ñjalir yena saḥ',t:function(){return L('тот, у кого сложены руки (в жест приветствия)','one whose hands are folded in greeting')},src:'§5.1.3 (Leitan)'},
      {iast:'praparṇaḥ [vṛkṣaḥ]',comp:function(){return L('pra- (прочь опавший) + parṇa (листья)','pra- (fallen away) + parṇa (leaves)')},
       v:'prapatitāni parṇāni yasya saḥ vṛkṣaḥ',t:function(){return L('дерево, у которого облетели листья','tree whose leaves have fallen off')},src:'§5.1.3 (Leitan)'},
    ],
    pairs:[{with:'prādi-tatpuruṣa',note:function(){return L(
      'Оба: prādi в первой части. prādi-tp = существительное; prādi-bv = прилагательное.',
      'Both have prādi first. prādi-tp = noun; prādi-bv = adjective.')}}],
    refs:{ru:['Лейтан §5.1.3','<a href="https://ashtadhyayi.com/sutraani/2/2/18" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.2.18</a>'],en:['Leitan §5.1.3','<a href="https://ashtadhyayi.com/sutraani/2/2/18" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.2.18</a>']}},

  r_bahuvrishi:{theme:'theme-bv',
    type:function(){return 'BAHUVRĪHI'},
    alt:function(){return L('possessive/exocentric · ВСЕГДА прилагательное','possessive/exocentric · ALWAYS an adjective')},
    pat:'anyapadārthapradhānaḥ',
    def:function(){return L('Главное — внешнее слово. Весь композит = прилагательное. Род итога ≠ роду правого компонента (Ruppel p.141). Ср. «⁠длиннорукий⁠», «⁠barefoot⁠».',
                            'The head is an external word. Always an adjective. Gender of compound ≠ gender of final member (Ruppel p.141). Cf. "barefoot".')},
    formula:function(){return 'Y yasya/yasyāḥ saḥ/sā'},
    freq:function(){return L('B = 42.9% датасета; 600+ общих компонентов с T','B = 42.9% dataset; 600+ shared components with T')},
    fdiff:'fl',
    examples:[
      {iast:'pītāmbaraḥ',comp:function(){return L('pīta (жёлтый) + ambara (одежда)','pīta (yellow) + ambara (garment)')},v:'pītam ambaraṃ yasya saḥ',t:function(){return L('тот, чья одежда жёлтая = Хари','one whose garment is yellow = Hari')},src:'§5.1.5'},
      {iast:'dīrghabāhuḥ',comp:function(){return L('dīrgha (длинный) + bāhu (рука)','dīrgha (long) + bāhu (arm)')},v:'dīrghāḥ bāhavo yasya saḥ',t:function(){return L('длиннорукий (Зализняк §194)','long-armed (Zaliznyak §194)')},src:'Zal.§194'},
      {iast:'abhāryaḥ',comp:function(){return L('a- (нет) + bhāryā (жена)','a- (no) + bhāryā (wife)')},v:'avidyamānā bhāryā yasya saḥ',t:function(){return L('тот, у кого нет жены','one who has no wife')},src:'§5.1.7'},
    ],
    pairs:[
      {with:'ṣaṣṭhī-tatpuruṣa',note:function(){return L('rājapuruṣaḥ: tp.=«⁠слуга царя⁠» (сущ.); bv.=«⁠тот, чьи слуги — цари⁠» (прил.).','rājapuruṣaḥ: tp.=king\'s man (noun); bv.=one whose men are kings (adj.).')}},
      {with:'nañ-tatpuruṣa',note:function(){return L('aputraḥ: nañ-tp.=«⁠na putraḥ⁠»; nañ-bv.=«⁠avidyamānaḥ putraḥ yasya saḥ⁠». 13/14 ошибок nañ-bv→tp.','aputraḥ: nañ-tp.=«⁠na putraḥ⁠»; nañ-bv.=«⁠avidyamānaḥ putraḥ yasya saḥ⁠». 13/14 errors: nañ-bv→tp.')}}
    ],refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/2/23" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.2.23–28</a>','Лейтан §§5.1–5.7','Зализняк §194','Ruppel pp.139–141'],
           en:['<a href="https://ashtadhyayi.com/sutraani/2/2/23" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.2.23–28</a>','Leitan §§5.1–5.7','Zaliznyak §194','Ruppel pp.139–141']}},

  r_km_adj:{theme:'theme-km',
    type:function(){return 'KARMADHĀRAYA — viśeṣaṇapūrvapada'},
    alt:function(){return L('прилаг.+сущ. ★ 12.29%','adj.+noun ★ 12.29%')},
    pat:'samānādhikaraṇa-tatpuruṣaḥ',
    def:function(){return L('Прилагательное описывает существительное; оба в одном падеже. Ср. «⁠белоэмигрант⁠» (Зализняк), «⁠blackbird⁠» (Ruppel).',
                            'Adjective describes the noun; both in same case. Cf. "blackbird" (Ruppel), "белоэмигрант" (Zaliznyak).')},
    formula:function(){return 'X ca asau Y ca'},
    freq:function(){return L('K1 = 12.29% — 2-й по частоте; правила: F=46.5%','K1 = 12.29% — 2nd most frequent; rules: F=46.5%')},
    fdiff:'fm',
    examples:[
      {iast:'meghaśyāmaḥ',comp:function(){return L('megha (туча) + śyāma (тёмносиний)','megha (cloud) + śyāma (dark blue)')},v:'megha iva śyāmaḥ',t:function(){return L('тёмный как туча','dark as a cloud')},src:'§4.2.5'},
      {iast:'mahārājaḥ',comp:function(){return L('mahā- (великий) + rāja (царь)','mahā- (great) + rāja (king)')},v:'mahāṃś ca asau rājā ca',t:function(){return L('великий царь','great king')},src:'§4.2.1'},
    ],
    pairs:[{with:'bahuvrīhi',note:function(){return L('nīlotpalam: km.=«⁠синий лотос⁠» / bv.=«⁠тот, чей лотос синий⁠». Контекст + род.','nīlotpalam: km.=«⁠blue lotus⁠» / bv.=«⁠one whose lotus is blue⁠». Context + gender.')}}],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/56" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.56</a>','Лейтан §4.2.1','Зализняк §193','Ruppel p.138'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/56" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.56</a>','Leitan §4.2.1','Zaliznyak §193','Ruppel p.138']}},

  r_km_appos:{theme:'theme-km',
    type:function(){return 'KARMADHĀRAYA — apposition'},
    alt:function(){return L('сущ.+сущ. · редко','noun+noun · rare')},
    pat:'samānādhikaraṇa-tatpuruṣaḥ',
    def:function(){return L('Два существительных в аппозиции. Ср. «⁠царь-пушка⁠» (Зализняк), «⁠city-state⁠» (Ruppel).','Two nouns in apposition. Cf. "city-state" (Ruppel).')},
    formula:function(){return 'X ca sa Y ca'},
    freq:function(){return L('Менее частый','Less frequent')},
    fdiff:'fm',
    examples:[
      {iast:'rājarṣiḥ',comp:function(){return L('rājan (царь) + ṛṣi (провидец)','rājan (king) + ṛṣi (seer)')},v:'rājā ca sa ṛṣiś ca',t:function(){return L('царь-провидец','king-seer')},src:'§4.2.2'},
    ],
    pairs:[],refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/65" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.65–67</a>','Лейтан §4.2.2','Зализняк §193','Ruppel p.138'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/65" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.65–67</a>','Leitan §4.2.2','Zaliznyak §193','Ruppel p.138']}},

  r_km_upamana:{theme:'theme-km',
    type:function(){return 'KARMADHĀRAYA — upamānapūrvapada'},
    alt:function(){return L('сравнение с iva · часто в кāвье','comparison with iva · frequent in kāvya')},
    pat:'samānādhikaraṇa-tatpuruṣaḥ',
    def:function(){return L('Левая часть — эталон сравнения (iva). Ср. «⁠ruby-red, crystal-clear⁠» (Ruppel).',
                            'First member = standard of comparison (iva). Cf. "ruby-red, crystal-clear" (Ruppel).')},
    formula:function(){return 'X iva Y → Y like X'},
    freq:function(){return L('Частый в поэзии','Frequent in kāvya poetry')},
    fdiff:'fh',
    examples:[
      {iast:'candramukham',comp:function(){return L('candra (луна) + mukha (лицо)','candra (moon) + mukha (face)')},v:'candra-van mukhaṃ',t:function(){return L('луноподобный лик','moon-like face')},src:'§4.2.5'},
    ],
    pairs:[],refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/51" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.51</a>','Лейтан §4.2.5','Ruppel p.139'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/51" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.51</a>','Leitan §4.2.5','Ruppel p.139']}},

  r_km_rupaka:{theme:'theme-km',
    type:function(){return 'KARMADHĀRAYA — rūpaka-samāsa'},
    alt:function(){return L('метафора с eva','metaphor with eva')},
    pat:'samānādhikaraṇa-tatpuruṣaḥ (avadhāraṇā)',
    def:function(){return L('Левая часть — образ метафоры. Формула: X eva Y.','First member is metaphorical image. Formula: X eva Y.')},
    formula:function(){return 'X eva Y → Y which is X'},
    freq:function(){return L('Частый в религ./филос. текстах','Frequent in religious/philosophical texts')},
    fdiff:'fm',
    examples:[
      {iast:'vidyādhanam',comp:function(){return L('vidyā (знание) + dhana (богатство)','vidyā (knowledge) + dhana (wealth)')},v:'vidyā eva dhanam',t:function(){return L('знание есть богатство','knowledge is wealth')},src:'§4.2.7'},
    ],
    pairs:[],refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/56" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.56</a>','Лейтан §4.2.7'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/56" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.56</a>','Leitan §4.2.7']}},


  r_km_ubhaya:{theme:'theme-km',
    type:function(){return 'KARMADHĀRAYA — viśeṣaṇobhayapada'},
    alt:function(){return L('оба компонента — прилагательные','both members are adjectives')},
    pat:'samānādhikaraṇa-tatpuruṣaḥ',
    def:function(){return L('Оба компонента — прилагательные. Ср. «⁠тёплый-холодный⁠», «⁠горько-сладкий⁠».','Both members are adjectives. Cf. "warm-cold", "bitter-sweet".')},
    formula:function(){return 'X ca tad Y ca [neut.] → «⁠something that is both X and Y⁠»'},
    freq:function(){return L('Менее частый','Less frequent')},fdiff:'fm',
    examples:[
      {iast:'śītoṣṇam [udakam]',comp:function(){return L('śīta (холодный) + uṣṇa (горячий/тёплый)','śīta (cold) + uṣṇa (hot/warm)')},
       v:'śītaṃ ca tad uṣṇaṃ ca udakam',t:function(){return L('[вода] прохладная и тёплая одновременно','[water] that is both cool and warm')},src:'§4.2.4'},
      {iast:'haritāruṇam',comp:function(){return L('harita (зелёный) + aruṇa (красный/оранжевый)','harita (green) + aruṇa (red/orange)')},
       v:'haritam ca tad aruṇaṃ ca',t:function(){return L('зелёный и красный','green and red')},src:'§4.2.4'},
    ],
    pairs:[],refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/69" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.69</a>','Лейтан §4.2.4'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/69" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.69</a>','Leitan §4.2.4']}},

  r_km_sambhavana:{theme:'theme-km',
    type:function(){return 'KARMADHĀRAYA — sambhāvanāpūrvapada'},
    alt:function(){return L('предположение / гипотеза в левой части','supposition in first member')},
    pat:'samānādhikaraṇa-tatpuruṣaḥ',
    def:function(){return L('Левая часть — уточняющее предположение или гипотеза. Виграха: X iti Y.','First member is a qualifying supposition. Vigraha: X iti Y.')},
    formula:function(){return 'X iti Y → «⁠Y called/designated X⁠»'},
    freq:function(){return L('Редко; в философских текстах','Rare; in philosophical texts')},fdiff:'fl',
    examples:[
      {iast:'guṇabuddhiḥ',comp:function(){return L('guṇa (качество, вайшешика) + buddhi (познавательный акт)','guṇa (quality, Vaiśeṣika) + buddhi (cognition)')},
       v:'guṇa iti buddhiḥ',t:function(){return L('познание «⁠качества⁠» (категория вайшешики)','the cognition that is "quality" (Vaiśeṣika category)')},src:'§4.2 (Leitan)'},
    ],
    pairs:[],refs:{ru:['Лейтан §sambhāvanā'],en:['Leitan §sambhāvanā']}},

  r_km_madhyama:{theme:'theme-km',
    type:function(){return 'KARMADHĀRAYA — madhyamapadalopi'},
    alt:function(){return L('выпавший средний элемент','elided middle element')},
    pat:'samānādhikaraṇa-tatpuruṣaḥ',
    def:function(){return L('Особый подтип: из трёхчленной самасы выпал средний элемент, который нужно восстановить при анализе.','Special subtype: the middle element of a three-part compound has been elided and must be supplied in analysis.')},
    formula:function(){return 'X-[Y]-Z → X-Z (Y mentally supplied)'},
    freq:function(){return L('Редко','Rare')},fdiff:'fl',
    examples:[
      {iast:'śākapārthivaḥ',comp:function(){return L('śāka (овощи) + pārthiva (царь)','śāka (vegetables) + pārthiva (king)')},
       v:'śākapriyaḥ pārthivaḥ',t:function(){return L('царь, [любящий] овощи — царь-вегетарианец','the king [who loves] vegetables')},src:'§madhyamapada (Leitan)'},
      {iast:'devabrāhmaṇaḥ',comp:function(){return L('deva (бог) + brāhmaṇa (брахман)','deva (god) + brāhmaṇa (brahmin)')},
       v:'devapūjako brāhmaṇaḥ',t:function(){return L('брахман, [почитатель] богов','brahmin [who worships] gods')},src:'§madhyamapada (Leitan)'},
    ],
    pairs:[],refs:{ru:['Лейтан §madhyamapada'],en:['Leitan §madhyamapada']}},

  r_tp_gen:{theme:'theme-tp',
    type:function(){return 'TATPURUṢA — ṣaṣṭhī'},
    alt:function(){return L('★ НАИБОЛЕЕ ЧАСТЫЙ ПОДТИП · 40.56%','★ MOST FREQUENT subtype · 40.56%')},
    pat:'uttarapadārthapradhānaḥ',
    def:function(){return L('При виграхе левая часть в генетиве. T6 = 40.56% корпуса! Ср. «⁠маслозавод⁠» (Зализняк), «⁠treehouse⁠» (Ruppel).',
                            'First member in genitive. T6 = 40.56% corpus! Cf. "treehouse" (Ruppel).')},
    formula:function(){return 'X gen. Y → Y of/belonging-to X'},
    freq:function(){return 'T6 = 40.56% — MOST FREQUENT!'},
    fdiff:'fm',
    examples:[
      {iast:'rājaputraḥ',comp:function(){return L('rājan (царь) + putra (сын)','rājan (king) + putra (son)')},v:'rājñaḥ putraḥ',t:function(){return L('сын царя','son of the king')},src:'§4.1.6'},
      {iast:'himālayaḥ',comp:function(){return L('hima (снег) + ālaya (жилище)','hima (snow) + ālaya (abode)')},v:'himasya ālayaḥ',t:function(){return L('обитель снега','abode of snow')},src:'§4.1.6'},
    ],
    pairs:[{with:'bahuvrīhi',note:function(){return L('lokanāthaḥ: tp.=«⁠защитник людей⁠»; bv.=«⁠тот, чьи защитники — люди⁠». §9.','lokanāthaḥ: tp.=protector of people; bv.=one whose protectors are people. §9.')}},
           {with:L('prathamā (исключение)','prathamā (exception)'),note:function(){return L(
              'Особый подтип ekedeśin (<a href="https://ashtadhyayi.com/sutraani/2/2/1" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.2.1–3</a>): синтаксически доминирует <em>первая</em> часть, вторая — в партитивном генетиве. Очень редок. Пр.: <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=pUrvakAya" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: pūrvakāya">pūrvakāyaḥ</a></em> = pūrvaṃ kāyasya «⁠передняя часть тела⁠»; <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=arDapippalI" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: ardhapippalī">ardhapippalī</a></em> = ardhaṃ pippalyāḥ «⁠половина перца⁠». Для студентов — исключение.',
              'Special subtype ekedeśin (<a href="https://ashtadhyayi.com/sutraani/2/2/1" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.2.1–3</a>): the <em>first</em> member dominates syntactically, the second is in partitive genitive. Very rare. E.g. <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=pUrvakAya" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: pūrvakāya">pūrvakāyaḥ</a></em> = pūrvaṃ kāyasya "front part of body"; <em><a href="https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key=arDapippalI" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="MW: ardhapippalī">ardhapippalī</a></em> = ardhaṃ pippalyāḥ "half a pepper". Treat as exception.')}}],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/2/8" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.2.8</a>','Лейтан §4.1.6','Зализняк §193','Ruppel p.139'],en:['<a href="https://ashtadhyayi.com/sutraani/2/2/8" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.2.8</a>','Leitan §4.1.6','Zaliznyak §193','Ruppel p.139']}},

  r_tp_acc:{theme:'theme-tp',
    type:function(){return 'TATPURUṢA — dvitīyā'},
    alt:function(){return L('аккузатив · ktānta справа','accusative · ktānta on right')},
    pat:'uttarapadārthapradhānaḥ',
    def:function(){return L('Левая часть в аккузативе. Правая — часто ktānta (p.p.p.).','First member in accusative. Right often ktānta (p.p.p.).')},
    formula:function(){return 'X acc. Y → Y going-to/reaching X'},
    freq:function(){return L('T2 ~2.6%; F=20% (нужна семантика)','T2 ~2.6%; F=20% (semantics needed)')},
    fdiff:'fm',
    examples:[
      {iast:'grāmagataḥ',comp:function(){return L('grāma (деревня) + gata (ушедший)','grāma (village) + gata (gone)')},v:'grāmaṃ gataḥ',t:function(){return L('пошедший в деревню','gone to the village')},src:'§4.1.2'},
    ],
    pairs:[],refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/24" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.24</a>','Лейтан §4.1.2','Зализняк §193'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/24" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.24</a>','Leitan §4.1.2','Zaliznyak §193']}},

  r_tp_inst:{theme:'theme-tp',
    type:function(){return 'TATPURUṢA — tṛtīyā'},
    alt:function(){return L('инструменталис · ⚠ F=5%','instrumental · ⚠ F=5%')},
    pat:'uttarapadārthapradhānaḥ',
    def:function(){return L('Левая часть в инструменталисе. F=5% — правила практически бесполезны без семантики!',
                            'First member in instrumental. F=5% — rules nearly useless without semantics!')},
    formula:function(){return 'X inst. Y → Y by-means-of X'},
    freq:function(){return L('T3 ~3.6%; F=5% ⚠','T3 ~3.6%; F=5% ⚠')},
    fdiff:'fl',
    examples:[
      {iast:'vākkalahaḥ',comp:function(){return L('vāc (речь) + kalaha (спор)','vāc (speech) + kalaha (quarrel)')},v:'vāgbhiḥ kalahaḥ',t:function(){return L('словесный спор','verbal quarrel')},src:'§4.1.3'},
    ],
    pairs:[],refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/30" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.30–31</a>','Лейтан §4.1.3'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/30" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.30–31</a>','Leitan §4.1.3']}},

  r_tp_dat:{theme:'theme-tp',
    type:function(){return 'TATPURUṢA — caturthī'},
    alt:function(){return L('датив · artha/hita/bali ★ F=87%','dative · artha/hita/bali ★ F=87%')},
    pat:'uttarapadārthapradhānaḥ',
    def:function(){return L('Левая часть в дативе. Правая: artha, bali, hita, sukha, rakṣita. F=87%.','First member in dative. Right: artha, bali, hita, sukha, rakṣita. F=87%.')},
    formula:function(){return 'X dat. Y → Y for/intended-for X'},
    freq:function(){return L('T4 ~1.6%; F=87% ★','T4 ~1.6%; F=87% ★')},
    fdiff:'fh',
    examples:[
      {iast:'pāṭhaśālā',comp:function(){return L('pāṭha (рецитация) + śālā (здание)','pāṭha (recitation) + śālā (hall)')},v:'pāṭhāya śālā',t:function(){return L('здание для рецитации','hall for recitation')},src:'§4.1.4'},
    ],
    pairs:[],refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/36" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.36</a>','Лейтан §4.1.4'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/36" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.36</a>','Leitan §4.1.4']}},

  r_tp_abl:{theme:'theme-tp',
    type:function(){return 'TATPURUṢA — pañcamī'},
    alt:function(){return L('аблатив · bhaya/mukta','ablative · bhaya/mukta')},
    pat:'uttarapadārthapradhānaḥ',
    def:function(){return L('Левая часть в аблативе. Правая: bhaya, mukta, cyuta, patita, apeta.','First member in ablative. Right: bhaya, mukta, cyuta, patita, apeta.')},
    formula:function(){return 'X abl. Y → Y from/away-from X'},
    freq:function(){return L('T5 ~0.5%; F=22%','T5 ~0.5%; F=22%')},
    fdiff:'fm',
    examples:[
      {iast:'caurabhayam',comp:function(){return L('caura (вор) + bhaya (страх)','caura (thief) + bhaya (fear)')},v:'caurād bhayam',t:function(){return L('страх перед вором','fear of a thief')},src:'§4.1.5'},
    ],
    pairs:[],refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/36" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.36–38</a>','Лейтан §4.1.5'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/36" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.36–38</a>','Leitan §4.1.5']}},

  r_tp_loc:{theme:'theme-tp',
    type:function(){return 'TATPURUṢA — saptamī'},
    alt:function(){return L('локатив · ⚠ F=1%','locative · ⚠ F=1%')},
    pat:'uttarapadārthapradhānaḥ',
    def:function(){return L('Левая часть в локативе. Правая: śauṇḍa, kuśala, nipuṇa, paṇḍita. F=1% — без лексикона!',
                            'First member in locative. Right: śauṇḍa, kuśala, nipuṇa, paṇḍita. F=1% — no lexicon!')},
    formula:function(){return 'X loc. Y → Y in/at/skilled-in X'},
    freq:function(){return L('T7 ~1.9%; F=1% ⚠','T7 ~1.9%; F=1% ⚠')},
    fdiff:'fl',
    examples:[
      {iast:'yuddhanipuṇaḥ',comp:function(){return L('yuddha (бой) + nipuṇa (искусный)','yuddha (battle) + nipuṇa (skilled)')},v:'yuddhe nipuṇaḥ',t:function(){return L('искусный в бою','skilled in battle')},src:'§4.1.7'},
    ],
    pairs:[],refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/1/40" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.40–42</a>','Лейтан §4.1.7'],en:['<a href="https://ashtadhyayi.com/sutraani/2/1/40" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.40–42</a>','Leitan §4.1.7']}},

  r_tp_nan:{theme:'theme-tp',
    type:function(){return 'TATPURUṢA — nañ'},
    alt:function(){return L('★★ F=99.3% — ЛУЧШИЙ РЕЗУЛЬТАТ','★★ F=99.3% — BEST RESULT')},
    pat:'uttarapadārthapradhānaḥ (nañ-)',
    def:function(){return L('Первая часть: a-/an-. Виграха: «⁠na Y⁠». F=99.3% — наиболее точно идентифицируемый тип!',
                            'First member: a-/an-. Vigraha: «⁠na Y⁠». F=99.3% — most accurately identified type!')},
    formula:function(){return 'a(n)- + X → na X'},
    freq:function(){return 'Tn = 5.9% corpus; F=99.3% ★★'},
    fdiff:'fh',
    examples:[
      {iast:'abrāhmaṇaḥ',comp:function(){return L('a- (не) + brāhmaṇa (брахман)','a- (not) + brāhmaṇa (brahmin)')},v:'na brāhmaṇaḥ',t:function(){return L('не-брахман','non-brahmin')},src:'§4.1.8'},
      {iast:'nagaḥ',comp:function(){return L('na + ga (идущий, √gam)','na + ga (going, √gam)')},v:'na gacchati',t:function(){return L('неподвижное: гора или дерево','non-moving: mountain or tree')},src:'§4.1.8'},
    ],
    pairs:[{with:'nañ-bahuvrīhi',note:function(){return L('nañ-tp: «⁠na Y⁠». nañ-bv: «⁠avidyamānaḥ Y yasya saḥ⁠». 13/14 ошибок nañ-bv→tp.',
                                                          'nañ-tp: «⁠na Y⁠». nañ-bv: «⁠avidyamānaḥ Y yasya saḥ⁠». 13/14 errors: nañ-bv→tp.')}}],
    refs:{ru:['<a href="https://ashtadhyayi.com/sutraani/2/2/6" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.2.6</a>','Лейтан §4.1.8'],en:['<a href="https://ashtadhyayi.com/sutraani/2/2/6" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.2.6</a>','Leitan §4.1.8']}}
};

// ── RENDER ENGINE ─────────────────────────────────────────────────────────────
function freqHtml(arr) {
  if (!arr || !arr.length) return '';
  return arr.map(function(x){
    return '<span class="freq-badge '+x[1]+'">'+x[0]+'</span>';
  }).join('');
}
function refHtml(node) {
  var refs = node.refs ? (node.refs[lang] || node.refs.ru) : [];
  if (!refs.length) return '';
  return refs.map(function(s){
    return '<span class="ref-chip">'+s+'</span>';
  }).join('');
}
function refsAndFreq(node) {
  var r = refHtml(node);
  var f = freqHtml(node.freq);
  if (!r && !f) return '';
  return '<div class="ref-chips" style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap">'
    + '<div>' + r + '</div>'
    + (f ? '<div style="margin-left:auto">' + f + '</div>' : '')
    + '</div>';
}
function updateSideHistory() {
  document.getElementById('step-history').innerHTML = stepHistory.map(function(h){
    return '<div class="hist-item" style="display:flex;justify-content:space-between;align-items:baseline;gap:4px;white-space:nowrap;overflow:hidden">'
      +'<span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;font-size:.7rem">'+h.qShort+'</span>'
      +'<span class="'+(h.yes?'hi-yes':'hi-no')+'" style="flex-shrink:0;font-size:.7rem">'+h.label+'</span></div>';
  }).join('');
}



// ── AVYAYA WORD LIST ──────────────────────────────────────────────────────────
// Lookup set of known avyaya words (uninflected indeclinables).
// Stored as stems (without ḥ/m endings). User can extend by editing AVYAYA_WORDS.
// Current count: ~120 core avyaya. Structure ready for 3000+ entries.
var AVYAYA_WORDS = (function() {
  var words = [
    // Conjunctions and particles
    'ca','vā','iti','api','tu','eva','hi','ha','tathā','atha','atho','nu',
    'khalu','nanu','nūnam','kila','iva','yathā','tathāhi','yathāpi','tadvat',
    'yadā','tadā','kadā','sarvadā','sadā','ekadā','kadācit','kadācana',
    'nitya','nityam','satata','satatam','muhur','muhurmuhuḥ',
    // Spatial avyaya
    'atra','tatra','kutra','kva','amutra','anyatra','sarvatra',
    'iha','ihā','tatas','kutoḥ','ataḥ','etaḥ',
    // Preverbs used as avyaya in avyayībhāva
    'upa','adhi','anu','abhi','apa','ati','yathā','yatha',
    'prati','pari','parā','para','sam','pra','vi','ud','ut','ni',
    'nir','niḥ','nis','dur','duḥ','su','ā',
    // Common indeclinable adverbs
    'saha','vinā','ṛte','prāk','paścāt','purā','tadā','idānīm',
    'adya','śvaḥ','hyaḥ','samprati','etarhi','itthaṃ','tathaiva','nahi',
    // Negatives
    'na','mā','no','nahi','natu',
    // Directional/spatial
    'uttarataḥ','dakṣiṇataḥ','pūrvataḥ','paścimataḥ','upariṣṭāt','adhastāt',
    'abhitaḥ','paritaḥ','samantataḥ','antataḥ','agre','paścāt','puraḥ',
    // Degree/manner
    'alam','bāḍham','bāḍha','kṣipram','śīghram','tūrṇam','bhṛśam',
    'atīva','ativela','atimātra','atyartham','bahutaram','kiñcit',
    // Indeclinables from Sanskrit grammar tradition (nipāta)
    'khalv','kha','ha','he','bhoḥ','are','ambho','re','hanta','diṣṭyā',
    'svasti','svāhā','vaṣaṭ','namaḥ','svadha','śraddhā',
    // Common in compounds (avyayībhāva first members)
    'antar','antas','bahis','tiryak','udak','adas','itara','para',
    'apara','ubhaya','sarva','viśva','ubh',
    // Indeclinable participles (ktvā, ya forms)
    'ārabhya','upādāya','śrutvā','dṛṣṭvā','gatvā','āgamya','prapya',
    'labdhvā','kṛtvā','uktva','jñātvā','dattvā','hatvā',
  ];
  var set = {};
  for (var i = 0; i < words.length; i++) {
    set[words[i]] = true;
    // Also store without final vowel (for sandhi variants)
    var w = words[i].replace(/[aāiīuū]$/, '');
    if (w.length > 1) set[w] = true;
  }
  return set;
})();

// Check if a word stem is a known avyaya (indeclinable)
function isKnownAvyaya(word) {
  if (!word) return false;
  var w = word.trim().toLowerCase();
  // Direct lookup
  if (AVYAYA_WORDS[w]) return true;
  // Strip case endings and retry
  var stems = [
    w.replace(/[ḥṃ]$/, ''), w.replace(/am$/, ''), w.replace(/ā$/, ''),
    w.replace(/āt$/, ''), w.replace(/e$/, ''), w.replace(/āṃ$/, '')
  ];
  for (var i = 0; i < stems.length; i++) {
    if (stems[i].length > 1 && AVYAYA_WORDS[stems[i]]) return true;
  }
  return false;
}

// ── PREFIX AUTO-DETECTION ─────────────────────────────────────────────────────
// Returns {prefix, type, certainty} or null
// Handles sandhi: e.g. "ny" from "ni+a", "ūp" from "upa+", etc.
var PREVERB_LIST = [
  // avyayībhāva-strong (listed most→least specific to avoid false matches)
  {pre:'adhi',  type:'avyaya', label:'adhi-', note:null},
  {pre:'antar', type:'avyaya', label:'antar-', note:null},
  {pre:'anuṣ',  type:'avyaya', label:'anuṣ-', note:null},
  {pre:'anu',   type:'avyaya', label:'anu-', note:null},
  {pre:'apari', type:'avyaya', label:'apari-', note:null},
  {pre:'abhi',  type:'avyaya', label:'abhi-', note:null},
  {pre:'apa',   type:'avyaya', label:'apa-', note:null},
  {pre:'ati',   type:'avyaya', label:'ati-', note:null},
  {pre:'yathā', type:'avyaya', label:'yathā-', note:null},
  {pre:'yatha', type:'avyaya', label:'yathā-', note:null},
  {pre:'prati', type:'avyaya', label:'prati-', note:null},
  {pre:'pary',  type:'avyaya', label:'pari-', note:'sandhi: pari+a→parya'},
  {pre:'pari',  type:'avyaya', label:'pari-', note:null},
  {pre:'parā',  type:'avyaya', label:'parā-', note:null},
  {pre:'para',  type:'avyaya', label:'parā-', note:null},
  {pre:'upary', type:'avyaya', label:'upari-', note:null},
  {pre:'upāṅg', type:'avyaya', label:'upa-', note:'sandhi'},
  {pre:'upa',   type:'avyaya', label:'upa-', note:null},
  {pre:'āṅg',   type:'avyaya', label:'ā-', note:'sandhi: ā+g'},
  {pre:'āc',    type:'avyaya', label:'ā-', note:'sandhi'},
  // ā- is tricky: very short, only flag if 2+ chars follow
  {pre:'niṣ',  type:'avyaya', label:'nis-/nir-', note:'sandhi niḥ+k/p/t→niṣ'},
  {pre:'nir',  type:'avyaya', label:'nir-', note:null},
  {pre:'niḥ',  type:'avyaya', label:'niḥ-', note:null},
  {pre:'nir',  type:'avyaya', label:'nir-', note:null},
  {pre:'ni',   type:'avyaya', label:'ni-', note:null},
  {pre:'sam',  type:'avyaya', label:'sam-/saṃ-', note:null},
  {pre:'saṃ',  type:'avyaya', label:'saṃ-', note:null},
  {pre:'pra',  type:'avyaya', label:'pra-', note:null},
  {pre:'vi',   type:'avyaya', label:'vi-', note:null},
  {pre:'ut',   type:'avyaya', label:'ut-/ud-', note:null},
  {pre:'ud',   type:'avyaya', label:'ud-', note:null},
  // su- / duḥ- / dur-: karmadhāraya OR avyayībhāva
  {pre:'suṣ',  type:'su_dur', label:'su-', note:'sandhi'},
  {pre:'sūṣ',  type:'su_dur', label:'su-', note:'sandhi'},
  {pre:'svā',  type:'su_dur', label:'su-', note:'sandhi su+ā→svā'},
  {pre:'sva',  type:'su_dur', label:'su-', note:'sandhi su+a→sva'},
  {pre:'sū',   type:'su_dur', label:'su-', note:'sandhi su+u→sū'},
  {pre:'so',   type:'su_dur', label:'su-', note:'sandhi su+o'},
  {pre:'su',   type:'su_dur', label:'su-', note:null},
  {pre:'duṣ',  type:'su_dur', label:'dur-/duṣ-', note:'sandhi'},
  {pre:'dur',  type:'su_dur', label:'dur-', note:null},
  {pre:'duḥ',  type:'su_dur', label:'duḥ-', note:null},
  // nañ (a-/an-): separate category
  {pre:'an',   type:'nan',  label:'an-', note:'nañ before vowel'},
];

function detectPrefix(word) {
  if (!word || word.length < 3) return null;
  var w = word.trim().toLowerCase();
  for (var i = 0; i < PREVERB_LIST.length; i++) {
    var p = PREVERB_LIST[i];
    if (w.startsWith(p.pre) && w.length > p.pre.length + 1) {
      return p;
    }
  }
  // nañ: a- before consonant (not before vowel — those are sandhi of other prefixes).
  // A bare surface match is not evidence (H9109, W3.2 Axis-3 audit): /^a[+cons]/
  // fired on 49/52 audited corpus rows whose 'a' is the stem's own vowel
  // (agnivarṇa, arthavāda, asmattaste…). Accept nañ only when the residue after
  // the privative has lexical evidence of being a standalone base.
  if (/^a[^aāiīuūṛeēo]/.test(w) && w.length > 2 && nanResidueIsBase(w.slice(1))) {
    return {pre:'a', type:'nan', label:'a-', note:L('nañ перед согласной','nañ before consonant')};
  }
  return null;
}

// Lexical-evidence guard for the privative a-: the residue must look like a
// standalone nominal base — a known first member, or a split whose SECOND
// member also has lexical evidence (H9109: FIRST_MEMBERS contains 3-letter
// stems like dha-/sma-/tha- that split arbitrary garbage, so a bare
// splitCompound(rest) hit is not evidence by itself; vowel-length folded,
// stem-final vowel drop).
function nanResidueIsBase(rest) {
  if (!rest || rest.length < 3) return false;
  var tries = [rest, foldStem(rest)];
  var last = rest.charAt(rest.length - 1);
  if ('aāiīūūḥṃ'.indexOf(last) >= 0) tries.push(foldStem(rest.slice(0, -1)));
  function lexicallyKnown(r) {
    if (FIRST_MEMBERS.has(r)) return true;
    if (typeof ATTESTED_SPLITS !== 'undefined' && (ATTESTED_SPLITS[r] || ATTESTED_SPLITS[r + 'ḥ'])) return true;
    if (typeof KNOWN_SPLITS !== 'undefined' && (KNOWN_SPLITS[r] || KNOWN_SPLITS[r + 'ḥ'])) return true;
    if (CANONICAL_DB[r] || CANONICAL_DB[r + 'ḥ']) return true;
    return false;
  }
  for (var i = 0; i < tries.length; i++) {
    var r = tries[i];
    if (lexicallyKnown(r)) return true;
    var sp = splitCompound(r);
    if (sp) {
      for (var s = 0; s < sp.length; s++) {
        if (secondMemberLexical(sp[s].second)) return true;
      }
    }
  }
  return false;
}

// The curated split beats the surface heuristic: KNOWN_SPLITS is the page's
// own reference segmentation, while a bare prefix match also fires inside an
// ordinary stem (vi- in vidyā, su- in sura/sukha).
function firstMemberOf(word) {
  if (!word) return null;
  var w = word.trim();
  var ks = (typeof KNOWN_SPLITS !== 'undefined') && (KNOWN_SPLITS[w] || KNOWN_SPLITS[w.toLowerCase()]);
  if (ks && ks[0]) return ks[0].split('+')[0].replace(/\(.*?\)/g, '');
  var ats = (typeof ATTESTED_SPLITS !== 'undefined') && (ATTESTED_SPLITS[w] || ATTESTED_SPLITS[w.toLowerCase()]);
  if (ats && ats[0]) return ats[0].split('+')[0].replace(/\(.*?\)/g, '');
  var sp = typeof splitCompound === 'function' ? splitCompound(word) : null;
  return sp && sp[0] ? sp[0].first : null;
}

// Vowel-length-insensitive stem comparison (prā- ~ pra-, saṃ- ~ sam-).
function foldStem(s) {
  return (s || '').toLowerCase()
    .replace(/ā/g, 'a').replace(/ī/g, 'i').replace(/ū/g, 'u').replace(/ṃ/g, 'm');
}

function preverbForStem(stem) {
  if (!stem) return null;
  var f = foldStem(stem);
  for (var i = 0; i < PREVERB_LIST.length; i++) {
    if (foldStem(PREVERB_LIST[i].pre) === f) return PREVERB_LIST[i];
  }
  return null;
}

// Given current node and detected prefix, should we auto-suggest an answer?


// ── COMPOUND SPLITTER (from compounds.txt, 12K+ first members) ──────────────
var FIRST_MEMBERS_LIST = ["pratyabhinand VERB","paryavaṣṭambh VERB","pratyabhimith VERB","pratyabhimṛś VERB","pratisamādhā VERB","pratyupasthā VERB","pratyabhivad VERB","pratyupabhuj VERB","pratisaṃkram VERB","pratyupaspṛś VERB","pratyabhiyuj VERB","pratyabhidhā VERB","pratisaṃyudh VERB","pratisamādiś VERB","pratyabhighṛ VERB","pratyabhicar VERB","pratyavasthā VERB","pratyavarudh VERB","pratyabhijñā VERB","pratisaṃrabh VERB","pratyuttambh VERB","pratisaṃkhyā VERB","pratyupadiś VERB","parisaṃkhyā VERB","pratyupagam VERB","pratisaṃskṛ VERB","pratisaṃsṛj VERB","pratiniryat VERB","pratyavaruh VERB","pratyakṣāya VERB","pratisaṃyat VERB","pratisaṃdiś VERB","pratipravac VERB","pratisaṃhṛṣ VERB","paryupasthā VERB","pratisaṃvad VERB","pratisamīkṣ VERB","upakaraṇīkṛ VERB","pratisaṃvid VERB","pratiniḥsṛj VERB","pratinigrah VERB","pratinirdiś VERB","pratispardh VERB","pratyupahve VERB","paryavasthā VERB","sallakṣaṇatīrtha","prativiparī VERB","pratyavamṛś VERB","pratyupaviś VERB","parisaṃcakṣ VERB","pratisammud VERB","pratyudgrah VERB","paryākulīkṛ VERB","pratistambh VERB","pratisaṃjñā VERB","prativibhaj VERB","pratyucchri VERB","pratisaṃcar VERB","pratiprajñā VERB","pratisaṃdhā VERB","pratikāṅkṣ VERB","pratisamās VERB","pratyavaso VERB","praticchid VERB","paryantīkṛ VERB","paryanuyuj VERB","pratyākruś VERB","prativiram VERB","pratiprach VERB","pariniṣṭhā VERB","bhramarāya VERB","samudānaya VERB","paribhrajj VERB","paribharts VERB","prapañcaya VERB","paryavaśiṣ VERB","pratyutthā VERB","pratimantr VERB","pratikrudh VERB","pratiprasū VERB","pratyudāhṛ VERB","pratyabhyanujñā","pratiprayā VERB","pariniṣpad VERB","pratyudyam VERB","pratyupakṛ VERB","pratyudgam VERB","parisaṃtap VERB","pratinidhā VERB","pratyavekṣ VERB","prasaṃkhyā VERB","vyapasphur VERB","pratyākhyā VERB","paryupaviś VERB","pratyāśvas VERB","viparikram VERB","pratividhā VERB","praticchad VERB","vyavasraṃs VERB","pratyapakṛ VERB","pariviśvas VERB","paribhraṃś VERB","pratyujjīv VERB","pratibandh VERB","pratinivṛt VERB","prativyadh VERB","pratiniṣpū VERB","pratyavahṛ VERB","vyanvārabh VERB","pratipradā VERB","pratyuccar VERB","pratinihan VERB","pratisaṃhṛ VERB","pratyācakṣ VERB","kaṭhinībhū VERB","prativyūh VERB","prasamīkṣ VERB","praviśudh VERB","tārṇabindavīya","vyatikram VERB","viparidhā VERB","pratyānah VERB","parāvyadh VERB","parilaṅgh VERB","pratilikh VERB","pariskhal VERB","jālaṃdharāyaṇa","pratyarth VERB","dhavalaya VERB","samprakṣubhita","parivraśc VERB","upāyanīkṛ VERB","pramāṇaya VERB","paryavado VERB","pratiṣidh VERB","pratyāsad VERB","parivyadh VERB","pratibhuj VERB","pratibudh VERB","samabhivyāhāra","pratyādiś VERB","paribhakṣ VERB","pravilamb VERB","viniṣkram VERB","prasaṃdhā VERB","paribhram VERB","pratisvan VERB","parispand VERB","pratibhāṣ VERB","vyabhicar VERB","pratikram VERB","pratigarj VERB","prabhraṃś VERB","pratyāgam VERB","vidhuraya VERB","pradhvaṃs VERB","traipārāyaṇika","saṃketīkṛ VERB","pravibhaj VERB","pratyudyā VERB","pratikhyā VERB","pratinyas VERB","vyavahriyamāṇa","praveraya VERB","pravaṇīkṛ VERB","vipralubh VERB","saṃvyavaharaṇa","praspardh VERB","palpūlaya VERB","pratiṣṭhā VERB","prativīkṣ VERB","pratigrah VERB","vinidhvas VERB","pratikṣip VERB","pratibādh VERB","pratijalp VERB","pratiprasthātṛ","jyaiṣṭhasāmika","parinirvā VERB","pratidhāv VERB","pariṣṭubh VERB","praticakṣ VERB","vipravraj VERB","praticint VERB","parighaṭṭ VERB","paricchad VERB","pavitraya VERB","pratiphal VERB","pratibhid VERB","pratinand VERB","pratirādh VERB","paryāśvas VERB","pratijāgṛ VERB","pratilabh VERB","pratirudh VERB","pratyupalabdha","pratyuddharaṇa","paryavaso VERB","pratyāhve VERB","parisphur VERB","pratibhās VERB","pravicint VERB","vimukhaya VERB","pratibhaj VERB","pratisaṃlayana","samprayoktavya","paryutthā VERB","dhavalāya VERB","vipariṇam VERB","samupaviś VERB","pratibhaṇ VERB","parisāntv VERB","upahārīkṛ VERB","pratyāvṛt VERB","pravighaṭ VERB","pariprach VERB","pratiśaṅk VERB","badhirīkṛ VERB","vyavabhās VERB","paribandh VERB","parisamāp VERB","pratyāmnā VERB","pratirakṣ VERB","pratyāśru VERB","pratyavaskanda","pratiyudh VERB","paricchid VERB","mukharaya VERB","pratyāhan VERB","pariṣkand VERB","apatanadharmin","vipratikṛ VERB","vinirbhid VERB","parisamūh VERB","pāṇḍuraya VERB","nirbharts VERB","paiṅgākṣīputra","vyapatrap VERB","uccakṣūkṛ VERB","tilvilāya VERB","nigranth VERB","visaṃvad VERB","pratidiś VERB","parinirvapaṇa","prollikh VERB","paryāṇah VERB","parimokṣ VERB","parimārg VERB","prativap VERB","samucchvasita","parivraj VERB","parikīrt VERB","pravicar VERB","paryupās VERB","abhiniṣkrānta","pracchṛd VERB","pratyādā VERB","prativah VERB","pratidhṛ VERB","pronmath VERB","niravado VERB","praṇinad VERB","saṃniyacchana","parikhan VERB","paryāpat VERB","prativāś VERB","pratigam VERB","paribhūṣ VERB","pratiyat VERB","pratiśuc VERB","praticud VERB","pratibhṛ VERB","parikruś VERB","pratiśru VERB","paridhṛṣ VERB","paryāvṛt VERB","paridhāv VERB","pariśubh VERB","pratiṣiv VERB","pratikḷp VERB","parākṣip VERB","praskand VERB","samabhyuccaya","prastubh VERB","vaiśvadhenava","vaiyāghrapadī","paryāgam VERB","prativac VERB","viniṣpat VERB","paritrai VERB","nirmanth VERB","viśadāya VERB","pratiṣic VERB","visphūrj VERB","pratiram VERB","pratyupe VERB","vipravas VERB","vyapanud VERB","paryudas VERB","parimath VERB","vimalaya VERB","vyavadhū VERB","prasyand VERB","parikhyā VERB","samupakalpita","prativad VERB","pariṣṭhā VERB","niṣkvath VERB","vyavadai VERB","prakāṅkṣ VERB","pāṇḍurīkaraṇa","paricint VERB","pratihṛṣ VERB","pratijñā VERB","prativṛṣ VERB","pratidiv VERB","nirbandh VERB","prabhrāj VERB","pravidhā VERB","samprasādhana","māntravarṇika","nibhraṃś VERB","pratipīḍ VERB","pravistṛ VERB","paribhāṣ VERB","viparivartana","samanvārabdha","pratijan VERB","pratidhī VERB","parighuṣ VERB","duḥkhākṛ VERB","paryābhṛ VERB","tilakaya VERB","parikṣip VERB","paryāplu VERB","vipravad VERB","praticar VERB","parirudh VERB","paribṛṃh VERB","viparyas VERB","pariṣvaj VERB","prativṛt VERB","aurdhvadehika","parikṣal VERB","paribādh VERB","āmukhīkṛ VERB","prabhañj VERB","pratijap VERB","samabhyarcana","prabandh VERB","vyācikhyāsita","prapalāy VERB","nirvyadh VERB","viniṣpiṣ VERB","parirabh VERB","pradhyai VERB","paripruṣ VERB","apratisaṃkhyā","paryāloc VERB","prasphur VERB","pravigal VERB","vyavavad VERB","vinirdhū VERB","pratimuc VERB","parigrah VERB","pradhvan VERB","vyaticar VERB","pratiruh VERB","parākram VERB","kāmukāya VERB","nirdhyai VERB","pratidhā VERB","brahmaṇaspati","pravivic VERB","pratitaḍ VERB","pragalbh VERB","pratyarc VERB","praṇipat VERB","vipralup VERB","pratidṛś VERB","paribhid VERB","paripreṣ VERB","pracchad VERB","parighṛṣ VERB","pratyāhṛ VERB","pratyañj VERB","paricakṣ VERB","sampradhāraṇa","vinirdiś VERB","parityaj VERB","pratibhā VERB","vyapakṛṣ VERB","vipraṇaś VERB","pratyākṣepaka","pratiman VERB","pratipāl VERB","parikhid VERB","samabhityakta","parirakṣ VERB","prodghuṣ VERB","pravyāhṛ VERB","niravaso VERB","vinikṣip VERB","niravekṣ VERB","praskhal VERB","pratiyuj VERB","pratiras VERB","pratiśap VERB","parikram VERB","vyapagam VERB","īśvarīkṛ VERB","vinirmuc VERB","vibhraṃś VERB","pratiskṝ VERB","pravinaś VERB","vyavadhṛ VERB","pravilup VERB","prativid VERB","praṇihan VERB","prakṣubh VERB","vyavaśad VERB","praspand VERB","pravraśc VERB","pratinad VERB","pratipad VERB","parigarh VERB","pratiyaj VERB","tejasāmadhīśa","vyavasthāpaka","paribhās VERB","pratyānī VERB","pratismṛ VERB","pratiśam VERB","viniśvas VERB","pariśaṅk VERB","vyanunad VERB","pṛtanāya VERB","vinigrah VERB","pratipūj VERB","samabhiharaṇa","pratibhū VERB","parivañc VERB","pratyave VERB","prapruth VERB","parispṛś VERB","pratiṣku VERB","āmalakīpattra","anuprahṛ VERB","sampipādayiṣā","parikliś VERB","paritark VERB","parilamb VERB","prasphuṭ VERB","parilikh VERB","pratipiṣ VERB","nibiḍaya VERB","parivṛdh VERB","parimlai VERB","pravical VERB","timiraya VERB","nirbhañj VERB","pariśudh VERB","sampratipatti","dvaiyahakālya","tvaṣṭāvarūtrī","paricumb VERB","vispardh VERB","abhyutkrośana","praṇidhā VERB","pragrath VERB","vyatigam VERB","vyāghūrṇ VERB","pratihan VERB","pracchid VERB","vijigrāhayiṣu","pariklam VERB","protkhan VERB","vipralap VERB","saṃjijīvayiṣu","malaprāladeśa","pratinud VERB","pravyath VERB","parikamp VERB","dadhisya VERB","pratvakṣ VERB","pariśram VERB","parikath VERB","pattraya VERB","parinind VERB","prativas VERB","tārtīyasavana","jyotayamāmaka","sampravartaka","nirvraśc VERB","paryādhā VERB","pratiduh VERB","samparityakta","pariprāp VERB","parijalp VERB","paripaṭh VERB","viparicchinna","apratidvandva","prasraṃs VERB","nirluṇṭh VERB","parisādh VERB","vyaṅgaya VERB","vikacaya VERB","pariveṣṭ VERB","uttānīkṛ VERB","pratisṛj VERB","paribhuj VERB","vipradru VERB","vyavagāh VERB","puruṣāya VERB","viśiṣṭādvaita","parivas VERB","niścikramiṣā","nididhyāsana","niśumbh VERB","tṛprāya VERB","protthā VERB","parāmṛś VERB","parispardhin","protpad VERB","vidhitsamāna","upasaṃśliṣṭa","dṛḍhaya VERB","pariśri VERB","pratvar VERB","samprabuddha","paricar VERB","paridih VERB","praluṭh VERB","paridhṛ VERB","paripad VERB","parābhū VERB","niḥṣidh VERB","parikup VERB","saṃvibhajana","paridiv VERB","parāvṛj VERB","prabādh VERB","nikrand VERB","praglai VERB","pariyat VERB","proddhṛ VERB","pariśīl VERB","nirveṣṭ VERB","vinipat VERB","pariśuṣ VERB","prativṛ VERB","dhārayitavya","viniḥsṛ VERB","bhāvayitavya","dhmāṅkṣ VERB","jagatya VERB","parāvah VERB","viniviś VERB","protsad VERB","vaitālikarṇi","pratiniviṣṭa","niḥṣvap VERB","nirdham VERB","prabhās VERB","parituṣ VERB","parivye VERB","vinihnu VERB","sampratipūjā","parāṇud VERB","praścut VERB","avyavasraṃsa","namasya VERB","kathīkṛ VERB","anabhisandhi","nirmañc VERB","pradhāv VERB","prakruś VERB","pratikṝ VERB","paripīḍ VERB","samuddharaṇa","piṭṭaya VERB","vaiśampāyana","nirbhid VERB","vyapasṛ VERB","prabhāṣ VERB","prārabh VERB","nirmajj VERB","parimṛd VERB","vyavakṝ VERB","prodyam VERB","vinirmā VERB","paridṛś VERB","pramajj VERB","nirbādh VERB","maitrāyaṇīya","niṣṭhiv VERB","parākṛṣ VERB","protsah VERB","samidhyamāna","parāvac VERB","prakvaṇ VERB","pratidā VERB","pṛtanya VERB","abhyucchraya","prasidh VERB","vikatth VERB","praṇikṣ VERB","paribhū VERB","pariśru VERB","ḍhorasamudra","abhyarhaṇīya","praghṛṣ VERB","anupravacana","avaśṛdh VERB","parāgam VERB","panasya VERB","tirasya VERB","parisru VERB","prakṣal VERB","prabhaj VERB","prayakṣ VERB","pratiyā VERB","viniyoktavya","parihas VERB","pratiyu VERB","prativiśiṣṭa","parimuṣ VERB","parimanthara","prakaṭa VERB","vyāvalg VERB","parijñā VERB","paripuṣ VERB","prakhyā VERB","viprakṛ VERB","praśvas VERB","vaiśvamānava","paritaḍ VERB","parimṛś VERB","vigrath VERB","parivṛt VERB","parāsic VERB","praghuṣ VERB","parilih VERB","prakrīḍ VERB","śaṃkarācārya","nirhras VERB","pariṇah VERB","pratyutpanna","dhiyāya VERB","alasaya VERB","prakram VERB","nirghṛṣ VERB","parihṛṣ VERB","viśvakarmīya","praṇind VERB","caitriyāyaṇa","saṃnivartana","pariviś VERB","baudhāyanīya","prakṣar VERB","parikal VERB","parisṛp VERB","pralabh VERB","dhanāya VERB","saṃdraṣṭavya","caurasyakula","parivid VERB","vipariharaṇa","paripiṣ VERB","vikramāditya","prabhuj VERB","prarakṣ VERB","pariplu VERB","nirvarṇ VERB","praccho VERB","paricṛt VERB","paritan VERB","parikrī VERB","parimṛj VERB","vilaṅgh VERB","paritap VERB","parikḷp VERB","pranard VERB","parāpat VERB","parimuc VERB","proccar VERB","niḥṣṭhā VERB","viniryā VERB","durasya VERB","pralubh VERB","paripat VERB","sampratiṣṭhā","pratilī VERB","viprahā VERB","aniyantraṇam","vyavadhāyaka","parikṛṣ VERB","nirāyam VERB","pariviṣ VERB","pronnam VERB","nirluṭh VERB","paripuṭ VERB","taulvalāyana","praghaṭ VERB","vijṛmbh VERB","mārttikāvata","vighūrṇ VERB","anavacchinna","prajalp VERB","abhyucchrita","samadhirūḍha","nirbhuj VERB","nivyadh VERB","niḥśvas VERB","parikṛt VERB","viprekṣ VERB","pariṣṭu VERB","pratiśī VERB","visphul VERB","pratisṛ VERB","pratras VERB","pariṇam VERB","saṃlikh VERB","parigaṇ VERB","paripac VERB","paridiś VERB","nibhañj VERB","tauraśravasa","nirbhaj VERB","pratisaṃkāśa","viluṇṭh VERB","pratiśṝ VERB","āśvāsanaśīla","śambākṛ VERB","ārāgaya VERB","prodvah VERB","sāmprayogika","samuccetavya","pratihu VERB","vyapekṣ VERB","dhaundhumāra","pariśap VERB","paridhā VERB","pratyutkrama","caitravāhanī","pariṣkṛ VERB","saṃchettavya","chucchundara","parihan VERB","prakath VERB","prorṇunaviṣu","parikṣi VERB","parimṛṣ VERB","vipalāy VERB","pramluc VERB","drāhyāyaṇaka","pravilī VERB","sāmayācārika","pracakṣ VERB","viniguh VERB","pratiru VERB","vyāghuṣ VERB","pratikṛ VERB","prakīrt VERB","sāṃvatsarika","prajval VERB","vicchid VERB","prodvij VERB","sampramugdha","saṃcint VERB","parivīj VERB","niṣkram VERB","pradyut VERB","paristṛ VERB","prasādh VERB","vipratipanna","viskhal VERB","nibandh VERB","vispand VERB","prasvid VERB","dhūlaya VERB","pratigṝ VERB","prakhād VERB","prajāgṛ VERB","pratyas VERB","pragrah VERB","pariram VERB","vyābhāṣ VERB","nimantr VERB","parilup VERB","prakṣud VERB","vimanth VERB","prabala VERB","pratyad VERB","parigam VERB","pradhmā VERB","prayudh VERB","samupasthita","pratyūh VERB","nirlikh VERB","nirbhās VERB","abhyamitrīṇa","vyapayā VERB","ananubhāvaka","śuśumāragiri","paryave VERB","paricud VERB","pravivrajiṣu","paryukṣ VERB","parigai VERB","kauravyāyaṇa","pariman VERB","apratidhṛṣṭa","parinirviṇṇa","saṃdarśayitṛ","pramath VERB","viniyuj VERB","parivṛj VERB","pratinī VERB","paryāhṛ VERB","praśaṃs VERB","vaiśvāvasava","pariṣiv VERB","praklid VERB","prakamp VERB","prabhid VERB","parivad VERB","śāmbharāyiṇī","paryavapanna","prapaṭh VERB","samudāharaṇa","darśayitavya","daureśravasa","samparipūrṇa","bibhakṣayiṣā","pariśiṣ VERB","viprath VERB","paripanthaka","paridah VERB","pariṣah VERB","pradhṛṣ VERB","prabudh VERB","dhūmāya VERB","samprayojita","parivah VERB","saṃhriyamāṇa","niḥkṣip VERB","pracint VERB","parimuh VERB","vighaṭṭ VERB","niyantr VERB","vikāṅkṣ VERB","dhūpaya VERB","vyāghuṭ VERB","pariṇaś VERB","parisṛj VERB","nirhrād VERB","turaṇya VERB","dhūpāya VERB","pariṣad VERB","aviśvasanīya","parigad VERB","vinikṛt VERB","pratihā VERB","pratiṣṭabdha","taviṣya VERB","nisyand VERB","parāhan VERB","pravalg VERB","taittirīyaka","pravalh VERB","parāvṛt VERB","pravikṝ VERB","duvasya VERB","pariṣic VERB","paripūj VERB","paritṛp VERB","pratyuṣ VERB","pariyaj VERB","pratark VERB","parivap VERB","dhūmaya VERB","prakṣip VERB","pragarj VERB","samākramaṇa","bhāḍitāyana","prapac VERB","avisaṃvādin","prāvṛt VERB","nirlup VERB","prahas VERB","pratyṛ VERB","parimi VERB","niśvas VERB","samucchinna","prakṣvedana","vikruś VERB","paryaṭ VERB","samutsāraka","viparilupta","praśad VERB","alaṅghanīya","samāśvāsana","vihiṃs VERB","sārasvatīya","vyavasthita","panāya VERB","nikrīḍ VERB","viluñc VERB","praśru VERB","pratiśāsana","nihrād VERB","parivyākula","vyavalokana","pratidhvani","pramṛṣ VERB","samadhigata","pratuṣ VERB","traiśaṅkava","praṇij VERB","pradhṛ VERB","niṣṭap VERB","avyabhicāra","chāndobhāṣa","tārkṣyāyaṇa","sāṃsiddhika","nibhal VERB","parāpū VERB","pratiniyata","pravij VERB","saṃniruddha","nirvlī VERB","nirākṛ VERB","nirīkṣ VERB","pralap VERB","nālāya VERB","paridṝ VERB","parādā VERB","nirvas VERB","pramṛd VERB","prapat VERB","nimajj VERB","prasnā VERB","viḍamb VERB","tairovirāma","pratipūraṇa","paridhvaṃsa","vigarj VERB","samupārjana","parākṛ VERB","nikhan VERB","anumantraṇa","pariji VERB","niryat VERB","vyavakalana","joṣayitavya","pratye VERB","abhiṣyandin","parimṛ VERB","niṣkal VERB","vitark VERB","prakṣi VERB","saṃjughukṣā","nirvac VERB","niṣpad VERB","nirdhṛ VERB","nimruc VERB","tokāya VERB","praiyaṅgava","abhyupagama","pramuṣ VERB","niścut VERB","pramud VERB","vasūya VERB","prabhṛ VERB","nibudh VERB","vicchardana","vibhās VERB","bharukaccha","pariśī VERB","prahan VERB","pramṛś VERB","nigrah VERB","anyatkāraka","prarūp VERB","audgrabhaṇa","virapś VERB","parici VERB","nikuñc VERB","pratan VERB","prajñā VERB","niścar VERB","niṣkāś VERB","pravid VERB","vicūrṇ VERB","praṇad VERB","anuvidhāyin","sauvīrāyaṇa","vilakṣ VERB","prāruh VERB","prakūj VERB","praśam VERB","niṣkuṣ VERB","praṇaś VERB","vaiyākaraṇa","saṃvardhaka","samprokṣaṇa","pramṛṇ VERB","nirvap VERB","bibhrajjiṣu","parīkṣ VERB","vyapoh VERB","parisṛ VERB","nirmuc VERB","pratyarpaṇa","vānaprastha","avaivartika","ayācitāhṛta","pratud VERB","parinirmita","prasic VERB","parivatsara","nighṛṣ VERB","prapiṣ VERB","saṃghaṭṭita","praman VERB","viśaṅk VERB","parijṝ VERB","dīkṣitāyanī","vivarṇ VERB","catvāriṃśat","vikhyā VERB","viprabuddha","viputh VERB","avaguṇṭhana","praruc VERB","traivarṣika","vipratisāra","śraddadhāna","saugandhika","niḥṣic VERB","abhisyandin","nailakaṇṭhi","prapīḍ VERB","prādhī VERB","sāmparāyika","vinyas VERB","sampratyaya","viśiśāsiṣat","vinivartita","praśās VERB","pratijīvana","niṣkrī VERB","pravep VERB","krīḍanīyaka","vigarh VERB","saṃrādhayat","asaṃvatsara","samatikrama","pravṛṣ VERB","paricyavana","tryakṣāyaṇa","prayas VERB","paridhūsara","nirṇij VERB","parikṝ VERB","pratyetavya","ābharadvasu","vipralambha","prasad VERB","parihā VERB","parivihvala","nirgam VERB","nistud VERB","bodhāyanīya","pariyā VERB","viheṭh VERB","padīkṛ VERB","nirvam VERB","vyapaviddha","anavasthita","vikhan VERB","jharjharaka","abhyuddṛṣṭa","nirdhū VERB","viṣvan VERB","vipralabdha","nikṣip VERB","pratyāpatti","pariṣū VERB","śoṇāya VERB","viśvas VERB","pracṛt VERB","nirdiś VERB","vyāvahārika","paripṝ VERB","pracit VERB","svāyambhuva","nirnaś VERB","saṃhartavya","praṇam VERB","pariṇiṃsaka","siṅgābhaṭṭa","pragal VERB","abhidhāyaka","ahirbudhnya","pracar VERB","pauṃścalīya","sāṃkhyāyana","dāsīkṛ VERB","devāya VERB","prayaj VERB","paryas VERB","śālaṅkāyana","nirvid VERB","niṣṭan VERB","pradih VERB","sāṃnipātika","nimluc VERB","praṇud VERB","paryṛṣ VERB","kārayitavya","viśikṣ VERB","abhiniviṣṭa","vyāghaṭṭana","kusurubinda","nirduh VERB","vyatiṣaṅgam","avinābhāvin","devaya VERB","pracal VERB","pramuh VERB","nirdah VERB","nirṇud VERB","pariṇī VERB","visūtr VERB","samucchrita","niveṣṭ VERB","tīraya VERB","praplu VERB","vighuṣ VERB","pravas VERB","vipratāraka","samuttejaka","vinirbhagna","sampratīkṣa","nirvyañjaka","anupalakṣya","niḥsru VERB","prahve VERB","pranṛt VERB","praduṣ VERB","parijihīrṣā","asaṃbhāvita","nijūrv VERB","saṃnibandha","vikamp VERB","samālambana","traidhātavī","pragup VERB","vimokṣ VERB","pralup VERB","traiyambaka","pratṛd VERB","samprahṛṣṭa","pravardhaka","animantrita","saṃlaṅghana","pravlī VERB","samavasarga","vyavagṛhīta","vikuñc VERB","parāśṝ VERB","niṣidh VERB","pariṣo VERB","nirbhā VERB","viglai VERB","anupalabdhi","vinibarhaṇa","paripā VERB","praśak VERB","viśraṇ VERB","vinikṝ VERB","vimajj VERB","aupānuvākya","pradīp VERB","dolāya VERB","vitras VERB","paryūh VERB","prayāc VERB","jāraya VERB","anānupūrvya","puruṣottama","vyādhū VERB","parivṛ VERB","pramṛj VERB","pratap VERB","nirviś VERB","nyāsad VERB","pramid VERB","niṣṭhā VERB","vicint VERB","niṣpat VERB","apratibodha","nirṇam VERB","pralih VERB","sampratapta","anaikāntika","parimaṇḍala","praviś VERB","nirvad VERB","viklam VERB","pragai VERB","niśliṣ VERB","vikṣar VERB","vaiyāvṛttya","avaguṇṭhita","saṃsthāpaka","samāliṅgana","viveṣṭ VERB","niṣkas VERB","vicakṣ VERB","sampraharṣa","prarud VERB","pravāh VERB","paryavadāta","pariyu VERB","dhanvantari","pravap VERB","śāyaṇḍāyana","prajan VERB","vidaṃś VERB","anabhimlāta","vyaparopaṇa","prapūj VERB","viroddhavya","prakāś VERB","prakṛt VERB","paridurbala","preṅkholana","pratam VERB","traidhātuka","pratīṣ VERB","samucchraya","niṣañj VERB","vilabh VERB","pracyu VERB","pratiharaṇa","saṃnivāraṇa","vinikṣ VERB","saṃyantavya","samprekṣaka","dūṣaya VERB","saṃnipatita","pragāh VERB","praruh VERB","kusurubindu","niṣpiṣ VERB","nirhan VERB","bhagavadīya","virañjanīya","pratikruṣṭa","saṃnivapana","prasah VERB","saṃdhukṣaṇa","paridā VERB","tairyagyona","vighaṭ VERB","samāvarjana","niṣkṛṣ VERB","praśuc VERB","pralip VERB","nirvah VERB","prakup VERB","saṃvibhakta","duḥkha VERB","pramih VERB","janiya VERB","traipakṣika","prasmṛ VERB","prakṛṣ VERB","taikṣṇāyana","paridaṃśita","māṇḍūkāyana","saṃlal VERB","parinirvṛta","vilajj VERB","parāji VERB","nisvan VERB","vikrīḍ VERB","prabhī VERB","prakal VERB","varayitavya","pravṛh VERB","pravac VERB","vidhāv VERB","parikṛ VERB","pracat VERB","nirbhṛ VERB","nirmṛj VERB","prayat VERB","visarjanīya","parimā VERB","pradah VERB","vaiśvāmitra","samavasrava","viluṭh VERB","samāvartana","samupakrama","anirākaraṇa","prapaś VERB","vidhṛṣ VERB","pragam VERB","niyudh VERB","nirvṛt VERB","saugandhikā","paripū VERB","nirudh VERB","vyavaharaṇa","pravad VERB","vinard VERB","praric VERB","praticikīrṣ","traiviṣṭapa","paridṛṃhaṇa","samprajñāta","traivargika","prajap VERB","śaubhrāyaṇa","ādhīkṛ VERB","kandalāyana","parihṛ VERB","samupayukta","niṣpīḍ VERB","adhyavasāya","nirbhū VERB","vyavaccheda","viklav VERB","pravikhyāta","pradru VERB","vinikṛ VERB","samutpatita","viceṣṭ VERB","praśuṣ VERB","pracud VERB","nikram VERB","proḍḍī VERB","pramīl VERB","samprajanya","praruj VERB","pravah VERB","prakḷp VERB","bhāgīrathī","jaigīṣavya","gārhapatya","vivad VERB","dharmiṣṭha","anuparodha","vicyu VERB","vyatimūḍha","prapṝ VERB","aparimlāna","saṃskaraṇa","vicṛt VERB","paiṭhīnasi","tāddharmya","samuccheda","pratiśraya","samprasāda","apratyakṣa","saṃjñāpana","tāpasāyani","samudānaya","traiguṇika","niṣev VERB","pratī VERB","sauvidalla","vaidharmya","vinud VERB","bhallātaka","niryā VERB","kāpiṣṭhala","nikam VERB","cikitāyana","saṃkalpaka","vaiśravaṇa","samavasthā","avivakṣita","viścakadra","saṃkīrtana","nigai VERB","bhagavanta","vilup VERB","paṭhitavya","chāndogika","nirūp VERB","niṣad VERB","vāsiṣṭhika","abhinaddha","vikṣiṇatka","niyuj VERB","vyatirikta","abhikranda","saṃdarśana","pravikarṣa","abhyantarī","stamberama","śākaṭāyana","autkaṇṭhya","abhilakṣya","prājāpatya","samutthita","prāvṛ VERB","pravrajana","paribhagna","vipan VERB","vitṛp VERB","saṃnikarṣa","jāratineya","nirmā VERB","pratṝ VERB","praśṝ VERB","sampradāna","haritālikā","niraj VERB","bhavitavya","samuddiśya","pradṝ VERB","pratipitsā","virud VERB","jaihvākāta","pautrikeya","bhagīratha","vaivasvata","abhyudgata","sammārjaka","nihve VERB","mauñjāyana","adhiṣṭhāna","parigṛddha","samprayāṇa","vinad VERB","pariśliṣṭa","vyavadhāna","vyavacchid","aupadeśika","āprītimāyu","vātsyāyana","visphoraka","vaidabhṛtī","nibṛh VERB","samutkṣepa","saṃnidhāna","bailvavana","sāṃgrāmika","saṃgrahaṇa","sammukhīna","nirdṝ VERB","sambhāvana","trairāśika","sampraṇāda","ghurughurā","vaikalpika","atiśreṣṭha","saṃtarjana","utpraveṣṭṛ","dhvartavya","nirvā VERB","vaidagdhya","nidṛś VERB","samudīraṇa","abhyadhika","sammarśana","viśas VERB","saṃghuṣita","vicchuraṇa","paripāṭala","pradātavya","dhaumāyana","bhāllaveya","samāsevana","prārd VERB","apavarjita","nigad VERB","pariraṭana","sampiṇḍita","samprakāśa","aupasvastī","nivac VERB","asaṃkhyeya","sāṃgrahaṇa","nitan VERB","vigāh VERB","vyabhicāri","vaikhānasa","ghumaghumā","saṃkathana","avidyamāna","mimanthiṣā","trayyāruṇa","saṃcūrṇana","samavasṛta","nirūh VERB","traimātura","ghuraghurā","vyāghāraṇa","dīdhī VERB","pramā VERB","bhairavīya","nirjṝ VERB","nidiś VERB","saṃskāraka","viruṣ VERB","samutthāna","vairodhaka","sautrāmaṇa","nyañc VERB","samāpādana","nitud VERB","abhyupetya","vājasaneya","dākṣāyaṇin","dhāryamāṇa","apahṛ VERB","anucchitti","parikhaṇḍa","vigal VERB","saṃvibhāga","sekandhara","niṣiv VERB","śauvastika","nikūṇ VERB","brāhmaṇaka","nivap VERB","niruh VERB","samārabdha","vikhaṇḍita","sphuramāṇa","vipramokṣa","nīrāj VERB","vinivedana","saṃvatsara","dvaitīyaka","anadhikāra","praṇiṃsita","aviśrambha","nimṛd VERB","niḥṣū VERB","sampradāya","pariklinna","nivid VERB","saṃvarṇana","prapā VERB","vyabhicāra","aparijyāni","traikakuda","mārdaṃgika","vipac VERB","vyucchitti","saṃsmāraka","nigam VERB","abhisaṃdhi","niṣṇā VERB","aprasiddha","vinivāraṇa","śleṣmātaka","nivas VERB","vikāś VERB","sābhijñāna","saṃkhādaka","śaudrāyaṇa","āśmarathya","vihasatikā","vijan VERB","vilap VERB","vipṛc VERB","vājasaneyi","vyapāśraya","samudbhūta","samudvigna","samāsādana","saṃstambha","vaiyāvṛtti","taumburava","saṃdhāraṇa","niṣkṛ VERB","cāndrāyaṇa","rāṇāyanīya","upasaṃhāra","vival VERB","samupacita","nirvṛ VERB","pratyāhāra","nimad VERB","nituś VERB","niṣic VERB","vyutkrānta","samarthana","sārasāyana","vikūj VERB","prasi VERB","vicit VERB","protsāraṇa","apayātavya","antardhāna","apavarjana","aindriyaka","apāmārjana","vaivadhika","nivah VERB","vicar VERB","ninṛt VERB","vaiśvasṛja","apratihata","pratiṣkaśa","maitrāyaṇa","prayu VERB","vipat VERB","bhāṅgāsuri","saṃgṛbhita","saṃtarpaka","sautrāmaṇī","sādhibhūta","vaiśvarūpa","nilip VERB","niśam VERB","nidhā VERB","utprekṣita","vyākarṣaṇa","samuddhata","sāṃnipātin","tapanīyaka","saṃnikṛṣṭa","āśvalāyana","praśithila","vigaṇ VERB","vipru VERB","nidah VERB","nirmi VERB","samudācāra","viprakīrṇa","tauraṃgika","vaitrakīya","saṃspardhā","pratiṣṇikā","sampravāda","saṃrañjana","vālakhilya","bhujaṃgama","jaihmākani","pratigupta","nirhṛ VERB","vyatimarśa","nigal VERB","saurabheya","vidīp VERB","āśrayaṇīya","samālambha","samupoṣaka","nikṛṣ VERB","avaṣṭambha","prodbuddha","chandasikā","vilag VERB","prabarhaṇa","vipaś VERB","vyatiṣaṅga","vaikartana","vipiś VERB","nirji VERB","bhaṭṭāraka","adhikaraṇa","vyavahārin","anubandhin","pratijñāta","asādhāraṇa","vitṛṣ VERB","niḥsṛ VERB","nimiṣ VERB","saṃvalgana","adhikarman","samāropita","vardhamāna","palāy VERB","bhāgīratha","niviś VERB","mādhyamika","paraśvadha","vaisarjana","paryutsuka","ālambāyana","praśithilī","vikūṇ VERB","kārttikeya","vipramukta","nipīḍ VERB","niśri VERB","nidhṛ VERB","virac VERB","stanayitnu","paritrasta","niṣūd VERB","madhyamika","abhidharma","ślāghanīya","samālabdha","adhiṣavaṇa","anubhāvaka","kārtavīrya","saṃvijñāna","paippalāda","protphulla","abhyantara","sānunāsika","samākṣipta","saṃsādhaka","prami VERB","samācayana","nilay VERB","pidhātavya","niyam VERB","parinyasta","samprasūta","niṣpū VERB","upalakṣaṇa","pradu VERB","jāmadagnya","mādhyamaka","parisyanda","nidhū VERB","chāndasaka","prastabdha","pratiṣṭuti","parijapita","kāṇelīmātṛ","trāyantikā","bādarāyaṇa","pratikarṣa","bhṛṅgāraka","viśvāmitra","nikaṣ VERB","praji VERB","niram VERB","vigup VERB","saṃrādhaka","gaulgulavī","madhyamaka","āpūryamāṇa","baudhāyana","pravṛñjana","samupaveśa","samarthita","samprahāra","pramṛ VERB","nārāyaṇīya","paripārśva","nivye VERB","saumanasya","vivardhana","anukampita","vicaṭ VERB","nihan VERB","pauṇḍarīka","ullaṅghita","syamantaka","vitud VERB","avarjanīya","ḍhauk VERB","sāṃvatsara","prakuthita","praṇu VERB","nidrā VERB","niḥśī VERB","ninad VERB","śāṅkhāyana","asaṃketita","nipat VERB","nimṛj VERB","dhātreyikā","vakṣyamāṇa","nikūj VERB","vipraduṣṭa","nihnu VERB","parīṣ VERB","anavadhāna","nyubj VERB","nistṝ VERB","vaiśvānara","traisamika","nimīl VERB","anadhigata","niści VERB","parāṇ VERB","abhigṛhīta","saṃnivṛtta","vipre VERB","svābhāvika","vyutpādaka","parimilana","cāturmāsya","sambhrānta","saṃjñapana","avabhāsana","maitrāyaṇī","samprasāra","kanakāvatī","pragā VERB","samārambha","vihru VERB","saṃśodhana","mārkaṇḍeya","cāturthaka","apadhvaṃsa","antarbhūta","bhāradvāja","abhivādana","pravibhāga","tānūnaptra","naimittika","vinimīlana","vardhanīya","anaparādha","dākṣiṇātya","avyapadeśa","nivṛt VERB","dundubhika","vardhāpana","arāgadveṣa","vaiśvadeva","autsargika","viṣpardhas","samudbodha","samājñapta","niras VERB","samardhaka","pratimokṣa","niṣpā VERB","vaiparītya","drāhyāyaṇa","prajū VERB","tucchīkṛta","nikṛt VERB","viśvakarma","nitam VERB","avicchinna","asāvadhāna","saṃlakṣaṇa","samprīṇana","vāraṇāvata","parās VERB","anyatastya","laṅghanīya","vical VERB","upavatsyat","naiṣadhīya","pratihiṃsā","prajṝ VERB","vāstoṣpati","bhramaraka","nirṇī VERB","taittirīya","vyaṃs VERB","ābhyantara","paripluṣṭa","niguh VERB","samupasthā","nisru VERB","vikretavya","drāghiṣṭha","saṃtyajana","upakrośana","sampraveśa","vinigamaka","protkaṇṭha","pradakṣiṇa","saṃsmaraṇa","viprakṛṣṭa","vidas VERB","prahetavya","ānuṣaṅgika","samupajāta","vinid VERB","vaibhrāja","udvaṃśīya","viśrabdha","kuṇḍalikā","tātkālika","samāsakta","anibaddha","samuccita","śaunakīya","svabhiṣṭi","dvādaśaka","baijavāpa","saṃcodaka","śraviṣṭhā","saṃdūṣaṇa","sampūraka","jāmbavatī","nimi VERB","abāndhava","sāyantana","anvāhārya","viparyaya","solluṇṭha","saṃsevana","caupayata","vinirmita","taraṃgiṇī","sādhanīya","samañjana","vayasyaka","samarpaka","anibhṛṣṭa","cikīrṣaka","prodgārin","saṃlapana","naipālīya","atharvāṇa","viproṣita","apatuṣāra","māghavata","vartamāna","sarasvati","sādharmya","antarikṣa","vijetavya","askhalita","abhimṛṣṭa","vaiyāsika","khaskhasa","gaukakṣyā","barbarīka","gavedhuka","dagh VERB","janitavya","śravaṇīya","vyapadeśa","phiṭsūtra","visarjita","sammīlana","hanumanta","aparādhin","paripāṇḍu","vyapanaya","adhirājya","anabhyāsa","samāvṛtta","vidā VERB","praviddha","saṃdugdha","atikrānta","anuśatika","saṃsthiti","sampratti","vetrakīya","ārambhaṇa","kiṣkindha","bhiṣāyaka","kāraskara","sāṃśayika","upādhyāya","nihṛ VERB","nañjarāja","saubhāgya","bhedanīya","aparyāpta","śaiśirīya","bodhāyana","sammūrcha","prapavaṇa","praphulla","adhyayana","bhayānaka","samanuṣya","saṃśliṣṭa","nikṛ VERB","bhaviṣyat","brahmaṇya","vyatikara","śuśrūṣaka","kātyāyanī","kaiśoraka","saṃsthāna","vikṛttikā","vivarjaka","śraiṣṭhya","maṇḍalaka","pravicaya","nici VERB","rirakṣiṣā","prāvṛṣika","samanvaya","ākhaṇḍala","anucaraṇa","piṭharaka","jāradgava","abhimukhī","karaṇḍaka","avaccheda","prāś VERB","prār VERB","nārasiṃha","bādhayitṛ","avibhakta","vibhedaka","udāharaṇa","vyākulita","parimanda","vismaraṇa","saṃnipāta","maudanika","prakoṣṭha","aśvastana","upariṣṭāl","dadhittha","bhagavatī","samādhāna","ācchādana","socchvāsa","sāmarthya","vāsantaka","bhāgavata","pātañjala","mucukunda","maṃhiṣṭha","aparājita","samutpāda","samuccaya","saṃrabdha","paulastya","vaiyāghra","khāṇḍikya","upodghāta","apaśālīna","adhimātra","saṃvṛddha","anuvācana","devitavya","mañjiṣṭhā","pathikāya","prāyaṇīya","vitaṇḍaka","varivasyā","dārṣṭānta","samāśraya","bhraṣṭaka","anāyatana","paryākula","śākuntala","upabhukta","vaikuṇṭha","gāṇapatya","virūkṣaṇa","abhipatti","avabhṛtha","vyutthāna","vidharaṇa","vaināśika","saṃyavana","taikāyana","ānṛśaṃsya","asaṃjñika","bhāgavatī","śyāmalaka","trailiṅga","anāsādita","vyavasāya","upākarman","vibhīṣaṇa","piṅgalaka","vijñāpaka","śrūyamāṇa","vipramoha","nimittaka","vidyamāna","vaidhavya","abhimukha","samākarṣa","mandāraka","śarabhoji","kādambarī","ḍāmbhiṭṭa","jīvitavya","avacanīya","niśo VERB","vibhīṣaka","damayantī","nyas VERB","viniścita","abhibhūti","adhiśiras","tañc VERB","viskanttṛ","lobhanīya","pārayiṣṇu","samutpāṭa","nyud VERB","abhidheya","vidhvaṃsa","pāścāttya","viparyāsa","viprāpaṇa","tāmbūlika","nartayitṛ","pragadita","pratihāra","samāsaṅga","saṃdīpaka","prāv VERB","tārtīyīka","ujjvalita","apinaddha","kārṣāpaṇa","saṃvapana","samudvaha","nirādiṣṭa","upabhogya","apradhāna","abhyāhita","vaiśeṣika","atiprāṇam","asaṃdheya","tṛṇāmalla","kālpanika","abhijñāna","pravyakta","upariṣṭāt","adhivāsin","vairocana","abhyātāna","saṃsparśa","parīndana","samāmnāta","taṇḍulika","adhirūḍha","sārasvata","aniṣpanna","sapiṇḍana","pratyakṣī","gharghara","daṃṣṭrika","śvāphalka","bharaṭaka","lākṣaṇika","prarādhas","samājñāta","vaināyaka","vibhraṣṭa","vilubhita","samāśleṣa","sampādaka","sāvadhāna","nistabdha","vyatireka","sundarikā","sthaviman","caiṭayata","viṣkabdha","paryeṣaṇa","ubhayataḥ","nihā VERB","trapiṣṭha","tāmrāyaṇa","adhimitra","sādyaskra","abhimānin","parighāta","anupākṛta","jijñāsana","viyā VERB","saṃrambha","upalabdhi","śiṃśumāra","parimīḍha","vikurvaṇa","puṇḍarīka","kautūhala","ayātayāma","traigarta","samāmnāya","tard VERB","upadeśana","jrayasāna","vaideśika","saṃdṛbdha","avasādana","avataraṇa","vyutthita","avibhājya","anupahata","vikrośana","abhipāṇḍu","apratyaya","bhojanīya","nitṝ VERB","saṃkṣipta","saikayata","saṃnihita","apakrānta","sādhāraṇī","vairāṇaka","naipālika","lopāmudrā","khāḍāyana","vaiklavya","saṃniveśa","niśṝ VERB","vicchinna","parivatsa","saṃtāḍana","prapharvī","cañcarīka","abhyamana","vaitālika","saṃkhyāta","viprayāṇa","kuddālaka","chagalaka","pare VERB","anuśāsana","sāhaṃkāra","abhujiṣya","saṃnahana","dhyātavya","anuṣṭhāna","kauṣītaki","mairāvaṇa","vinirgata","bhrātṛvya","varṣiṣṭha","antargata","rasyamāna","samunnaya","ciñcāṭaka","vaihāyasa","apariṇāma","parikṣata","samañjasa","vyavasthā","aprakampa","upariṣṭāj","tadriyañc","śithilita","tiraścīna","bhaiṣajya","sāntarāya","nime VERB","sopāśraya","uddhāraka","pratiśīta","paribodha","prāptavya","prajīvana","jugupsita","saṃdarbha","aindrāgna","anuddhṛta","pāraskara","preṅkhola","anistīrṇa","samanujñā","nilī VERB","sāmudraka","kiṅkiṇīka","preṅkhaṇa","arundhatī","saṃdigdha","vālikājya","śāṃtanava","jāṃhāgira","āhavanīya","dauṣyanta","vyatireki","avaruddha","samārgaṇa","bhūyiṣṭha","sambhakta","stambhita","viṣkambha","niṣkambha","saṃnivāsa","adhimāṃsa","samunnada","pratīcīna","ghurghura","niyā VERB","niśi VERB","śāṭyāyana","paryuṣaṇa","kalyāṇaka","parāñcana","prasthita","āpastamba","ālokanīya","dakṣiṇāhi","anurodhin","bṛhaspati","mātuluṅga","gaṇḍolaka","viśrambha","nirṛ VERB","cikitsita","akaniṣṭha","sanisrasa","paripiṅga","saṃnaddha","saṃnodana","nyṛṣ VERB","viśodhana","abhidhāna","vaitathya","nipṝ VERB","samarpaṇa","ninī VERB","pravidāra","saṃsiddha","avalokita","graiṣmika","dhammilla","alaṅghita","vibubhūṣā","saṃsūcaka","lāṅgalaka","asecanaka","ānumānika","bhartsaka","sampādana","vyākaraṇa","anivartin","samparāya","sampādita","viniścaya","vaicitrya","kaumārika","paurastya","vaidarbha","adhyāpaka","kaustubha","akhaṇḍita","cintayāna","trailokya","kāśmīrika","upasthita","varūthinī","saṃyojaka","vaimānika","śraddheya","saṃspṛṣṭa","apaninīṣā","upariṣṭād","vyāpāraṇa","sphuliṅga","vārṣāhara","samudyama","saṃketaka","niyu VERB","ātharvaṇa","śakuntalā","karkandhu","niṣo VERB","apaviddha","asamīkṣya","sthaṇḍile","gāndharva","baijavāpi","saṃvadana","vibhūṣaṇa","paraspara","kaimutika","uddyotana","saṃvasati","anājñapta","herambaka","daivākari","nigṝ VERB","aprayukta","vyatipāta","abhiṣaṅga","vārddhaka","vismāpaka","apramatta","pravacana","nimā VERB","vilū VERB","vyākhyāna","saṃgṛhīta","jamadagni","dāṇḍāyana","asaṃskṛta","prabhadra","sarasvatī","viprakāra","pipatiṣat","samprāpta","saṃkrānti","pradyumna","ādaraṇīya","vaikārika","valantikā","parī VERB","śaśāṇḍuli","saṃśuddha","vyākhyāta","gulugudhā","abhiśasti","kārṣmarya","gaḍḍālikā","kṣapaṇaka","rāthītara","vyutkrama","vaitaraṇī","nidhyapti","pariṣaṇḍa","taṇḍulīya","saṃgopana","ācchādaka","kamaṇḍalu","darśanīyā","samāśrita","darśanīya","siddhānta","kalaviṅka","pravṛddha","pratiṣṭhā","abhimanyu","samāpatti","vibhrānta","prakamana","drāghiman","gandharva","upadraṣṭṛ","vyavasita","samadhika","chalitaka","karkaṭaka","nidā VERB","saṃruddha","samarcaka","saṃghaṭṭa","lavitavya","audumbara","aparāddha","upākaraṇa","vārddhuṣa","dhaurtaka","ānantarya","pratyakṣa","vyapākṛta","maṇḍalita","saṃgharṣa","antarhita","nirvyūḍha","prārambha","upakaraṇa","saṃkliṣṭa","pramāpaṇa","saurāṣṭra","drāvayāṇa","kapiñjala","māṅkṣavya","tasthivas","yuvanāśva","anunāsika","saṃkṣobha","adhikārin","gārutmata","samavāpta","vidhavana","adhyardha","vaidarbhī","jāmbūnada","amātsarya","upanagara","kādācitka","grahaṇīya","tūrvayāṇa","abhyudaya","abhyudita","prahelaka","sambaddha","bhrājathu","anutpatti","sānukrośa","spṛhayālu","vicetavya","prativīta","sāvadhānī","viprayoga","vyutpatti","upanayana","anivedita","vyākṣipta","krīḍanaka","aprastuta","dvitīyika","upadigdha","traividya","sāṃnidhya","sambhrama","samavatta","samedhana","kastūrikā","viṣṭambha","vipralaya","pauruṣeya","sānandūra","saṃkalita","caitayata","apakaṣāya","vaikayata","saṃniyoga","saṃnyāsin","laṅkāpikā","samuddeśa","vipralopa","samunnata","gavīdhuka","śāradvatī","praphulta","samuccāra","jyut VERB","samutsāha","utsarjana","svāyambhū","saudharma","saṃropaṇa","vidarśanā","vyapanīta","kātyāyana","dākṣāyaṇa","dvādaśika","saṃkranda","aparimita","anadhyāya","saidhrika","mādhavīya","chāndogya","karṇikāra","prāghūrṇa","makaranda","patañjali","unmanaska","ubhayataś","nipā VERB","prayojana","caṇḍālikā","amaraṇīya","pārṣadaka","asamartha","upalabdha","karkoṭaka","śrāvaṇikā","saṃtrasta","sambandha","jaiminīya","saṃnyasta","saundarya","vijijñāsā","jaraṇiprā","sāmudrika","sopādhika","vijihīrṣā","lāṭyāyana","pauṣpiñji","tyaktavya","sthāpatya","karṇāṭaka","aprakḷpta","raivatika","upakāraka","ākiṃcanya","bhaviṣyad","spṛhaṇīya","pratihita","ubhayatas","saurabhya","saṃhanana","bhrājiṣṇu","ghargharā","upasthāna","viśabdana","traiphala","anuvartin","abhyardha","vidharman","vicarcikā","śāśvatika","saṃsthita","nivṛ VERB","vidhvasta","traivarṇa","sthaṇḍila","samutsuka","udghāṭita","malimluca","ārtabhāga","samantrin","nārāśaṃsa","aniruddha","rābhasika","cikrīḍiṣā","viṣṭabdha","abhikrama","saindhava","sādhāraṇa","sambandhi","vailakṣya","prombhaṇa","sambhinna","uccitraṇa","pravayaṇa","kānthakya","bubhūṣaka","āvasathya","stambhana","anārabhya","prasthāna","śarmiṣṭhā","saṃrāddha","vyavahāra","lauhitya","atirātra","saṃsārin","tṛṇ VERB","pakṣmala","visphāra","saṃrakṣa","prakraya","sambhoja","vaibhāra","anubimba","sāṣṭāṅga","yantrita","pūyamāna","vairāgya","jaṅghāla","kuṇṭhita","vinamana","cicchuka","vimṛdita","avipakva","jātīyaka","hyastana","vaidhṛti","samprati","māṇavaka","ajyeṣṭha","bailvala","tākṣaṇya","khākhasa","mantriṇī","kalalaja","rohitaka","jānapada","naudhasa","prāktana","samācara","sammarda","jambhīra","mumuṣiṣu","samartha","jighṛkṣu","kroṣṭuka","draḍhika","kapardin","lambhita","pipīlikā","jānakīya","viparīta","yajamāna","viniyama","prakāṇḍa","bhaṭṭāra","maidhāva","saṃvarga","autsukya","vispaṣṭa","dhvasman","saṃnyāsa","anāsrava","gandhika","ucchrita","vārttāka","saṃsṛṣṭa","lalāmaka","avināśin","samāveśa","āvartana","ucchraya","vicakila","dhvāṅkṣa","dhavitra","priyaṅgu","sammanas","purastāj","vivasvat","saṃśleṣa","tārukṣya","abhakṣya","pipītaka","avidhāna","ucchiṣṭa","aśrāddha","avalipta","varūthya","kṣetriya","śāmbhava","anujīvin","maitreya","māṅgalya","kojāgara","saṃskṛta","dhārayat","sammiśra","hṛdayālu","brahmāṇī","samādāna","vaikalya","baddhaka","sopānaka","vaidyuta","kāpuruṣa","anapatya","abhirāma","aupāsana","vopadeva","mārakata","anantara","anuttara","sauptika","abhimata","candrikā","utkalikā","anavekṣa","juhurāṇa","sendriya","anumṛgya","abhijāta","nyṛ VERB","anudātta","avataṃsa","anulipta","vaipulya","kutūhala","unmocana","kṛpāyita","pūlāsaka","saṃkleśa","bharaṇya","sauvaśva","āstaraṇa","atirājan","vaimūlya","apasavya","prasnuta","vānavāsī","tārāyaṇa","vibhinna","hairaṇya","āśvayuja","gāndhāri","āraṇyaka","traivaṇa","samākula","panthaka","sampriya","ābharaṇa","kārttika","asaṃgata","saṃsikta","vanīyaka","caturthī","visphura","bandhana","vāsudeva","aparādha","samāvāsa","māṇḍavya","prabhūta","soṣyantī","śvastana","chidrita","prapanna","niryukta","maṇittha","prapañca","sarvathā","adhyagni","pratīkṣa","adhyātma","bhāllavi","prastāva","nārāyaṇa","ālambana","avakīrṇa","praghasa","adhvānta","saṃkarṣa","mastiṣka","nāradīya","ahiraṇya","śāstrīya","śāṇḍilya","gardabhī","samāsana","virāddha","kuṭikuṭī","viśuddha","prahlāda","bibhitsā","anutsuka","anugraha","baliṣṭha","bhujaṃga","sambhāṣa","saṃstāra","bhagavad","pramṛgam","upakrama","rājīvinī","śāmbhara","saṃsnāta","upakārin","visphoṭa","vaicitra","kāṭhinya","dhariman","kartavya","mārkaṇḍa","visūcana","abhicāra","prabāhuk","ubhayato","anurādha","vicicīṣā","khañjana","vilasana","samprīta","anurāgin","uttarīya","marakata","audārika","vyāvṛtta","samāhita","maithuna","upadhāna","ambarīṣa","daridrat","baindavi","vispaṣṭī","sāmprata","avimukta","śvayathu","pauṣadha","uḍḍāmara","bahiṣṭāt","sarvatra","vyākrośa","brāhmaṇi","kamanīya","saṃsmṛta","amṛnmaya","pavamāna","kumbhinī","ujjihāna","saṃvyāya","paiṅgala","dākṣiṇya","saṃyukta","vidūṣaka","bābhrava","avijñāta","avagraha","śrīraṅga","prabhṛta","sphoṭita","svārājya","mimaṅkṣā","anīśvara","apayaśas","dhaumata","śāstrita","gopanīya","nediṣṭha","daiṣṭika","anudvega","autathya","kvathita","mārtaṇḍa","utkuṭaka","saṃjñikā","samādara","gumphana","samanīka","abhiṣeka","adhipati","samāropa","akṣobhya","viśeṣaṇa","pañcāśad","kharjūrī","anyedyus","abrahman","upabhoga","aikadhya","bhauliki","apaśabda","pratijñā","dharṇasa","gambhīra","utkrānta","śarmaṇya","śāradīya","halahalā","apakṛṣṭa","vyāsajya","upapatti","canasita","praśiṣṭa","sanātana","naiṣadha","prastara","pradarpa","varuṇānī","prabodha","samāloca","abhijana","āmayāvin","phalgunī","dundubhi","asaṃtoṣa","pariyoga","momahaṇa","anṛśaṃsa","pradhāna","taruṣyat","visphuṭa","sāvayava","saṃtapta","prayukta","bhīṣmaka","adhivāsa","manthāna","vivecaka","saṃśraya","avipluta","manthara","vasiṣṭha","jāṭāsuri","abalīyas","atirikta","tīm VERB","auddhava","samṛddha","pravarga","prabhāna","dhruvaka","kauṭilya","vyāmiśra","abhimāna","javanikā","vyāvarta","mantraṇa","laghīyas","anuṣṭubh","taralita","sparśana","kaimutya","tāy VERB","prasvāpa","aśvattha","pradarśa","vidradhi","sinīvālī","kakkhaṭa","bhārgava","karmaṇya","saṃsakta","bhāsvara","anapekṣa","viniyoga","sthapuṭa","draupadī","samāloka","apāṅktya","nidhruva","abhinīla","maithilī","prathita","vyāmṛṣṭa","varcaska","saujanya","aupayika","āpiṅgala","vaimātra","phiraṅga","cikitvit","anuyāyin","aiṣukāri","praharṣa","saṃśānta","vāsukeya","apramāṇa","vibandha","nirvṛṣṭa","vyānamra","dhāmārga","vibhakti","kusumita","chardana","patsutas","bhramara","pārāvata","bubhukṣā","viklitti","dhyuṣita","jñaptika","tāḍanīya","kapittha","krākacya","saṃvidhā","pipīlika","prasruta","saṃgrāma","khaṇḍana","amadyapa","purastān","āsañjana","upasarga","kṛkavāku","vyādīrṇa","anārogya","sarvataḥ","prahrāda","śikhaṇḍi","prekṣaka","ṣāḍguṇya","akhkhala","candraka","vaibādha","sthavira","āmāvāsya","saṃsrāva","adyatana","paridīna","sāmrājya","śauṇḍika","kausalyā","tagaraka","kumārila","vidarbha","nidigdha","viccheda","rāmāyaṇa","prasupta","abhīkṣṇa","bāndhava","anusvāra","dvayāvin","vyāghāta","chardikā","anarghya","śikhaṇḍa","apāśraya","vikrānta","sambhūta","atyayika","dhattūra","upavastṛ","gabhasti","bhallāla","karambha","nandayat","kairavin","apakrama","vidagdha","prenvana","vibuddha","picchala","pracaṇḍa","vyañjaka","samudāya","puraṃdhi","jāgarūka","vyākīrṇa","acchinna","vilocana","audgātra","dreṣkāṇa","saṃvyūha","devakīya","tāttvika","bhrāmaka","upaśānta","khaṇḍita","saṃghāṭa","uḍumbara","laiṅgika","sampatti","aitareya","anuśāsin","caitanya","pramatta","sphuṭita","challita","virecaka","bhallaka","saṃśuṣka","mādhyama","bhairavī","pratyāya","ārambaṇa","kṛkalāsa","avakṛṣṭa","vardhaki","avatīrṇa","gaukakṣī","bhramaṇa","vistīrṇa","vairūpya","praśākha","asthāyin","āvarjana","tādrūpya","sāvaraṇa","anūrdhva","jṛmbhita","uddālaka","pradhana","avatapta","syandana","mradiman","hālāhala","rājakīya","phakkikā","bailvaka","tīrthaka","vāsiṣṭha","samavāyi","pralobha","prasvana","jāgaraṇa","sāpiṇḍya","vaiḍūrya","nārāyaṇī","vicetana","vārāṇasī","abhyātma","anuvakra","aśithila","daviṣṭha","sāṃvarta","prathama","viṣṭabha","paryupta","saṃsaṅga","adhyūḍha","sambhūya","pattrikā","sāvaśeṣa","stobhana","saṃyodha","anāpluta","saṃśapta","saṃgrāha","kumbhīka","tapanīya","prāghuṇa","saṃskāra","sambhāra","tīkṣṇaka","kṣullaka","vallabha","prasabha","apidhāna","kālakūṭa","upadeṣṭṛ","grabhaṇa","aniṣkṛta","anuśaṃsa","apnavāna","utprekṣā","visūraṇa","āyudhīya","saṃjayat","ramaṇīya","sambādha","nakṣatra","phuṭṭaka","saṃghaṭa","utkaṭikā","avāntara","avyāpaka","jaitriya","saṃśruta","pāśupata","dambholi","caṭacaṭā","avabhāsa","dahanīya","kandarpa","astabdha","saṃsveda","tan VERB","upabhṛta","uṇḍeraka","kambalin","sāgarikā","saṃdhāya","draviṇas","vinimeṣa","pradyota","alaukika","sotprāsa","jambhana","apavṛtta","saṃkīrṇa","triṃśati","chemaṇḍa","bhadanta","kharjūra","sampāṭha","gharṣaṇa","dhānuṣka","adhyuṣṭa","krandana","pramlāna","aindriya","viśvataś","avikriya","upagūḍha","vṛttānta","vaṭāraka","asaṃyoga","bandhura","abhijāti","saṃsrava","aprajana","pranaṣṭa","phālguna","uccāraṇa","mālavaka","vyavahṛt","lakṣmaṇa","saṃgupta","bhoṃsala","yājñikya","ubhayata","maithila","śikhaṇḍī","anirukta","lāñchana","pinaddha","sadātana","vacanīya","saṃdhita","sampreṣa","vardhana","saṃgraha","abhisāra","maudgali","kalevara","cur VERB","samādeśa","virocana","pāraśava","anigraha","dhenuṣyā","nirghoṣa","bībhatsa","vāyavīya","bhāṇḍāra","sphaṭika","anekānta","kātantra","dakṣiṇāt","vibhakta","samāsita","samāgama","apakarṣa","saṃdaṃśa","vaidyaka","pañcāśac","prāntara","sraughnī","acākrika","aiśvarya","vilāpana","prabhāta","prasveda","śuśulūka","kumārikā","agṛbhīta","vaibhava","khalvāṭa","saukṣmya","vyañjana","marīyami","saṃkṣaya","vaidhṛta","utpatāka","puṅkhita","asaṃmata","jīvāpita","anuvaṃśa","ānukūlya","sāhasika","tuj VERB","avitatha","sindhura","saurājya","tapiṣṭha","nirāhava","saṃveṣṭa","brāhmaṇī","asākṣika","viśeṣaka","vandhura","utkārikā","kaṭolaka","saṃdiṣṭa","bandhuka","śambhala","udvejana","pārthiva","āgrayaṇa","saṃjalpa","kṣudraka","manmatha","gāndhāra","saubhari","pariṣeṇa","śṛṅkhalā","bhikṣuka","piśācaka","āliṅgita","maitreyī","potalaka","saṃtrāsa","ucchuṣma","parisraj","sthāpita","saṃyamin","brāhmaṇa","upagupta","tūtujāna","sampanna","anuttama","śiṅghaṇa","vikaraṇa","badarikā","asaṃyata","vāvadūka","apramāda","prastotṛ","samāhāra","vyākṣepa","anāyatta","āpāṇḍura","vināyaka","nirghāta","saṃśrita","prastira","soddhāra","mānavīya","praśasta","aśvatara","avaśyāya","samṛddhi","spārśana","upakanyā","guluccha","ākheṭaka","viśeṣita","sthāvara","variṣṭha","upapluta","śṛṅkhala","anvartha","saṃsarpa","viprakṛt","prapyāta","kuṭumbin","anutsāha","avahāsya","bhikṣukī","avijñāna","vaktavya","māndhātṛ","haritaka","mātsyaka","saṃvṛtta","nāciketa","jāgarita","dharitrī","bandhūka","vikṣobha","prasarpa","nighaṇṭa","bandhula","praghaṇa","dhṛṣṭaka","paryagni","bhallāṭa","sāṃkāśya","viśvasta","sambhaja","edhamāna","indīvara","saṃrūḍha","sāmayika","yāpanīya","pārāpata","dhvānita","adhikāra","vimocaka","tul VERB","sampādam","animitta","saṃkrāma","trillaka","prāñjali","viśuddhi","dad VERB","samāgata","skhalita","laugākṣi","akiñcana","sammūḍha","anupūrva","kisalaya","avitṛpta","bhaṅgura","pāṅgulya","vārṣṇeya","tṛtīyaka","varāṭaka","viniyata","anyatara","vihāpita","lūyamāna","samprada","niṣpanda","dhārṣṭya","sambheda","praveṣṭa","vipādana","niṣṭhura","tādāyani","pratigha","sammukha","ulūkhala","chattrin","caitraka","khaṇḍaka","vijayaka","vinaśana","jaghanya","phalguna","saṃharṣa","apavitra","anavānam","vaiṣṇava","upaśāyin","yaviṣṭha","chinnaka","nirjhara","pramiyam","sphāṭika","sauśruta","parijana","rurudiṣā","paryāpta","adhvaryu","prastuta","asahiṣṇu","vijñapta","viśvatas","anvācaya","saṃvarta","purastāl","āṅgirasa","uddeśaka","chāndasa","upaniṣad","nārikela","saṃkrama","adhikṛta","saṃjñāta","mauktika","samīraṇa","chedyaka","svastika","sampluta","kāruṇika","prasakta","unnayana","kaniṣṭha","parjanya","śīrṣakti","bhāṇḍila","skandaka","vedāntin","taṭataṭa","gandhaka","saṃtuṣṭa","sārthaka","vigṛhīta","sambhava","aṅgāraka","jur VERB","saṃhrāda","saubhaga","vaniṣṭhu","alpiṣṭha","saṃdhiga","āḍambara","saṃkalpa","dhvasani","caturtha","protkaṭa","vyāpanna","pramukta","haritāla","āñjaneya","calācala","mādhvīka","sāriṣṭha","ākhanika","dharṣaṇa","sambhara","prasnava","prasrava","pramokṣa","parihava","avamānin","viropaṇa","anuvādya","malabāra","bailvaja","nepathya","pāṇḍitya","saṃkaṣṭa","vibhaṅga","mṛṇālikā","asaṃcaya","purātana","pralamba","tandrālu","saṃvedya","saṃvigna","dyu VERB","dhmāpana","sāṃkarya","ducchunā","kaiṭabha","kauṅkaṇa","nikumbha","sambhṛta","avayavin","saṃdṛṣṭi","mukulita","māṇḍūkya","nāḍāyana","anutpāda","tāraṇeya","sākāṅkṣa","bhallaṭa","śunāsīra","prayogin","vipāśana","paiśunya","saṃyatin","saṃkḷpta","bhagaval","chandoma","prapatha","viṭṭhala","sauparṇa","visraṃsa","masṛṇita","mādhurya","vikṣipta","samasana","samākhyā","abhirūpa","bhāṇḍita","bhagavat","parikṛśa","saṃtvarā","kaivalya","tuṣ VERB","saṃvṛkta","viklinna","saṃhṛṣṭa","saṃrakta","śrāvayat","mādhavya","śākunika","manīṣita","parimala","auḍāyana","pañcāśat","anunnata","sajātīya","kākatīya","anumārga","anukrośa","pramukha","anāstika","prahṛṣṭa","tejiṣṭha","sopahāsa","prasṛṣṭa","lambhana","tvādatta","praviṣṭa","dhyāmala","prapatti","kaunteya","vārttika","prabhava","sāraṇika","bhairava","saṃstara","phālgunī","bhaviṣya","taitikṣa","aṅguṣṭha","upayogin","śārīraka","abhimāti","vastavya","saṃstava","jambhala","aprameya","śauṇḍīra","jālakita","khāṇḍava","avimarśa","pratyaya","duḥkhita","kuvalaya","anubhava","vipraśna","vivṛddha","manthana","āpyāyana","saṃhantṛ","saṃjñāna","anuvākyā","bhrāṣṭra","paryaṅka","viṣayaka","vibhindu","vikrānti","sādhvasa","prekṣita","avaskara","samiddha","vijigīṣa","prasarga","vyañjita","khaṇḍika","sphurita","śaṅkhinī","ṭal VERB","parakīya","tātparya","pratamām","tamālinī","āpekṣika","upalekha","cipiṭaka","paripaṇa","aravinda","viniveśa","samaśana","sāvakāśa","acchidra","kaivarta","bhallūka","draupada","tantraka","picchila","saṃdhṛta","tāpanīya","sampūrṇa","abhyarṇa","savanīya","vyavadhā","samāroha","pacelima","bhujiṣya","samaveta","vaiśākha","taittira","kūṣmāṇḍa","tāvatika","pṛṣṭhaka","apacāyin","bhaṭṭoji","vilulita","sampṛkta","spardhya","tuṇḍibha","pravarta","alakṣita","anurakta","avibhāga","ṭiṭṭibha","śamayitṛ","bhagavan","adarśana","garbhiṇī","vyālamba","kamalinī","abhinava","paippala","bubhutsā","vyāsaṅga","kharparī","avadhāna","sārameya","kāpileya","saṃkṣepa","bandhaka","vātsalya","caṅkrama","visrasta","traivṛta","vyastikā","upapakṣa","taivraka","phañjikā","aprasava","sambodha","atarkita","vibhrama","parihrut","sauhārda","viṣūcīna","sāścarya","āmuṣmika","pralaghu","kharjura","saṃcārin","maṅgalya","avadhūta","praśaṭha","chāndoga","bhāṇḍīra","udbuddha","saṃdaṣṭa","vyatyaya","laṅghana","svadhiti","sthāpana","ādhāyaka","samāhṛta","anavadya","praśraya","divātana","pramātha","paryanta","padanīya","sthairya","bhauriki","mahanīya","sambhoga","saṃdhinī","ṣoḍaśaka","madhyama","nārakika","mīramīrā","saṃdhāna","kumudinī","utthāyin","ayugapad","saṃghāta","cauḍikya","samudita","kumbhaka","parācīna","uttoraṇa","turāyaṇa","purastād","śāmbhavī","avarodha","viśrānti","vaiṣamya","traipura","mandayat","uparodha","purastāt","viśrānta","bhañjaka","viyojana","avagāḍha","sarvataś","dhārmika","apavarga","niḥṣyand","adakṣiṇa","āvaśyaka","abhiyoga","cāmīkara","śocanīya","garbhita","poṣayitṛ","saṃśrāva","samavāya","nānāndra","prastāra","vyatyāsa","saṃnidhi","adhastāt","prahasta","vāṇijaka","prasaṅga","darbhaka","śakaṭāra","pauṣkara","saṃśabda","kumbhīra","kabandha","anubhūti","harītakī","parasmai","kusumbha","śayanīya","kañcukin","pārāśara","saṃkrīḍa","viṣāsahi","saṃtamas","abhihita","padātika","kṣatriya","yiyaviṣā","saṃsarga","śrotriya","saṃghoṣa","rājamāna","nāgarika","puṭakinī","sidhrakā","anāvṛtti","ārādhana","saṃjvara","sāṃnāyya","utkaṇṭha","pāṇinīya","vraścana","samparka","viṣyanda","sauvarṇa","samāhara","praśiṣya","chandaka","āmrātaka","samīcīna","dauhitra","sammukhī","vinihita","vijagdha","luṇṭhāka","kārttikī","sāttvika","viśaraṇa","amanuṣya","nikharva","bhagavac","abhiśāpa","pāpiṣṭha","vaṅkhara","viśliṣṭa","asnigdha","saṃrodha","bubhūrṣā","nālikera","sthapuṭī","vimukhin","upahāsya","gardabha","vedanīya","saṃstuta","prāñjala","vibaddha","saṃtyāga","saṃśrava","viruddha","saṃlaya","cālukya","pravīta","asevita","vyākośa","kautuki","viṭaṅka","kuṇḍala","vyaveta","akhedin","niḥṣidh","prayāja","saṃhati","gāṅgeya","saṃveda","proṣita","utkarṣa","dvārakā","samādhi","avyatha","vibhrāj","sarvadā","sādhaka","saṃkala","agaṇita","varṇita","saṃyāta","dravitṛ","cātvāla","saṃkoca","hanumad","kṣurikā","baiḍāla","śramaṇa","animiṣa","dakṣiṇa","śiṃśapā","vyāhāra","pañjikā","sādhana","nipaṭha","cārvāka","pudgala","lekhana","śarkarī","śāṇḍilī","vāyavya","virādha","aśāstra","pippali","vyāpāda","hillāja","tamisra","kauleya","sammoda","pravrāj","drumiṇī","pañcāla","vihāyas","unnamra","darśita","maranda","pravāka","muṇḍana","asphuṭa","upagata","abhramu","puñjika","madgura","śaunaka","sāṃkhya","kastūri","budbuda","priyāla","akhaṇḍa","poṣadha","mārkaṭa","vibhāṣā","utthāna","matkuṇa","dāṇḍika","anāgata","āhanana","vibudha","apārtha","abuddhi","sadaṃśa","avahita","sāṃhita","vāstava","āsvādya","sānanda","śreṇika","vighana","preṅkha","mithuna","kaṭhina","niryāma","vidyota","vidrava","viśrama","aniśita","cakraka","dabhīti","vitaram","piṇḍāra","saṃtāna","adabdha","kuraṅga","saṃkāśa","kubjikā","vidheya","putrikā","bharaṇī","aspanda","sāpekṣa","darśata","kathita","udbhāsa","saṃśara","nisarga","ḍaṅgara","araṅgin","viṣayin","gutsaka","karkaṭa","gautama","saṃgīta","talpana","śyāmala","mudgara","sāmātya","gṛbhīta","akhyāti","yaugika","prabala","pṛthivi","apūruṣa","vipakṣa","uttīrṇa","sahasra","upadeśa","caṇḍikā","asthāna","apathya","śaṅkulā","upapada","jīvanti","śūrpaka","upacāra","rākṣasa","visarga","upāsaka","abhagna","seśvara","samasyā","sauvīra","mudrita","nikāṇam","prasāda","yakṣiṇī","cāturya","śithilī","ṭaṃkāra","kanduka","praṇaya","preṣṭha","paryetṛ","aparvan","adhyāya","cintita","apagata","anukāma","kadamba","chāgeya","chucchu","sphūrti","parṣaṇi","varatrā","upacita","rakṣita","pralaya","prahata","avārita","avighna","sampāti","prakaṭa","samāvac","prāṇana","saṃcita","bhṛtaka","anucita","yajñiya","śyāmalī","jāṇḍaka","grahaṇa","alabdha","saṃsthā","gahvara","virodha","pārṣada","sāyudha","khadira","anyaṅga","muṣṭikā","paṭhana","tintiḍī","palvala","parīpsā","yāciṣṇu","kanīyas","praguṇī","vedānta","sammita","jhañjhā","prāvṛta","abhibhā","dharuṇa","saṃhita","jaimani","viṣṭāra","vyāmoha","vyasana","kauṇapa","viṃśaty","avakāśa","vidhavā","mañjarī","mahlaṇa","ślāghya","kalpaka","atuhina","abhijña","granthi","ghaṭika","nimbūka","dārṣada","parṇala","upahāra","jaṅgala","vimarda","jalpitṛ","pṛṣṭhya","pramāṇa","aviddha","barkara","ācarita","saṃsāra","hiḍimbā","vañjula","asādhya","uddhama","svācāra","śobhana","aucitya","anargha","dakṣiṇā","pithaya","prajānā","tittiri","rolamba","avamata","vidheyī","avicala","kaṅgunī","dharaṇī","raumaka","asamāna","auṣadha","agharma","vibādha","akṣetra","saṃjaya","sampūjā","avatāra","aniyata","ṭhiṇṭhā","saṃcāri","bauddha","vitasti","sūrjana","vilobha","kukkuṭa","bhidura","jāṅgali","chardis","upacaya","kurkuṭa","svaccha","mañjari","veṣṭana","śitāman","kuṭṭaka","prodaka","daṃsana","anumāna","bhujaga","chāttra","pramātṛ","amantra","śaryāṇa","malhaṇa","parṇaya","abaddha","vadānya","kṣāttra","sāgnika","kālindī","saṃnāma","karpara","bhīruka","mārgaṇa","ḍiṇḍira","bhaginī","acintya","pravega","carvita","svāmika","jvalana","bhrājas","bhargas","anyathā","taṇḍula","āvaraṇa","saikata","aprabhu","mandāra","viśrāma","vidhṛta","āyatana","samasya","sammoha","udvahni","anyatas","daivaka","kanyaka","troṭaka","indrāṇī","chalana","pavitrī","dīkṣaṇa","jyotiṣa","kṛcchra","saṃkula","kaśmala","samāvaj","yauvana","saṃyuta","matsara","unmukha","śālmali","cūrṇaka","upadeva","upahata","saṃsāda","parirāp","dhvaṃsa","saṃrāva","sampeṣa","prātīpa","aśastra","hammīra","upajāta","amalina","svanita","asthira","śodhanī","kauśikī","kamaṭha","uddaṇḍa","jartila","abhedya","asadṛśa","avratya","rādhikā","rudhira","aviveka","vivikta","asvāmin","vimūḍha","utsaṅga","upaghna","sāvitry","narmadā","mandura","dīdhiti","kāśmīra","tiraśca","pārvatī","pralīna","dhmāyat","pañcaka","saṃśaya","mṛttikā","tṛmpaṇa","saṃvara","pulasti","veṣṭita","suvarṇa","anuśaya","vyartha","stabdhī","vitaṇḍa","kaṇṭaka","churaṇa","preraka","parvata","vyadhya","vikraya","utsikta","śuśrūṣu","apaciti","akṣarya","anaddhā","hāstina","avacana","kaulaka","adīrgha","vṛntāka","sarvato","amedhya","muṇḍita","hanumaj","alābuka","vijayin","guggulu","abhrātṛ","pathika","bhāṭaka","abhakti","piṇḍita","saṃcāra","pinākin","bhraṣṭa","pṛthivy","kledana","culukin","ṭāṃkāra","pāṇḍava","abhīṣṭa","kandala","sampīḍa","audīcya","hanumat","barbara","bhāvanā","pradoṣa","vigūḍha","nimuṣṭi","vyuṣita","kalpita","utsarga","tantuka","dodhaka","nandika","ardhaka","praṇālī","maitrya","jetavya","ślakṣṇī","vighasa","phenaka","vyāyata","nāriṅgī","saṃvṛta","vairūpa","prāyika","huḍukka","parīṇas","bhavana","dairgha","dhāraṇā","prājaka","vyasani","aiṣamas","atarkya","śikhara","catuṣka","sādhanī","vardhra","aparava","vindhya","varṇana","dvaipya","sāhitya","pakṣati","vasanta","ākaṇṭha","samiṣṭa","upāṅkya","pippalī","viplava","khādita","pravāda","abhugna","prekṣin","sāraṅgī","maṅgalā","utsṛṣṭi","kalinda","pāñcālī","yātavya","avakara","vibhāva","samūḍha","apsaras","anāgama","vipanna","tittira","duḥkhin","viriñci","chidura","prakṛti","vyapeta","apāṣṭha","alubdha","bhrānta","vedāṅga","śāṃkarī","krakara","vyṛddha","saṃvāha","ghariṇī","triṃśad","cippaṭa","pravaṇa","ghātana","anavama","kāṭhaka","luṭhana","kaṇvīya","jāmbava","ārohaṇa","sāvarṇa","saṃdeha","utkrama","dharaṇa","vyākula","paṭhita","puṣpaka","śikhari","mardana","lumbini","prahoṣa","nābhāga","miṇmiṇa","skhalad","daṃṣṭrā","viyukta","svāminī","darpita","vidhura","maṇḍita","śamatha","vistāra","anāhata","saṃdāna","catvara","karkoṭa","bandhya","vikīrṇa","pāṃsula","vaidiśa","vibhūta","balīyas","hrāduni","sthāsnu","māṅgala","kauśika","makṣikā","kulinda","haviṣya","saṃcaya","nibhṛta","upavana","laukika","pauṇḍra","saṃnāha","apalāpa","utkarṇa","udāsīna","vikriyā","śauṭīra","tundila","draviḍa","śīrṣaka","anukūla","manīṣin","tarkuka","rakṣaka","adharāt","bimbita","saṃvega","vaṅgāla","saṃdoha","kalyāṇa","nagarin","upāsana","sādṛśya","preḍaka","pipāsat","upakāra","sammaya","rurutsā","vikalpa","kukkura","kaphoṇi","sājātya","virodhi","chandas","avirala","avyaṅga","prasita","abuddha","balbaja","dhundhu","pracurī","saṃyāma","aprajas","upamāna","titikṣa","kaulāla","askanna","śvasana","prayāga","pracela","bibhrat","paryāya","śāmitra","kaubera","phāṇita","askanda","śākvara","udbhūta","bhaṭīya","kaṇṭhya","prapāta","putrīya","mātaṃgī","mārdeya","prāhuṇa","saṃtāra","pūrṇimā","puṇyaka","nimūlam","asaṃjña","śaphara","saṃjīva","vittaka","ujjhita","nartaka","praṣṭha","atiśaya","yuyutsā","mardala","paulomī","candana","dhaumra","upacāru","dvitīyā","pratīka","vidhūta","vidatha","aspaṣṭa","vibhāga","hiḍimba","haihaya","anuvāka","visarpa","kramuka","piñjala","ghaṭikā","dhāraṇa","vārdhra","mīmāṃsā","saṃkhyā","anupada","amartya","lampaṭa","krauñca","śraddhā","barhiṇa","dvaṃdva","trāsana","pṛthivī","dadhīca","likhita","prauḍha","dīkṣita","kuñcita","akhidra","saṃśama","śṛṅgāra","vartita","rukmiṇī","spardha","karpāsa","unmādin","rathayā","saṃcara","saphalī","dhūpana","samanta","dāridra","mañjīra","jugupsu","snāpana","śāmbara","anunaya","sucakra","khādira","apahāra","śāṃkara","abhijit","mādhava","paṇḍaka","aṅkolla","nimitta","kulmala","saṃśoṣa","parikṣā","milinda","mātaṃga","abhojya","varivas","kāṅkṣin","sunaphā","kandalī","ākrānta","tvāṣṭra","viṣakta","bhārata","nandinī","taskara","niryāsa","drāvaṇa","vyākhyā","lāṅgala","māṇḍūka","anāhūta","vartana","saṭṭaka","abhidhā","saṃyāja","alavaṇa","akarman","puttala","cekriya","vipluta","vārṣika","udbhaṭa","dhavala","saṃśita","straiṇa","ghoṣaka","śaṃkarī","śreṣṭha","anugata","aulūkya","upavāsa","vikhāda","vālmīki","udayana","vyāghra","nindaka","saṃtoṣa","bhāgala","pramāṇī","saṃtata","vidruta","dhūmaka","utthāya","avadāha","svāminy","viklavī","bhuvana","nirukta","tāṇḍava","ḍhuṇḍhi","atyaṣṭi","chāgala","pratimā","madhura","suruṅga","muṇḍaka","vipatha","kesarin","saphena","dhunana","bhavānī","bādhūla","vandhya","vimṛṣṭa","purīṣya","utpādya","prakāma","mathita","vijalpa","pratyag","viriñca","audārya","kāntāra","sārūpya","vijjala","maṇḍūra","skandha","vyādita","markaṭa","agastya","paścima","prākṛta","viṣuvat","cillikā","sundarī","avaśeṣa","kṣaipra","gāṇḍīva","vimukha","adūṣita","sāśaṅka","samaṣṭi","vyākulī","prahāra","sauśami","karaṇḍa","karpūra","śṛṅgerī","upastha","tumbuka","viṃśati","cikkaṇa","puṣpita","kaṅkaṇa","kuddāla","apahṛta","markaṭī","saṃhitā","pravāḍa","dhūsara","saṃvṛti","vidhava","viliṣṭa","abhitas","jambūla","tāḍaṅka","lāṅgūla","śābdika","kṣaudra","saṃyama","mālavya","balakṣa","mithunī","akliṣṭa","vyākṛta","unnidra","chattra","samarya","kāśyapa","cākrika","pippala","bharaṇi","samādhā","upakṛti","rakṣika","daṇḍāra","dhamani","piṭhara","tadānīṃ","vilikha","trāpuṣa","aviyoga","agratas","bhāsura","kārpāsa","kailāsa","bhūṣaṇa","kulmāṣa","gaṇḍūṣa","vañcana","asākṣin","praketa","vimātha","dātyūha","apavāda","hiṅgulā","śrāvaṇa","avanāṭa","cyavana","nikubja","vibhūti","vikarta","vidveṣa","dāṇḍaki","viṣādin","bhāsaka","vismita","kaṭhora","kartana","visruta","jaghana","saṃnaya","kāmpīla","vāhlīka","vandana","lastaka","karkari","śarabha","kaurava","dhrākṣā","saṃyata","abhavya","jyotsnā","maṇḍūka","vṛṣabha","pāpīyas","sātvatī","kaniṣka","uddyota","nitikta","carcaka","haṃsaka","śayaṇḍa","varjita","aṅgiras","gauḍaka","naśvara","trotala","rūkṣita","vibhṛta","sthaula","kiṅkiṇī","adhvara","sātvata","karṇaka","jaimini","bhāṣita","māṇikya","amithyā","upādeya","śaiśira","pradviṣ","muktikā","kuṭumba","pruṣita","sāhāyya","daṇḍaka","viśaṅkā","acakṣus","saṃśoka","vihvala","virakta","vyāhṛta","dadhīci","madraka","pātakin","vellita","sindūra","abhukta","kaṅkāla","nimittī","gārdhra","akaruṇa","sammāna","muñjaka","mandira","rāsabha","saṃdeśa","alakṣya","tiṭibha","viśeṣya","viphala","saṃhāra","sapiṇḍa","vidhāna","vyāhṛti","bhūmikā","dhyānin","bimbaka","jarjarī","uddhara","ākhyāta","vivṛtta","cikitsā","vyānata","rādhana","virūḍha","uparama","viṣṭara","caṇḍika","karṇikā","ullasat","avadāta","mekhalā","pratīcī","pāṇḍura","jayantī","khādata","prakara","tuṅgaka","lāvaṇya","vijñāta","kāñcana","daṃśera","darpaṇa","abhakta","praveśa","viśrāva","bādhita","samāhva","prātara","saṃsṛti","śambūka","avastha","kikkisa","sāvitra","vyāpāra","gabhīra","sapakṣa","haṇḍikā","ātithya","daivata","niśītha","prasava","āruṇeya","droṇeya","sapatna","aduḥkha","cumbana","saṃketa","lakṣaṇā","mathurā","dhenuka","anusṛta","ūbadhya","vikṣepa","vitasta","truṭita","saṃkara","utkṛṣṭa","dvādaśa","sahiṣṇu","saṃtani","alpīyas","pañcama","pustaka","pramaya","lavaṃga","anuyāja","parpaṭa","prabalī","ceṣṭana","mārjāra","udāhita","kullūka","rakṣaṇa","dattaka","paryaya","śekharī","cailaka","daṃśaka","utsedha","pāṭhika","prayata","vitatha","viṣaṅga","cāṇḍāla","saptamī","aprājña","sāmanta","skandho","karbura","preṣaṇa","srāvaka","śyāmalā","kampana","sālokya","mudgala","sadhana","dhaumya","śailāli","nābhika","rauhiṇa","revanta","śekhara","viśvāsa","mādhavī","nabhasa","vyāyāma","pūrṇaka","saṃyuga","mātsara","curcura","magadha","ānaddha","kāśyapī","hrādunī","anveṣṭṛ","karpaṭa","phalaka","avikāra","saṃnāda","avaroha","upanāha","cariṣṇu","pratyaṅ","sammata","viṣkira","saṃgata","vyajanī","śikyaka","sphuran","padminī","pavitra","saṃgati","pattana","brāhmya","paṇḍita","sphāyat","sottara","mallikā","viśleṣa","atharva","drāviḍa","yājñika","apṛthak","kuñjara","vyāhata","hāridra","avyāpya","abhyūṣa","parvatī","culumpa","vivakṣā","vairāja","apratta","saṃdāya","kalmāṣa","sammeda","daivika","kaṇḍola","dhuvaka","picaṇḍa","cuścuṣā","krodhin","aprāpta","śallakī","śrāddha","traiṃśa","muṣṭika","ad VERB","dhairya","paśavya","śaravya","dardara","prārtha","yodhana","śaikṣya","svedana","ṭaṅkaṇa","saṃhara","dīptika","bhīṣaṇa","nandaka","uddeśya","advaita","kākubha","carṣaṇī","pravāsa","daridra","dadruka","badhira","kalatra","tailaka","kṣaṇika","ślakṣṇa","paiṅgya","viṣuvad","avayava","saṃvāra","druhaṇa","puṣkara","paṭṭikā","samudga","bhrājis","prādhva","bheṣaja","dvitīya","rabhasa","vigraha","maināka","prakāra","vyālola","kaumāra","abhraka","pramada","trasura","āsthāna","mākṣīka","vikrama","anāśaka","urabhra","guggula","tiṣṭhad","vārdālī","pratanu","amānuṣa","avasāna","pradāna","maṃhana","dhāvita","chandaś","vyavāya","bodhaka","niṣkira","anupeya","saṃveśa","ramaṭha","ṭippaṇī","sākṣata","kalabha","viṭapin","vaitula","patatri","prahara","viyogin","nikuñja","pāṇḍara","arīhaṇa","uddhata","vibhaja","surabhi","vatsala","rāṅkava","ploṣaṇa","smāraka","dhavalī","māṃsala","vallari","dramiḍa","mallaka","adharma","vyākūta","virajas","bharaga","vyāpṛta","rājanya","churikā","śāṃtanu","sāraṅga","vigrāha","uraṇaka","lāghava","anumati","avidvas","sotsāha","raurava","ayamita","anūcīna","śaivāla","ākhaṇḍi","dyotana","pratīpa","gāndinī","śrāvaka","sākalya","harṣaṇa","bradhna","saṃhṛta","saṃvida","vardhma","kaitava","vakṣaṇa","saṃkarī","uddhati","gaṇḍikā","śmaśāna","anyonya","lambana","kṣayita","śarkara","tarkārī","aśakuna","piñjara","viśīrṇa","saṃnata","cāṇakya","avidūra","nābhasa","yallāji","rañjana","anyatra","hanuman","anākāla","bhaṅgya","paurāṇa","prasṛta","mūrdhan","vibhīṣā","stimita","śrāvaṇī","saṃgara","tūṣṇīka","utpatha","vimarṣa","lakṣita","uttuṅga","prakalā","garjita","smaraṇa","vividha","dhātaki","unmatta","sāmānya","anabhra","vyādiśa","upasṛta","uddhṛta","bhīmaka","śakvarī","ahṛdaya","mathana","avamāna","śrauṣṭa","sāhasra","plavita","anvayin","didhakṣ","vatsara","kaulika","dvārika","aspṛśya","nirupti","cumbaka","cullakī","mandurā","stāvaka","vitīrṇa","kaliṅga","malimlu","gharmya","apāṣṭhi","anaśnat","varūtha","upādāna","cākṣuṣa","bahudhā","mleccha","vidrāva","vyādāya","saṃlāpa","prasara","vraṇita","asamāti","chandaḥ","vaidehī","śālmalī","kalyāṇī","namayat","utsṛṣṭa","dhanuṣa","cāmuṇḍā","pṛthula","hañjikā","vyūhaka","vatsīya","kālvāla","ṭīṭibha","dhāvaka","barhaṇa","viphalī","ujjvala","nidhana","saṃhata","akrodha","avastra","plāvana","kāñjika","gāyatra","prapīta","vāditra","asamaya","sātatya","utsanna","chalita","pramoka","vyāpaka","aśliṣṭa","kaparda","prākāra","viṣuvan","siṃhikā","karaṭin","maṇḍala","pravara","ārecita","grantha","puṣkala","pālvala","sāmagrī","ajīryat","āścarya","miśraka","śaraṇya","viśalya","gāṇḍiva","kardama","abandhu","bhastrā","bilhaṇa","prabudh","gadgada","kirmīra","baijika","pāñcāla","kilbiṣa","kuṇḍalī","grahaṇi","agandha","ālohita","caritra","śātrava","karañja","vratati","mataṃga","bhāṣika","dhvasta","saṃyoga","valmīka","sācivya","gātrikā","mārdava","valgita","vartula","agocara","vilamba","atiṣṭhā","māgadha","sampāra","anumata","śaṅkita","gairika","paurava","vimarśa","karkaśa","taraṇḍa","cārmaṇa","kaupīna","vidyutā","anurāga","jijñāsā","carṣaṇi","kamboja","vaikṛta","śikṣita","udvigna","saptati","saṃgīti","viśvato","avadhya","avatata","vitunna","kastūrī","jambuka","aviṣaya","pracura","surabhy","didṛkṣu","avipāka","anapāya","stabdha","saukara","nakhara","bādhaka","vikarṣa","saphala","pracaya","upahāsa","sīmanta","ayodhya","saṃcāla","bhrānti","saṭṭaya","prayāṇa","saṃtāpa","ślīpada","bāṣkala","sampuṭī","varaṇḍa","prathas","vaidika","visrava","paryāsa","paphaka","danāyus","lakṣaṇa","saṃdhyā","ballāla","jalpaka","samāpti","ḍambara","miśrita","kalmaṣa","aprāpya","sundara","sphurad","vivarta","vyāpana","anādara","bhāratī","uddhava","utpanna","dvādaśī","gāyatrī","vismaya","mañcaka","udbhava","yājñīya","stabaka","āgamana","kajjala","taimira","kṛtrima","vistṛta","ṭupṭīkā","rociṣṇu","gāyatri","svāgata","ullāgha","parigha","adrogha","bhājana","mimikṣa","pañjara","kaiśora","krakaca","viśruta","tumbara","vadhūṭī","kṣubdha","dhanvin","āraṇeya","alolupa","atyanta","upasara","vistara","rahasya","śaṃkara","vaitāla","prauḍhi","śāśvata","ayakṣma","jvalita","hanumac","jīvanta","piśaṅga","kukkuṭī","praguṇa","mastaka","śaileya","tāmbūla","pherava","viśasta","piṅgala","kārmuka","kalpana","vilekha","ghaṭita","udvāṣpa","bharata","samīkṣa","kartṛka","kaumudī","lekhaka","avācīna","sapatnī","paiśāca","śalyaka","śaiśava","jāghanī","ṭaṅkaka","heramba","akuṇṭha","sāpiṇḍi","aviśeṣa","lipsita","pravāla","phaṇikā","stanita","virikta","balbalā","vismṛta","upamāti","samasta","yāvayat","prāsāda","marmara","dhoraṇa","darśana","sopadhi","upaśama","chāttri","bhṛṅgin","āsecana","cañcala","utthita","ādinava","karaṅka","tārkṣya","śāntika","anuloma","tinduki","śīrṣika","maṇḍalī","kañcuka","nandana","manmana","mandara","śārdūla","vaiṣama","snātaka","dhyāyat","vivaktṛ","aniyama","taitila","kaṇḍūla","jaṅgama","saṃtati","bhāṣaṇa","niṣṣidh","didṛkṣā","anusāra","chambaṭ","apekṣin","sodarya","samāpta","pāṇḍuka","nabhāka","upayāma","śayāṇḍa","vandhyā","stambha","vimiśra","vyānaśi","koṭṭavī","vilasan","samudra","mithila","śravaṇā","dvaidhī","hiraṇya","dharaṇi","ballava","vidhama","skhalan","maudaka","vijñāna","indhana","kaśyapa","grāhaka","pātheya","akṣuṇṇa","sahasya","aśiśira","nimiśla","pradeśa","utathya","saparyā","śapatha","dhvajin","triṃśat","apakāra","pralava","prahita","paitṛka","godhikā","ghāṭarī","vañcanā","avasara","nitamba","vyaṅgya","tvakṣas","chūrikā","bṛṃhaṇa","avicāra","jarjara","aśītika","tānavya","vāsantī","sarjikā","chattrī","andhaka","ūdhanya","varṇaka","samakṣa","kliśita","gaṇḍola","atyagni","haridrā","sarṣapa","śiraska","avyakta","śuśrūṣā","pravīṇa","upameya","saṃnati","aryaman","bhojana","dravaka","anaśana","nighāta","śarvāṇī","skambha","gavīdhu","pūrvaka","tiraści","phupphu","kakubha","sphūrja","mayūkha","sannaka","bhāvita","paryāṇa","daihika","upadeha","saṃkāra","āviddha","pākṣika","pratyak","sphurat","māthura","manuṣya","daivala","gaurava","titīrṣā","anurūpa","udīcīna","chadana","nartana","asaṅgin","bodhana","tairtha","jayanta","mākṣika","nindita","piñjula","śākalya","snigdha","agatika","viṣaṇṇa","aśaraṇa","kaulava","hlādaka","vinaṣṭa","saptama","tāmraka","śithila","kandara","asustha","daṇḍana","sāmarṣa","trapula","chidaka","candaka","draviṇa","anutāpa","kṛttikā","snānīya","avayāta","kaṇṭaki","vālmīka","ḍiṇḍima","upaśaya","vahitra","saṃgava","rāghava","koṅkaṇā","tiktaka","surabhī","apadava","vāstuka","janmaka","saṃlīna","prācīna","pramita","asiddhi","guhyaka","koṭhara","vibodha","jyeṣṭhā","muhūrta","pauruṣa","hastaka","vimukta","uttapta","pakṣila","sāṃdhya","sāyujya","vilasat","gandhin","koyaṣṭi","sāntara","cikīrṣu","viśiṣṭa","viṣāṇin","madhūka","dākṣiṇa","kambala","mṛdaṃga","bhaikṣa","nāraṅga","kheṭaka","dharmya","samāvad","barbarī","dhāvani","plavākā","apuruṣa","pramāda","luñcita","uddhāra","tiryañc","saṃjāta","mekhala","pitṛvya","ādhāyin","vallikā","ikṣvāku","visṛṣṭa","jñāpana","ayācita","niṣadha","anuyoga","śambara","kauhala","samuhya","cāritra","sāvitrī","aspṛṣṭa","śālākya","kartarī","upendra","śākrīya","dardura","saṃvīta","vaitāna","prayoga","saṃgama","abhinna","kalaṅka","pārvaṇa","jambīra","nanāndṛ","kairāta","udgrāha","grahaṇī","sāmudra","saṃkaṭā","udrikta","chagala","garhita","anartha","akṣṇayā","piprīṣā","pramoda","pañcamī","viśraya","udghoṣa","akāraṇa","bhuktvā","mukhara","sadasya","palāṇḍu","nī VERB","avasita","kairava","śallaka","asamyak","pariprī","maryādā","khaṭaka","varṣuka","aśanāyā","nisṛṣṭa","jñāpaka","snehala","kaśmīra","sampāta","bhrājat","dharmin","akṣayya","nirukti","drohita","ākhyāna","asuṣira","hevākin","turuṣka","sauraka","uttarāt","prāgahi","unmārga","randhra","tvaraṇa","akaḍama","sūtrita","agṛhīta","tundika","kāraṇḍa","draviṇo","bhajaka","mausala","śaivala","uparata","anāḍhya","mallika","oṣiṣṭha","kautuka","proṣṭha","anugāna","raivata","śādvala","saṃkhya","saṃcala","piciṇḍa","hemanta","ālekhya","karṇāṭa","avanata","mukunda","avikṛta","pāṭhana","varmita","kvaṇita","śrāvikā","anuvedi","bhasman","majjana","prahīṇa","pradvār","śūdraka","dvaidha","saṃvaha","apahata","tandrin","ayuddha","dhāraṇī","campaka","karabha","utkṣepa","śiñjāna","paiṅgin","jñāpita","saṃkaṭa","pauliśa","sapiṇḍī","parītta","siṃhala","śvabhra","ārambha","nedīyas","śarvarī","saukhya","pravāha","lobhita","bhramat","dhvānta","asahāya","asahana","aśuddha","śalabha","prastha","anupama","uddhūta","tārkika","silhaka","aiṣṭika","dugdhin","utpatti","taraṃga","veṅkaṭa","kāruṇya","ārādhya","vyāḍīya","sākṣara","śarpaṇā","valkala","apatita","vikleda","kṣāraka","vipatti","pravīra","saṃvāda","vareṇya","vibhava","garīyas","kuṅkuma","śaunika","praiṣya","vyāvṛta","mumukṣu","spardhā","udīrita","pāṣaṇḍa","karmāra","jhirukā","dārdura","śravaṇa","vairāṭa","avadāna","kiliñja","kuntala","prāyaṇa","tṛṃhaṇa","adbhuta","prahuta","vighāta","maṇḍana","tarpaṇa","kuḍmala","abhyāsa","asiddha","pāṇḍala","mañjūṣā","vikṛṣṭa","palyāṇa","huṇḍana","pulinda","maṅgala","vimukhī","visrāva","gautamī","cintiti","ābaddha","dhiṣṇya","gṛddhin","śyāmāka","abhiṣṭi","rākṣasī","piṣṭaka","pūrviṇa","sārathi","vayasya","vepathu","madrikā","jaṭhara","asparśa","sthāpya","viśpalā","jyeṣṭha","saṃroha","ceṣṭita","vyatīta","bhoṭīya","vidīrṇa","kuṭhera","pramuca","dhanika","nirdara","kṣepaṇa","śaśāṅka","kikkiṭā","vijñeya","svarita","ghoṭaka","didhiṣu","kārmaṇa","anāyāsa","avarṇya","vicitra","indriya","pallava","laumana","vṛścika","samagra","karkara","śarkarā","vyajana","upakūpa","caṇḍāla","kamana","māluka","vyāpti","kuśala","kuṣṭha","gālava","jālaka","stutya","kṣemin","mliṣṭa","āhvāna","ākīrṇa","rocana","kaṣāya","tapana","sūcikā","aniṣṭa","ākarṣa","āśrama","kaccha","cāmara","ubhaya","srasta","ābhīra","dāhana","pūruṣa","ahalyā","samīra","śākuna","mainda","nāvana","bhasma","kroñca","nikūla","jābāla","śemuṣī","pūjita","apuṇya","śalalī","nabhya","sāmīcī","vidviṣ","jagdha","āmiśla","tuttha","niraya","utaṅka","svāmya","pūlāsa","abjinī","vārtra","carmin","udayin","pālāśa","vīriṇa","pūrvya","jhampā","tūbara","ṣoḍaśi","kṣatra","apātra","cilāti","namuci","taurya","dhārta","parṇin","mantha","ḍhakka","vātiga","kroṣṭa","jāgran","nabhas","varaṇa","atamas","āyatta","vyāvṛt","eraṇḍa","etāvad","yamunā","yajati","sphāti","abhīpa","ghuṣṭa","sāketa","modaka","tisṛkā","āśraya","samūla","kāpota","rasanā","dāruka","mukulī","stobha","pauṣya","tuṣāra","sūkṣmī","svasty","bhrāja","jigīṣā","anātha","caṭakā","anūḍha","vidura","kulaṭa","anevam","jagatī","vakṣas","jīvana","vikaca","palita","sthāla","sāyaka","vikāra","asvara","kṛpāṇa","yāvaka","prāpti","apakva","śaikya","sampac","pāśava","āpāṇḍu","buddha","samidh","madirā","kuṭila","sthūṇā","nipuṇa","karṇin","katama","sthūṇa","śatika","vimoha","jaraṇa","uttama","dīrgha","aśmaka","apakṣa","auṣaṇa","trayaś","veṇika","spārha","pārasa","vartma","mudira","vilāsa","nāṇaka","cakṣuṣ","nakulī","ādarśa","śāṇaka","prayuj","saṃghī","stibhi","kurvat","madira","sopāna","asatya","calita","sāntva","tulaka","yojana","vṛṣalī","mugdha","prātas","kṛśānu","mūlaka","mudita","kavarī","viloma","nakula","vihāra","gamaka","vātūla","bhaṭṭi","acitta","maccha","vyaktī","taruṇī","vasati","mṛṇāla","sarpir","praiya","sarasa","dhurya","kāṣṭha","radana","śūraṇa","smartṛ","maurya","parame","vinīta","bhaima","aduṣṭa","valaya","vaiśyā","āmiśra","akāṇḍa","āhvara","devara","ajñāna","śubhaṃ","karaka","viyoga","parāsu","vivāra","meṇḍha","araṇya","oṣadhī","apreta","karaṇa","sthala","aviśva","mukuṭa","agasti","viṣamī","śakaṭa","saṃjit","harita","śakaṭī","ābhṛta","rasikā","udanya","lagura","vyādhy","mṛtaka","sadṛśa","mādhva","vipaṇa","virava","alokya","āvṛtti","mlāyat","acyuta","māndya","kumārī","gāruḍa","nīcīna","nāṭaka","sthirī","vyuṣṭa","paścāl","sthity","hanana","aṅguli","viyuta","śreyaḥ","akalka","bhaṇḍa","bādhya","vipula","palāla","urvaśī","bāliśa","naśyat","jyotis","vāyasa","piccha","bhedya","ahiṃsā","patita","racita","karoṭa","māduṣa","mṛtsnā","uccaiḥ","jvalat","ramaṇa","rāhula","vātika","kokilā","cāraṇa","ayukta","rajata","kerala","nīlaka","dhanva","yugala","jābāli","sahama","kulāla","parṣad","chando","dadhan","atṛpta","vigada","tyatra","kāṇeya","taḍākā","kāmuka","holikā","aṅkuśa","dāśaka","palāśa","paścān","vanāyu","nāgara","munthā","divira","avanti","kāśika","raikva","balākā","vidyul","dvedhā","paścāt","vṛjina","niśāda","cāndra","paumpā","pāvaka","bhūyaś","daraṇa","āsanna","sanaka","niṭila","mādhya","kacchū","kṛpālu","khulla","pradam","virala","apūrṇa","śrīmat","akrama","viraja","varṣin","utpāṭa","arakta","marica","yamala","ānarta","dhārma","mecaka","sṛgāla","vedhas","sphāra","kakubh","dviṣṭa","praśna","bhādra","laulya","svaira","advaya","jhalla","raudra","māsika","viśoṣa","dohana","bailva","pṛtanā","asupta","pākala","pakṣya","vikara","cipiṭa","svadhā","prahla","āsaṅga","kumāri","mānuṣa","vācāla","śāstra","siddhy","nighna","saṃdṛś","hautra","śunaka","anāśis","tveṣas","mayūra","pāvana","gaṇikā","rūpaka","pītaka","āmitra","kaluṣa","aloman","maraṇa","kṣipra","ambhaḥ","vidāha","pathya","vṛddhi","vinata","ākhoṭa","manuṣa","udvāha","codita","kumbhī","vikasa","khādas","āvitta","sajāta","manasā","sthita","viṣama","taviṣī","ahavis","vyakta","svarji","nikaṭa","sahāyī","samāya","lodhra","kadalī","ayugma","dhanya","āghṛṇi","śiñjad","aśānti","vāmana","nalina","nihita","lakṣmi","mohana","atapta","puṭaka","lekhya","deśīya","janita","vicāla","ratnin","hiṃsra","sendra","bhartṛ","śoṇita","anubha","ajñāta","arṇava","udakya","āḍhaka","jhaṇḍū","kilāta","kuliśa","viroka","nigaḍa","sadyaḥ","kāruka","sākṣāt","śīghra","vigama","baḍiśa","raśana","bhaṅga","acaṇḍa","kapila","reṇukā","akṛtin","balāsa","rodhas","vidyuj","koṣṭha","vaktra","akṛtya","lalita","prāvṛṇ","bhṛṣṭa","aryama","sahāya","uccair","sarpis","yādava","kāminī","vāsuki","abhīta","padāti","aratni","dudhra","cāṭuka","viṣuva","audara","damitṛ","skānda","sravad","hṛṣita","kharju","vārita","rakṣin","śuṣmin","nabhaś","yāminī","svasti","turaka","amukta","mahiṣa","tālita","añcita","mukula","kapota","jīmūta","kṛtsna","sūnṛtā","kṣauṇī","bhakti","mātṛkā","ṣaṣṭhy","ślāghā","udvega","pālaka","piśita","sainya","saraṭa","amutra","adhīra","pāntha","aspṛha","ākṣāra","aceṣṭa","prātaś","nikara","kacchu","kaṭaka","varivo","pṛṣata","śakuna","bhedin","vipāṭa","sarpiḥ","hārita","pitari","avṛṣṭi","vihata","arpita","kosala","visara","ṣoḍaśa","grasta","aśleṣā","śambhu","revati","amitra","jarāyu","mūṣīka","prāvṛṣ","draṣṭṛ","coraka","astṛta","ājñāta","gaṇitā","carita","abhīru","rāvaṇa","dharma","kīkasa","rohaṇa","aitaśa","aṅghri","āṣāḍha","sthāṇv","gantrī","vināma","śamanī","asūrta","saṃdhi","vāmanī","hrasva","jāgata","timira","kroṣṭu","śaṇaka","vilaya","uduṣṭa","laguḍa","vimāna","tīrtha","paitra","tāvura","pastyā","riktha","prahan","svargi","akartṛ","śārṅgi","prāyas","rocanā","lolūyā","jāgara","śaitya","yājana","vitānī","patana","pruṣṭā","oṣṭhya","naḍinī","rakṣaḥ","vāstva","malaya","nāpita","amarṣa","bhavan","sarpiṣ","sāyaṇa","sthāma","pratha","secana","prāpya","āviṣṭa","sevita","rādhas","pradhi","garhya","nayana","khyāta","mūṣikā","navati","kapola","alupta","ūrjita","bhiṣag","svarga","mithas","aprīti","utsava","pāṅkta","asmṛta","ghṛṣvi","parāka","dānaka","tāmala","antama","ḍimbha","catura","sāndra","suṣṭhu","sthiti","vidūra","sūkṣma","sindhu","aśiras","daśana","vājinī","kilāsa","cakora","ujjeṣa","prāṃśu","dālima","ekadhā","niṭala","aṅkura","bhadra","daśama","caraka","vaṃśya","dīpaka","abhūmi","paṅktī","yūpaka","gaṇita","ulmuka","viroha","kālika","skanna","paruṣa","cipiṭī","stīrṇa","mātula","vakṣaś","skanda","anagni","camūru","śuṭīra","prāgra","vetasa","nindya","khaḍgi","ācārya","arcana","arghya","digdha","tubara","lakṣmy","unmāda","vetana","avajñā","vārāha","yajana","spṛṣṭa","maṭacī","lavana","ākṣepa","śayita","cikura","āprīta","vikala","pāṭala","vyakti","cūḍāla","śārikā","paṭala","virāja","prahvī","dahara","paśyat","sevaka","vidyut","pratta","kevālā","samyag","makarī","agūḍha","ādhāra","dhṛṣat","varṣma","dugdha","mantri","dṛṣadi","maṅkha","vātaka","nāvika","rohiṇī","navama","nīcais","masṛṇa","udagra","tardma","pāthas","tarītu","vandya","lalanā","bhavat","avastu","dalbha","daivya","videha","kaṇiśa","ananta","dhvani","aṅgana","aṇiman","śayana","sārikā","apūrva","kālikā","kurara","bhaktṛ","anagha","aṣṭama","pṛthak","sthale","pāṭalī","cauṇḍa","vāhanī","kumbhi","śalālu","tṛṇaka","mātali","bhṛṣṭi","śālīnī","dhanvā","devakī","dantya","añjasā","pāṇḍya","paścāc","āyuṣya","śārīra","vidvac","koṭara","vihara","kohala","nikoca","nīvāra","vitata","samana","pīnasa","cūtaka","āyudha","saramā","amarma","sākāra","bhiṣaj","dabhra","cetana","bhauta","pāraṇa","dagdha","āplava","gulpha","śvitra","kalāya","narada","vrajyā","rājasa","matsya","jṛmbhā","parijā","sahana","capala","bhalla","reṇuka","saṃyad","ṭoḍara","candra","jñapti","udgāra","gopikā","taritā","gāṇeśa","vyaṅga","īśvara","kumbha","khañja","asneha","pūtika","śanais","ambara","tarika","naṭana","dhanuṣ","naiṣka","rāṇaka","śālika","bisinī","phalgu","anyūna","parama","tāraṇa","utkūla","timita","yātanā","mahikā","rahita","chanda","tāṇḍya","tathya","tūṣṇīṃ","vivici","rakṣas","dvaita","amuṣya","chidra","tāmasa","avyaya","pravad","aśasta","vicaya","vyūḷha","amārga","pretya","iṣṭakā","ādārin","dhyāta","abhaya","somaka","stamba","tirīṭa","śuṇṭha","kuhayā","nūpura","mānava","pṛṣṭha","āpyāna","vālukā","vārttā","uṣṇīṣa","karkin","vātula","arājan","jyāyas","bhāṣya","ātmanā","jayana","visras","lavalī","amogha","rucira","paṅkti","vidvat","jyotir","prāduṣ","gṛhīta","peśala","dīpita","undura","vikṛti","rājata","laṭaka","pāyasa","upabdi","sphuṭī","khalya","kīlāla","samrāḍ","muṣita","darbha","bhavya","amlaka","chadis","saṃjña","jigīṣu","śruṣṭi","vyāpta","śālīna","asarva","sthira","apatha","kuṇapa","anyāya","ahārya","adṛśya","ācchad","yoginy","kaśerū","cīrita","vikāsa","yoktra","kāṃsya","toraṇa","tārala","lāsaka","caraṇa","apatya","yoginī","prajña","sevana","anaṣṭa","vyādha","mahita","hariṇī","kakṣya","tvakat","kavāṭa","bhagna","keyūra","lambha","atejas","arūkṣa","srotas","svairi","kvātha","revatī","vepana","saukha","koṭika","kārita","mekala","romaka","tantra","dhruva","āgantu","vyāpty","maitri","viloḍa","sātmya","apriya","jalukā","uccāra","adhīna","dhvajī","bārhad","āraṭṭa","etāvac","kuruta","grīṣma","dāḍima","ghoṣṭṛ","cīvara","sammad","pūraka","tarīṣa","nīcaiḥ","pāśaka","bharga","kulika","svāpta","vilola","tīkṣṇa","lakṣya","avrata","chadma","tīrthī","laḍaha","havana","vagalā","kuśika","kiraṇa","mājala","akṣita","ahruta","masura","bandhu","lulita","śalala","vitara","sāmara","tadīya","melaka","vipāka","baddha","kanaka","jvalan","virāga","agamyā","grāhya","maunin","viraha","paṭīra","videśa","takṣan","dravya","bidala","śevāla","spaṣṭī","bhāṭṭa","ayathā","ājanma","vamana","pacata","vivāka","tantrī","kareṇu","nagarī","svinna","śakula","agamya","kakuda","bhikṣā","sāraṇī","saraṇa","caṣāla","bhitti","kūṇita","ukthya","ghṛṣṭi","vātsya","prāvṛṭ","kṣāmin","praṣṭi","nivāta","kathaṃ","dhvaja","damaka","daṇḍin","camasa","saṃgha","pratna","rodhra","pāṭhya","marāla","sraṣṭṛ","pārṣad","dhātrī","jhillī","nīcair","vasitṛ","vāsana","devaka","aśruti","ākṛṣṭi","ākhara","anvaya","kalaha","śāktya","abhīṣu","antarā","rajanī","aśocya","adanta","āpanna","homīya","barhiṣ","tarasa","viṣāda","galita","morāka","vasatī","deśaka","nagara","asādhu","vārāhī","dhyāna","sūrata","yācana","antara","bālaka","kuhaka","gaṇanā","kaṇṭha","paurva","anāgas","akṣata","gharma","aśasti","saralī","bhāṣin","reśaya","vimṛdh","tamāla","paṭikā","paścād","sthūla","rabhas","kubera","bāhaṭa","rohiṇi","sthivi","kautsa","samṛta","śalākā","kusuma","hasanī","kākalī","medinī","vijaya","mātari","mṛdhra","lubdha","vaḍaba","bhadrā","tarala","draṣṭu","lobhin","namasa","śakuni","śākaṭa","pārada","buddhi","bāhula","locana","utkara","mandra","haraṇa","pīḍita","virata","dahana","kauñca","pitrya","astena","vipruṣ","jaitra","vānāyu","śastra","tapuṣi","pṛthvī","pakṣma","sarala","vidyud","vigīta","bhavad","devala","średhī","tanaya","aputra","prājya","mādhvī","gundra","khanya","sūtakā","ṛṣabha","mānasa","avaśya","ārakta","avadhi","taraṇi","sālaga","mūrchā","radhra","vāhaka","āditya","khaḍga","paunar","kolaka","kirīṭa","unnīta","dārava","kālaka","praiṣa","aślīla","pīyūṣa","śanair","bhṛtya","kalikā","māyūra","taruṇa","khādya","vācāṭa","śūlinī","apitva","jānakī","viruja","śītalā","asṛṣṭa","kariṇī","āsvāda","anvañc","kiśara","bandha","udbhij","samāja","vṛṣṇya","prokta","dhmāta","salila","kaḍāra","āhruta","vātala","anutta","śvāvid","cakita","paiṅga","tilaka","pāṭana","caṇaka","udyata","vārtta","avidya","maudga","rājīva","āhlāda","kaṭīka","vipina","dhānya","vibhva","śāṭhya","āhārya","bhaṭṭa","doṣmat","lulāya","vitatī","asahya","varāha","sagara","āsrāva","rambhā","karaṭa","amūrta","bhṛṅga","parāga","bārhat","āsanda","paunaḥ","sārtha","agriya","kṛmila","adhīta","amṛṣṭa","arāgin","pācana","mrakṣa","vikṛta","ākheṭa","sūtikā","bhasad","naktaṃ","bhukta","kīlaka","dhāyas","kṣuṇṇa","vārṣṇi","ādṛṣṭi","vapaṇa","akupya","āśvina","kārṣya","vivāsa","jñānin","yācita","upāṃśu","vidyun","garala","ālambi","ahanti","garuḍa","śirīṣa","ākarṇa","vijita","apuṣpa","meḍhra","hṛdaya","badarī","saṃjñā","vāhana","tāyana","tānava","vāgurā","vinoda","kavala","kaśipu","bahala","paurṇa","sakalī","śvaśrū","vāneya","garaṇa","gṛdhnu","tvatka","bhāsya","utsāha","dohada","viśaya","vaidha","vainya","kusīda","mauñja","kṣetra","ittham","vikaṭa","virūpa","śambhū","samūha","pulaka","upātta","mahiṣī","tulasī","apekṣā","dambha","āmnāya","rasana","sthāny","pūjaka","prapad","duhitṛ","vasana","tāluka","phulla","sarasi","hāṭaka","jimbha","guṭikā","samayā","āñjana","bhikṣu","āhatya","sphītī","peṣaṇa","śumbha","kārikā","gaṇaka","haumya","kāṣṭhā","vyādhi","klānti","puccha","sārṣṭi","anaṅga","purīṣa","avārya","traita","katara","babhru","tāpika","madhye","aiśāna","pātāla","sphula","bhoktṛ","pālana","devatā","drauṇa","vidara","śītala","vighna","puṇḍra","vanitā","piḍaka","abodha","ayājya","kuvala","asaṅga","upasti","kulaka","sthūlī","jīvātu","pāśuka","paruṣī","aphala","kāṃdiś","sadyaś","bhasmī","ṣaṇḍha","dālbha","navara","anujñā","hṛṣīka","cetanī","sāsthi","tāpaka","karāla","andhra","pṛthaṅ","saṃsad","naddha","kukūla","khaṇḍa","jāgrad","vilīna","abahir","gandha","sthālī","trayaḥ","phalin","juhoti","viṣayī","viśāla","vihīna","adveṣa","nāgoji","kṛpaṇa","peṣaṇī","pināki","kṣaura","cāṇūra","vaḍabā","vāruṇa","ayajña","nabhaḥ","cayana","anāman","caitya","rāddha","raupya","puruṣa","unnata","kṣulla","panasa","prabhu","prādur","urvarī","bhinna","gulikā","jaloka","saumya","ulbaṇa","damana","jātaka","idānīm","udbhid","svapna","smārta","baṭuka","ūrdhva","anātma","upādhi","piśīla","rajaka","himānī","kṣānti","pihita","pādukā","avidhi","snāyin","saṃvāc","anuṣṇa","parāri","aṅgula","avaśin","tugrya","cubuka","dhanuḥ","adhika","purāṇa","apyaya","uccais","juṣāṇa","virāma","lohita","tūṇava","śrotra","pāmara","bahula","ādhāna","sthāyi","tiryaṅ","āstika","kliṣṭa","vilopa","balāka","samīpa","iṣkṛta","jumara","pādapa","ramaka","viśada","utpāta","klānta","nikāya","bhāvya","savana","nārada","sadyas","dhaura","aṣṭaka","dyauta","varuṇa","adhama","ācānta","mūrdha","ḍākinī","mālatī","janaka","lulāpa","āspada","namaka","śevala","mihira","kavara","śaurya","vedhya","kurala","āghāta","valayī","vināśa","goṇikā","āśauca","yuvati","rodhaḥ","ṣaṣṭha","paiṅgī","brāhma","tṛtīya","utkala","capeṭā","yācaka","dīnāra","pavīra","kharjū","yāmika","kāṣāya","vidyuc","śakala","arogya","pārtha","vastra","viṣaya","ānanda","sārasa","asukha","śaśvat","antika","adurga","saccid","ghrāṇa","khatta","śārṅga","karīra","mauñjī","vrātya","drogha","manota","nirūha","yāmala","argala","bandhū","dāsera","hārīta","śītalī","kṣaita","bhillī","pūraṇa","ātmane","jaṅghā","pattri","prayas","upadhā","araṇye","mithyā","āśrita","vihṛta","mārṣṭi","tūṇīka","aśubha","saṃvid","sthūra","vikira","daitya","ḍāmara","vidvaj","bhāgya","sthāṇu","kṣudra","tṛṣita","upasat","tulasi","usriya","paraśu","kāraṇa","prekṣā","sameta","bahulī","dravat","ārogya","ruddha","śābara","ghoṇṭā","māruta","viṣṭap","ḍamaru","udyāna","jīvikā","maulya","spanda","takvan","dhanur","mūṣaka","unnati","prāvṛḍ","janman","nāṭakī","dehalī","tosala","vācaka","nicula","yuṣmat","sakālī","mithaḥ","viruta","aritra","lalāṭa","khaṭvā","kokila","śrānta","aśakya","śataka","kucika","añjali","antima","tuccha","āstāra","ayukti","avīrya","etāvat","yavasa","pācaka","bhukka","abhito","virama","niveṣī","vyūḍha","akīrti","bodhya","chikkā","masāra","śibikā","prāhṇe","viloka","dūlāla","nālīka","anvita","lālasa","kāśikā","nāsikā","kātīya","vadana","vīraṇa","sodara","upasad","kovida","samīhā","cintya","uttara","nāyikā","spaṣṭa","vāsava","jātuki","kāpila","śarārī","śubhra","godāna","udvāsa","bhiṣak","malinī","yamaka","arogin","sahasā","udīcya","lāvaṇa","mīḍhuṣ","praśān","pāṭali","āpluta","guccha","dāruṇa","tūlaka","mahima","divasa","dviṣat","patākā","aśiṣṭa","śapana","adṛṣṭa","tārakā","bhiṣaṅ","avijña","vājina","maitra","carama","samyak","labdha","akṛtta","ṛtavya","tvaṣṭṛ","takman","śuddhi","apuṣṭa","mālinī","rakṣya","bhrātṛ","pulāka","barhiḥ","dīpana","ayajus","marīci","vānīra","dayitā","sāmāna","vāḍaba","vāsanā","krātha","sviṣṭa","bhāṇḍa","dāmana","avantī","timiśa","śuddha","kṣipta","saṃyat","avadha","cūcuka","lalāma","tuhina","śirasi","kuṇṭha","pastya","pārṣṇi","vadhya","mṛdura","lopāśa","vedana","mārīca","apunar","atūrta","pātaka","aṅgāra","pravṛt","dyumni","kaṭola","vidāra","tāpasa","lomaśa","adhvan","vṛṣaṇa","śāsana","aśruta","pṛthag","masūra","cakṣuś","śarāva","maitrī","vāśitā","dāraka","samīpī","agrima","manthi","ślatha","sampad","sahita","kīcaka","vadhri","krīḍin","ākalpa","ubhayā","dalana","nālaka","brahma","jāmātṛ","rucita","vādana","naraka","arjuna","pelava","kesara","samṛdh","saṃnam","atathā","pāṣāṇa","mātsya","lagaḍa","ayogya","suṣira","puloma","uddeśa","dhvany","vaiśya","dveṣas","kloman","pradiś","bhojya","śardha","sakhya","poṣita","viṣṭhā","kākaṇa","vivīta","bhārga","lolupa","viśeṣa","aśukla","ailaba","phāṇṭa","duḥkha","adroha","hariṇa","turīya","śravya","muracī","thuthu","nepāla","bhūrja","gamana","nakṣat","putrin","sattra","doṣaṇa","jaṭila","vyagra","śārada","upānta","vṛddhy","saubha","pattra","samiti","rekṇas","varcas","brāhmī","yavāgū","muralī","nahuṣa","mahilā","vihita","abhūta","satīna","vṛṣala","gārgya","krodha","anagna","dhṛṣṇu","kuhara","kṛpīṭa","avarṇa","prahva","ḍittha","praduh","hambhā","tejana","khaṭṭa","pautra","parācī","nalinī","prabhā","bhṛjja","tyakta","cihaṇa","vakṣaḥ","ulkuṣī","ambhas","laṇḍra","vetāla","bhugna","kravya","śanaiś","vacana","pacana","satata","ghūrṇa","piyāla","pārama","ghaṇṭā","mṛgayā","anukta","siddhi","variṣa","tūṇaka","saccin","śiśirī","vigata","vibhāj","śamala","utpāda","virāṭa","dadhṛṣ","caitra","dāsaka","saṃdhy","sāhasa","dhārya","dukūla","ākrīḍa","vahana","grāmya","bhūyaḥ","viṭapa","pavana","biḍāla","sthema","tṛtīyā","prokṣa","aindra","sthāna","karīṣa","kalaśī","jñīpsā","āgneya","rucirā","tālaka","dhūmyā","dṛśīkā","kulāya","ajihma","avṛthā","apāṅga","kṣudhā","dūtaka","pārśva","naṭaka","lakṣyī","pṛdāku","akārya","dhauta","dyotis","jvarin","saciva","camara","jaṭilī","drākṣā","prauga","vyāpya","tiryag","yayāti","paṭaha","medhya","dhṛṣṭa","bṛhatī","mahira","kāraka","urvarā","taṭinī","maurvī","karuṇa","ārūḍha","śaraṇī","kāliya","vidala","vimala","putrya","kālīya","bharad","khariṃ","visāra","mahelā","sūnṛta","vyasta","kapiśa","maśaka","agādha","vinaya","piśuna","yavana","vāraṇa","ramaṇī","yājaka","luṇṭha","ghaṭṭa","śoṣita","martya","pṛṣṭhe","viveka","māyika","musala","viddha","bhakta","aśmarī","talava","cāraka","nārāca","kharva","daurga","janana","samrāṭ","dūṣita","protha","kaurma","śrauta","vāyasī","ṣaṣṭhī","bhukti","mṛdita","avācya","manasi","laiṅga","akhila","malina","śaṅkha","khinna","mālava","rājikā","makuṭa","svalpa","chinna","tredhā","śakalī","tuṣita","kumāra","plakṣa","cakṣur","gahana","bhāṇḍi","dhūrta","prajñā","vimata","prāṣṭa","vivāha","malūka","rathya","māruti","barhir","sāraṇa","dīpikā","kūṭaka","prānta","revata","vāhinī","bhūyas","utpāra","jāgrat","badara","adhara","kapāla","kānana","adṛpta","akṛṣṭa","dattra","kulīra","ābhāsa","palala","śalāka","dautya","pravat","saurya","antaka","asīman","bhāryā","roṣaṇa","sādhya","udgata","vayuna","valana","pināka","varṇya","viṣāṇa","aśūdra","dhyāma","śaśaka","camaka","nākula","makara","yakṣma","nūtana","yāmaka","saṃśās","udyama","kaṭāra","dhūmra","jyotiś","tandri","āhnika","prācya","sidhma","tottra","sārdha","pāṇini","samāna","kruñca","śiśira","jahana","vāruṇī","gṛdhra","pūtanā","bhālla","cakṣuḥ","mādaka","anupta","sāndrī","samara","kulīna","amāṃsa","sphuṭa","prātaḥ","ghaṇṭi","valita","vicāra","tomara","samaya","rorudā","śīkara","vimoka","karūṣa","triṃśa","anaśva","suhṛda","vāmaka","vitāna","lavaṇa","āpyeya","kupita","āsakta","pipīla","jyotiḥ","akṣāra","sūkara","trayas","vāñchā","vyuṣṭi","analpa","khyāti","kāhala","navīna","hlādin","śarīra","videva","śvātra","kurarī","aharṣa","samāpa","śauṇḍa","kṛśana","bhuvad","tāraka","ariṣṭa","bhrūṇa","indirā","aplava","akṣama","nāśita","śamita","utpala","dayālu","śākuni","klinna","dṛnbhū","nalini","kaṭuka","vimṛśa","ārṣeya","mūrkha","sthāne","vyacas","māhiṣa","kamala","akutas","alūkṣa","caitri","alakta","dāpana","ninīṣā","bhaṅgu","savitṛ","kadana","raudrī","ajahat","ramala","avadya","paktha","yāmuna","vṛddha","dhanus","rajani","harmya","menakā","viṣita","vipīta","kedāra","śākala","uttāna","kalaśa","pāmana","kheṭin","tāriṇī","vivāda","śamana","vidvad","bhaṅgā","yavāsa","akṣaya","asakṛt","rāṣṭra","iṅgita","nalaka","deśika","mṛgāra","dṛṣada","yuvatī","dāvika","dānava","dveṣya","madhya","ātreya","codana","ṛtviya","madhva","sākṣād","chardi","aghora","pṛśana","kasana","upāṅga","pulina","sphīta","sabhya","kavaca","ceṭaka","vaidya","piśāca","svayaṃ","maruta","bhuṭṭa","sravat","manīṣā","rasika","pīvarī","bhrama","atulya","cātaka","nāḍika","ākṣika","daśera","bakula","ullasa","jarita","kalama","udyoga","sakala","nāyaka","śastrī","naitya","jaghni","tyāgin","vijāna","dṛśvan","ayaśas","jyotiṣ","vardha","sthalī","kaśeru","preyas","mūlika","barhis","gagana","cūlikā","prāyaś","avāpta","kātara","manana","vidvan","jambha","dhvana","alaghu","vāsaka","vīdhra","bhīṣma","aprati","mukhya","vyathā","sparśa","caurya","māraṇa","vācika","dharṣa","mūṣika","svarṇa","anūkti","dhiyaṃ","ananya","prāpta","anārya","tagara","raśanā","sphoṭa","śabalī","śvāvic","vaiṇya","dhraji","taḍāga","rasita","sābhra","tantri","kumuda","dārbha","lakṣmī","śmaśru","keśava","jīvita","śleṣma","garbha","stotra","bārhas","vivṛta","śabala","ādhīta","śreyas","atithi","ramita","tandra","utsuka","yantra","samaja","adatta","sādara","vānara","amūrti","kuṭaka","aśuṣka","bhārin","vleṣka","duroṇa","dhyāni","madana","bhilla","sikatā","kevala","bhauma","kalita","jijīṣu","mantra","snātvā","romaśa","śāradā","anaḍud","nikaṭī","śabara","bāleya","sampat","muraja","viṣvag","īpsita","sarasī","sādana","upānad","dāṇḍin","oṣadhi","viśāya","vinatā","traṭat","yuddha","svayam","nīliṇī","dūṣaṇa","siddha","samyaṅ","akṣara","udātta","sarayū","daśaka","dṛbdha","lalana","adaśan","virajī","vyupta","asūrya","dīrghī","arpaṇa","asthan","viṣvak","stanya","vaiśva","pānīya","sākūta","śliṣṭa","dyumna","ayatna","vyaṣṭi","amānin","kṣauma","yiyāsā","āraṇya","āntara","mānita","śvāvil","udīrṇa","komala","vāsara","dvedhī","kusūla","tiryak","vivara","jalāṣa","kukura","niketa","aśānta","uccaya","aghnya","ilvala","arepha","kulpha","lalitā","audaka","apaṅka","kaśika","namana","anitya","sūtaka","pulaha","cāpala","udgātṛ","yugmat","viloṭa","vyātta","kekara","mehanā","bhogya","parūṣa","kevāsī","aśūnya","krānti","majjan","śibira","sattva","prātar","rohita","bhakṣa","kapāṭa","caṭikā","viruda","saṃdhā","irvāru","etāvan","yuṣmad","klamin","añjana","aśiṣya","dattvā","kṣīrin","dantin","khāriṃ","ḍheṅka","kirāta","pānaka","bhaṅgī","hāyana","sthāni","boddhṛ","kapaṭa","āśaṅkā","naḍaka","kūbara","brahmī","śravas","vilepa","drapsa","saudha","pīvara","śītikā","śīrṣaṇ","vihava","proṣya","budhna","sāgara","rathyā","ambikā","mahimā","arbuda","tārkṣa","samāsa","śaraṇa","jhaṇṭi","nyāyya","khātra","talina","kanthā","nadana","mocana","nāsika","nāśana","vyāsa","gupta","sātya","vadya","dundu","nyoka","ghora","miśrī","śākya","mauna","vapus","ajaka","mātuḥ","vraṇa","ṣaṣṭy","kḷpta","pramī","apehi","tamin","putra","pakṣi","pitta","amātṛ","megha","śakra","suhma","cyuta","śiraḥ","dhuta","dātta","āraba","ātata","kṣaya","vīthy","vārka","kṛtin","jānat","śambu","nandī","yakṛn","cinti","elāka","jetva","kṛtyā","preti","nūtna","parāg","vātsa","kuñja","vidyā","kalla","rakṣi","prāsa","ṛbīsa","yāvat","kaṣṭa","akāla","rikta","goptṛ","anādi","mitha","saṃha","rūpya","trayī","mūrti","dākṣi","ajina","vāṭya","marya","śiṣṭa","akṛśa","śyeta","āpeya","dhṛti","śulba","saktu","viṣṭa","tūrṇi","hrāsa","gaṅga","anṛṇa","tarat","vayaḥ","valgā","truṭi","pituḥ","mañji","sphya","prācī","śreṇi","bṛhac","dṛṣat","aroga","kṛṣṭa","bindu","śaras","nāndī","uṣāsā","vitta","ṭakka","śobhā","tāvad","ākūti","sakṛd","nindā","krīta","jarad","maḍḍu","avanī","pallī","phaṭa","manaḥ","pūrta","jīvan","sāśru","āśrut","kleda","lokya","tāvac","harid","adhva","kuṭan","śukra","kiṣku","apāka","muṣṭa","dvīpa","pajra","rūkṣa","dveṣa","śābda","parāṅ","tapas","śukta","arāti","gulma","cauḍa","śiṅga","sapti","atīta","vipat","vṛtra","kutra","vācaṃ","rekhā","manda","pārṇa","bṛhat","yathā","bhāna","jāmba","kṣapā","dhānā","pūrṇa","duvas","bahis","upala","vidhy","cañcu","raghu","hikkā","varja","dhṛta","cakra","aruṇa","ciñcā","daṇḍa","vanya","svāti","vibhā","āśāra","madya","andha","śiṣya","apaṭu","vasty","āpīna","ālāpa","manyu","ranti","śloka","alika","dyāvā","kārta","bhūti","mādrī","gārgā","ārdra","hasty","tyāga","dṛṣṭi","gavya","kṣīra","udāna","sneha","carma","āhara","gaṅgī","haḍḍa","dhara","rodas","goṇḍa","lamba","vadhū","kanya","kṣamā","dviṣa","vaila","śailī","sruta","śuṇḍī","ācita","musta","śruti","nakta","stena","varṇa","piṇḍī","ahetu","arcat","duṣṭa","nimba","pāṃsu","khaja","gamin","prage","sauna","khādi","guṇḍa","manma","udaka","ghuṇa","kuṣṭa","nītha","bhogi","ayoni","ghaṭi","ruśat","khāri","sarit","muñja","danti","mūrvā","piplu","marṣa","ājaka","rājju","āvalī","kunda","śukty","prapā","poṣya","viyat","kāñcī","khaḍa","gātra","daiva","sṛṣṭi","yatna","manyā","prācā","calat","peśas","apitṛ","pṛṣṭa","sadaḥ","kekin","kaula","jayat","yakṛl","bhaga","liṅga","alaka","sakṛn","steyi","gauḍa","dhīra","dheya","vyālī","rucya","dṛṣan","bhara","sākam","bṛhaj","bhūma","acira","bhuja","vrata","sukhi","gurvī","turva","phalī","hārin","rajju","tigma","paura","yāvan","asmat","ajīta","kauśa","mauli","aukṣa","śyāmī","kṣuta","iddha","veśyā","ajāta","jīvin","yādṛg","dhana","niṣṭi","pathi","sūryā","neṣṭṛ","sarga","krama","khani","duṣṭi","snāta","klība","bodha","satrā","harit","ajita","ripra","vahni","valgu","vaṇik","īdṛśa","aśama","rakṣo","ghoṭa","smara","cañcū","gavām","namra","punas","bahiṣ","bukka","mātur","dṛḍhī","spṛhā","khāna","khasa","vṛṣaṇ","dṛṣṭa","viṃśa","muhuś","ghṛṇa","vāstu","śilpi","akula","suhṛd","mṛṣṭa","pātrī","glāna","vraja","śūnyī","kiyan","āsava","ahita","gupti","karṇa","tapaś","padma","śūnya","āsuti","añjas","phaṇi","addhā","tvarā","mālya","śrīla","āhuti","pṛthi","yajus","kṣity","śuṣka","nātha","śravo","dhātu","puraḥ","deśya","dhuna","sākṣi","āntra","tanti","nasta","laghu","adoṣa","śilpa","rūḍha","kṛdhu","sadya","śakti","bandi","apāya","stuti","śroṇi","narya","haima","vajri","bhāsa","kṣoda","siṃhī","mindā","jīvya","kaṇṭa","palya","pauru","mṛkta","vinna","amati","hasti","pakva","vaṃśa","pīvas","urarī","nākin","yauga","dalmi","ekato","śānta","arāya","tumba","cakṣu","tapur","ājāna","kṣaṇa","āsīna","hantṛ","viyad","piṇḍi","retas","dāḍhā","sakṛt","kheṭa","sanad","bhāma","dhūli","vipāś","ruśad","tiṣya","pacat","jātya","parṇa","pratī","itiha","kauṭa","medhā","smṛty","yāvaj","stūpa","pṛkṣa","hiṅgu","arvāg","śroṇa","stana","hantu","tājat","arāla","muṇḍa","śukla","lakṣa","vyāḍa","vimuc","apada","praty","śāstṛ","tirya","kāmam","nakha","cūḍin","nandi","prāṇi","gauṇa","prāyo","praṇī","cheda","medaś","navya","phuṭa","abdhi","vṛtta","muṣka","uraga","ṛdhad","ghūka","bhāra","grāmi","adeśa","sadas","mātra","varga","rātrī","jagad","sauma","bhṛgu","akāma","adhaḥ","viśva","samid","rakka","sṛṣṭy","steya","mithū","chedi","sphig","lupta","dvika","rudra","ripta","vijña","śauri","amala","daṃśa","asmad","tīrṇa","citya","śocya","ghṛṇā","kiyad","yāthā","muhus","yācñā","hauta","śaṃyu","satya","ākāra","yalla","vasar","puṣṭi","śunas","ayoga","vānta","rahas","yajuḥ","kṣati","udāra","danta","rathī","śaura","nābhā","madgu","śūrpa","vahya","yājya","vyayi","sarja","druṇa","barha","taḍit","gātha","trayo","paitā","kṣema","indra","panna","dadhy","khana","rādhā","caṅga","sūkti","sāṅga","asama","jaina","sakta","diṣṭa","vāgya","śikṣā","anūpa","jamat","ḍimba","visra","śarac","hāsya","varco","āmoda","tapat","śaṅku","tiraḥ","ānūpa","iṣīka","śyāmā","modin","kunti","mahad","ghṛta","maṭṭa","ibhya","lolat","vartī","lauha","āpaṇa","soṣma","guṇya","loṣṭa","manāk","kuṇḍa","suhṛc","caila","aveda","vādya","bherī","vātyā","puṃsa","choṭi","mūḍha","samit","śrava","avīra","marud","sukha","kānta","kharī","punar","payas","ūṣara","āmiṣa","dīkṣā","vṛṣṭa","kūrpa","vārya","līḍha","aṃhri","parśu","khala","asāra","kiṭṭa","srava","bhuva","jūrṇa","śuṣṇa","āyati","bandī","sāmba","jyāni","bhīta","yakṣī","mauni","kunta","tapta","taḍin","yasya","matsa","yaśas","trapā","uṣita","svādu","naukā","anūna","sārva","sajja","mlāna","caula","māṃsa","nābhi","tundi","preta","simba","grāha","sanaḥ","śanta","śikhi","rahaḥ","garud","svāpa","bhoga","garta","arṇas","pheru","druta","nṛtya","pāṇau","bhīma","cīrṇa","kṛṣya","kṣava","sabar","sadma","bṛhad","antar","apeta","svādv","dadrū","rukmi","kuntī","gaṇḍa","akṣan","kṣupa","śikhā","sādhu","amano","vyāla","dṛpta","śaṅka","bhūmi","uṣṇig","dartṛ","rebha","avaṭu","patha","sanat","sasya","nūnam","prāti","vanar","khuḍa","pataṃ","āruṇi","anṛta","śanna","gaurī","prati","bhūya","bhaṇa","svāmy","agata","pītvā","vrāja","anala","kṣīṇa","kukṣi","prehi","tunna","atala","āhṛta","yakṣa","dakṣa","dvāra","muṣṭi","tuviṣ","catus","nyūnī","bāṣpa","savya","śikya","dṛṣac","aśīti","māgha","taṇḍa","mañca","āhutī","bhūmy","kāñci","tunda","avani","bhaḍa","vānti","sūkty","supta","aikya","bhela","paula","bahiś","tretā","mandī","śamyā","vallī","upari","jīvat","śākhā","āvika","śarad","ghṛṇi","yudhi","putrī","nakra","taras","apara","krośa","svara","kīrṇa","śakṛd","snāna","śīrṣe","agāra","piṣṭa","ghāti","gādhi","vipaś","mukha","ayana","tokma","punaḥ","muktā","mamma","basta","loṭha","jñāna","kakut","makṣu","pṛthā","anati","sāmya","tiras","vṛnda","smaya","darvī","raṇḍa","ādāya","karta","hrīṇa","kaṭha","vīrya","gūḍha","citrī","cukra","dhātṛ","yogya","miñjā","kupya","ādima","kratu","rodaḥ","retaḥ","culla","māyin","lagna","netra","nāśya","vāhya","asthi","āloka","anīti","pṛthu","yūtha","mahin","bhāvi","prava","kṛṣṇī","darśa","cakṣū","āyata","ratna","vācya","dinna","ṛddhi","ārāma","makat","dohas","puṇya","arasa","prīti","vaghā","yādaḥ","pātho","grīvā","havir","kathā","tāvat","vāṃśa","anīka","garut","malla","dardū","smṛta","khārī","aṃhas","śatru","bhṛti","manaś","punaś","dīpya","snāva","ayuta","bhūyo","viyan","haṭha","kṣiti","chaṭā","svagā","aruśa","kartu","dyūta","gārha","piṅga","āyāma","vaśya","nasya","ādāna","jīrti","bhāga","pañcī","kleśa","haviṣ","svīya","vaṃśī","medha","kāṇḍa","sphik","daina","lipta","mañju","hārda","vajra","arata","vedya","abhra","vṛtti","āsuri","tvari","paśca","bimba","vṛkta","amara","pārda","asaha","śveta","śīrṇa","mārga","apaśu","godhā","potra","tvaca","mandu","śepyā","raṇat","kāṇva","kubja","grāsa","dhīta","bilma","dānta","kroḍa","bhoṭa","narda","śaṅkā","dhanu","uraṇa","mādṛś","tathā","phena","karṇī","mātrā","patat","ṛktha","ākopa","kampa","bālya","cheka","kaṃja","darpa","tṛpra","jambū","kendu","ārava","yatha","savye","kutha","adīna","kṣita","stoka","yugma","tāmra","kṣība","jvāla","vyāma","mogha","laṅka","upara","sumaj","dravī","paṇḍa","muṣṭy","śruty","ānaka","puṣpa","alābū","yoṣid","ruṣṭi","iriṇa","payaś","āyāga","viḍḍa","vetra","naipa","damya","tīvra","yāmya","haṃsa","guhya","sroto","satyā","paṅke","viṣṇu","plīhā","billa","puṇḍa","adeya","rāḍhā","oṣṭha","ākṛti","arūpa","śiñjā","kakun","tamaḥ","eṣyat","spara","malli","kāvya","jñātṛ","sīdhu","ūdhas","haras","sarji","talpa","ajana","nṛtta","riśya","maṇḍa","uñcha","pṛṣad","vācin","apaṭī","kāntī","viśvā","juṣṭa","gṛtsa","kakup","laṅga","dvaya","artha","bṛhan","yaṣṭṛ","rugṇa","aśani","ghoḍa","hindu","khaṭa","yaṣṭy","sāgni","vipad","kaṇḍū","śulka","garjā","sahya","pākin","vrāta","aśvin","nṛmṇa","rakṣa","khila","potri","drāva","smera","ghaṭī","jvara","pampā","pravā","yauna","vṛṣya","vatsa","vajrī","catuś","śalya","varmi","dhāma","sruva","carcā","sūkta","jñaka","śaila","durgā","barsa","paṇḍā","dasma","vidhi","śodha","dhūpa","lajjā","trāsa","ditsā","āgata","pūjya","patnī","kṣepa","lampā","makha","rāyas","pāṇḍa","pusta","yajuṣ","sumat","pauṣa","tīvrī","agrya","gadya","campā","valla","ghāṭa","suyyā","mādri","janus","puras","masta","ulūka","stoma","prota","śreyo","gṛhya","astra","somya","droha","piṣṭī","dārśa","vaktṛ","dūrvā","adūra","prajā","bhṛśa","śyāma","puraś","vayas","raṇva","bhīru","tindu","kṣāma","avaṭa","trapu","riktī","śīrṣa","caṇḍī","anūru","ajira","lambā","naṣṭa","tugra","gādha","yuṣmā","kroḍī","sudhā","sadyo","kartṛ","jahnu","smita","nanda","snuṣā","kaṇva","kārma","sadha","huḍut","apama","vakṣo","haviḥ","śigru","trāṇa","ameya","āhava","jñāti","parāt","vipra","āraṇa","puñjī","taḍil","āvila","astrī","śīkṣā","kakṣī","sruvā","vadha","piṇḍa","yakṛd","ghanī","upama","anīśa","āgāra","alābu","tarad","paṭha","payaḥ","sātma","dāman","caṇḍa","prāśu","ārdha","lāsya","ninda","tūrti","mūlya","phāla","kṣata","vṛṣṭi","sabhā","harin","urasi","eṣaṇa","āhita","kraya","amota","sūtra","ulapa","jyotī","vidhu","gṛṣṭi","sunda","śaran","suhṛt","daṃsu","svāmi","kṣara","vācam","gāḍha","āhāra","sapha","pādma","kṛtti","śyena","badva","ākāśa","ācāra","rakṣā","sauri","pailu","sāhya","catta","sūrya","bilva","viduṣ","viṣṇv","suhṛn","kalpa","rakti","tithi","gāṅga","ratni","udyat","baida","śaiva","kalki","janya","puñji","bhānu","takṣa","vakra","vaktu","marut","accha","abahu","vijja","dhuni","mṛtyu","aśuci","cūrṇi","didyu","ārkṣa","śuklī","koṭṭa","ghaṭa","ākula","śaṭha","jenya","alaja","yājña","dhaṭa","svāhā","ghāsa","avīci","tavas","śṛṅga","sṛpra","tsaru","sarva","ayuja","ātman","vasti","karṣū","aniṣu","rakta","āpāna","dābha","stukā","kṛtya","yaṣṭi","āhūta","mahac","trasa","gūtha","ajaḍa","kavya","vaṅga","gārgī","sadṛg","caura","gūrta","dhārā","kūrma","gāthi","khāra","veśma","arthi","tithy","aśoka","gartā","vārṣa","dhūta","nimna","mudrā","chāga","śiśna","sārci","miṣṭa","jhara","uṇādi","alīka","śriyā","bhāṇa","paṇya","trita","aśeṣa","kṛṣṇa","vavri","odana","amṛta","dhāva","prema","sahas","vidhā","śociṣ","amīva","padya","garga","nagnī","vāsaḥ","mohin","methi","datta","dhūpi","bādha","sarpī","āyatī","jāḍya","khāta","bhavā","nyāya","madhu","śakya","dhāṭī","antya","puṣṭa","nandā","āḍhya","anṛtu","amaru","raṅku","dhūma","khali","yukta","kṛṣṭi","tsāra","vidad","bheka","maghā","apati","varṣā","vyaya","uktha","sārpa","sapta","vīkṣa","avara","sutya","mahas","nāndi","kūrca","gamya","grāhi","udara","tveṣa","hadda","eḍaka","dṛṃha","kapha","ānana","udita","barhi","darma","dāṇḍa","phaṇā","ātapa","salva","ambho","jyoti","apāṇi","pañjī","bāḍha","droṇa","ekaka","puñja","nitya","sāman","rātri","milat","mastu","paṭṭa","bhera","parda","aṭavī","cūrṇa","vaira","muṣṭī","cihna","pāñca","apācī","kalya","pṛṣat","abhri","āhata","lekha","lākṣā","dyuti","jarat","tūrya","tapaḥ","grāma","doṣan","sarin","śṛtaṃ","vṛtty","idhma","śakty","rādho","adivā","aruṣa","rātha","paścā","bheḍa","ṭikka","cañcā","vākya","parāk","neṣṭā","kriyā","śrama","miśra","pañca","virāḍ","turya","rajaḥ","bheda","ānata","yatra","arhat","tāpya","jagac","ṭasat","saṅga","āyasa","vyāna","krūra","havya","śrotu","aṃśin","ālāla","pakṣa","śimbi","vastu","ghoṣa","paitṛ","dṛṣad","budha","nāsya","chada","taṇḍi","rukma","meḍhī","ādeśa","jīrṇa","sakhī","jayad","krīḍa","bāhya","rājan","rīṭhā","taṃsu","valka","moḍha","ājānu","hanta","dāvan","makṣū","antra","lābha","ratha","divas","khalī","viṣṭi","āśaya","vāhli","dattā","smṛti","itara","ārtha","rohit","mukti","uṣṭra","mudga","ṛdhaṅ","āśita","raṇya","galla","palla","alopa","lepya","dahra","śvāna","kakum","asura","sakti","śūlya","campa","vṛthā","āsura","grāva","māghī","sutyā","karbu","nalva","kāmya","yāska","apāpa","mūrta","narma","ādara","vṛṣad","tuṇḍi","āpāka","takra","śiraś","yaṣṭī","sarpi","cakrī","dīpta","kīdṛg","divya","kārti","kārya","marta","vapra","dṛśya","kadru","tantv","bhaṭa","bhūta","vyājī","vyāḍi","śvāsa","kambu","gañja","siṃha","mālla","bṛhaḍ","śukti","amanī","jagaj","apāda","pūṣaṇ","repha","karka","asatī","antaḥ","asoma","sataḥ","aṣṭhi","madhv","valli","pṛtha","jahat","harṣa","kaṅka","lalla","ulūta","dṛḍha","bṛhaṭ","arcya","tṛpta","ramya","vapuḥ","śūdrā","prīta","svaru","mṛdha","hṛṣṭi","gaura","sevya","poṣṭṛ","tuṣṭi","śapta","manas","grāsī","sarjī","jihma","śāmya","sajjī","japya","sanni","sarpa","druma","tūrṇa","suvar","tviṣi","tāvan","priya","premā","sāyam","śānty","sākaṃ","vaṇiṅ","nagna","khura","bhava","pakti","śroṇī","kīrti","vapur","īrita","tṛpti","riṣṭa","dātra","arvāk","jihmī","upāya","śiphā","laṅkā","pātre","sikta","yudhā","khalu","kṣura","karṣa","sphut","vyuta","prāya","medaḥ","jiṣṇu","śapha","dadru","kakub","snāyv","mūtra","kṣoṇī","pājas","upamā","parva","asita","marun","paraś","vrīhi","amṛṣā","āgama","muhur","kaṃsa","kānti","śṛṅgi","udaya","āruṇa","tṛṣṇā","patti","rājñī","īśāna","jalpa","sarid","kṛtta","irikā","asāmi","paṅka","śayyā","kṣayi","śasta","pāyin","aṅgha","saika","vyayī","vedha","vivāc","vibhū","nikta","janma","camat","bhujā","sākṣī","śarya","huṣka","ghāta","lekhā","śyāva","puraṃ","hiṇḍī","chala","ardha","sṛṣṭa","tānta","śuṇḍa","khara","raśmi","śarma","ghoṇā","atana","majjā","pluta","visṛt","medas","śūdra","phaṇī","varma","reṣma","aguṇa","ahima","dasra","vātsī","antas","lolad","araṇi","tādṛg","śiras","dākṣa","vṛṣṇi","śauca","suhṛl","droṇī","yakṛt","apāna","śotha","anuja","tuṇḍa","gantu","īrṣya","yābha","vṛnta","caṇḍi","paila","ceṣṭā","tatra","pātra","tejaḥ","nyūna","rauma","balāt","śunaḥ","yāvac","rājya","bhāla","aneka","jvala","khale","aśita","krīḍu","pṛṣṭi","aśīta","iṣita","vaṣaṭ","caṭat","yādas","śakṛn","svasṛ","plīha","syūma","tikta","prahā","cilla","asana","sasni","campū","bhiru","pramā","virāṭ","druhu","pauti","ajāmi","varta","agada","madra","śālva","vṛndā","śreṇī","sāpta","cārin","mrita","janas","suhṛj","prāty","tapya","patad","śruta","hṛdya","anila","śobha","yātrā","taḍid","vyoma","gaṅgā","sātmī","vettṛ","palli","laghū","kopin","mitrī","rātry","ābila","mukta","hasta","bhṛgv","pauro","yajña","durga","hṛṣṭa","veśya","ahīna","sumad","śaṣpa","bhūry","bhūri","amata","bahiḥ","yukti","caurī","tāṇḍi","śānti","citta","śākta","pīṭha","saura","bhūmī","viyac","cavya","jñeya","nibha","bhuvi","vaṇig","aśman","jhaṣa","ṣaṭka","dārva","mādra","anita","sāsnā","bṛhal","muhuḥ","āmana","bhīti","mānya","niṣka","raṃsu","dhenu","ādāra","nabha","gṛhyā","amāna","trika","jaṅga","snāyu","jālin","kaḍat","kumud","mahat","laghv","upāka","dhrāj","taila","aloka","vapuṣ","aurva","araṇī","maṭha","mitho","śarat","calad","darvi","svāpi","jraya","vyāja","śabda","citra","cūrṇī","rodha","paraḥ","ākara","rādha","śaṇḍa","sakhi","kṣama","dhura","juṣka","jambu","vṛkṣa","drava","lakṣī","vācas","catuḥ","uśīra","paṅgu","caryā","adhri","nigha","pṛtsu","bahir","rajas","naṭṭa","ajara","cetaḥ","śuṅgā","jīvad","yaśaḥ","hṛtsv","tavya","gadin","vyūha","matta","ruṣad","śuṇḍā","khanī","gaṇḍū","sāyaṃ","bhāṣā","dhāra","ghana","bodhi","jñāta","dasyu","hrada","vrīhy","sanna","gāṇḍī","vrīḍā","vibhu","darad","sajya","veṣṭa","tantu","yoṣit","kakud","vṛkṇa","varṣa","vyāpi","tamas","catur","chāyā","vaṅka","śarva","alasa","paras","aśata","kumba","nyāsa","sādhv","sakṛl","bhoja","ṣaṇḍa","śimbī","valmī","lakta","srota","tarṣa","phaṇa","rohat","prāṇa","avaka","tuṅga","mauda","tumbī","diṣṭi","haṃsī","stava","pātnī","pūrva","kanyā","śrita","sumna","kuṭṭa","śuṣma","tejas","vīpsā","gauri","kuḍya","amama","jantu","moghī","dvija","mayas","icchā","taṇḍā","yodha","anaya","tulya","dvita","kutas","ṣoḍhā","nāṭya","syona","kalka","aditi","āsāra","mādhu","śyāna","kandu","apnas","svana","silha","gāthā","arati","apuṃs","catuṣ","khilī","krīḍā","puṣya","kacvī","mokṣa","ṭaṅga","kṣoṇi","maṅki","kāpya","grīva","mitra","namas","saṃja","sārāt","haste","vairi","naiva","yajur","akṣṇa","dhita","hiṃsā","āpāda","tarka","saras","avaśa","bhāva","prasū","rodho","yaśaś","ṭaṅka","śakṛt","parut","agṛha","hotra","jūrṇi","hārya","graha","kutsa","tantī","dhūna","guñja","dadhi","prada","cakru","kāntā","tuṅgī","varti","ākulī","jihvā","ahuta","śopha","pāñci","tarku","dūṣya","leṣṭu","haṭṭa","adhas","talpe","paktṛ","ayuga","jhāṭa","majja","hotrā","upeta","plava","sveda","cyava","kheda","pāṭha","heṣas","gutsa","kaṇḍa","kanda","soḍha","arcis","śaraj","bhidā","mahar","jagat","magha","prāpa","śṛṅgī","ādeya","dīpti","dvīpi","kṣāra","vāntī","vīthī","śubha","khela","grāme","raṅga","bhṛta","akṛta","stuta","apūpa","bhaya","kiyat","jarin","yāvad","vacaḥ","dhāsi","yaṇva","vacas","abala","bhūṣā","khola","amita","trāta","paṭṭi","pṛśni","aleśa","vastv","apāra","arśas","janar","rūḍhi","avāra","śāṇḍa","hrīta","ḍhola","jatru","riṣya","anīca","pāṇḍv","cuccu","kakṣa","kreya","āśira","ajaya","jaras","tṛṣṭa","marma","cintā","varṇi","phala","acala","pāṇḍu","marul","adeva","upaka","dharā","ṣaṣṭi","vella","ūrjas","yugya","ucita","aṣṭrā","ahata","śleṣa","nabho","argha","tatas","alāta","diddā","śampā","jagan","karma","jvālā","saraḥ","huḍuk","tāṇḍa","śipra","aśana","aroka","dyota","huraś","ahaha","lobha","āpāta","mantu","śalka","vakrī","āsana","cāṣa","kaḍa","bali","ahaś","yāpa","nāvy","sūti","pāri","vidu","etat","danu","lāṭa","aṣṭā","kaśa","viḍa","kīra","kṣun","girā","jaḍī","diśo","māni","aiḍa","bahu","jānv","mano","āmla","hari","dāśu","tvak","oman","dyut","sina","rāhu","cupa","mātṛ","ākhu","kāka","bala","sāra","busa","anyā","śiti","vāha","hāra","mahi","usrā","tamo","dṛśa","ogha","dviṣ","menā","sūcy","vṛta","jaḍa","peli","cārv","avāg","mita","śāka","śāli","nadī","dauḥ","sūra","poṭa","kapi","vasā","anya","gaya","śīta","añji","vīṭa","kārā","āmra","mīvā","loka","ayaś","bhrū","rujā","aṣṭa","lāsa","tato","āṇḍa","āśis","satī","iṣṭi","kata","nara","kāśī","medo","tanū","maga","śini","mṛṣā","tvad","sāla","jani","sṛka","mūka","sita","pīlu","sute","poṣa","gavi","srug","hṛṣi","melā","ādya","ukta","tūṇa","hāla","siti","prāk","mati","guha","deha","gara","lola","hara","ambu","holā","tapo","nabh","jātū","roha","jana","iyat","tāla","horā","śvaḥ","kāku","tāpa","vāṇī","guḍa","vājī","pāra","ācyā","naga","mora","ukha","vāṇi","dānu","hotṛ","avas","hata","pūna","sīra","prāg","pāna","astu","doṣā","devī","gīta","pūpa","bāla","ūhya","apāk","adri","asṛg","yuvā","kīri","setu","helu","guru","rāśy","jaṭā","māya","reto","gale","maṣi","dvai","kuṭa","lipi","pilu","pare","gila","rodo","pīva","hanu","nuta","araṃ","uraś","kuśa","ārya","śava","sāhi","tarī","mudā","aṅgī","asac","cira","kāṇa","moha","sinī","saha","arus","dāla","atas","sūci","vaha","nāḍi","kaṭa","pūgī","dāna","devṛ","dṛti","potṛ","pulu","ūḍha","sṛga","jano","śāri","śīra","nair","nala","purū","nija","saho","vaśa","baṭu","ṛghā","mama","kāmi","seka","aptu","parī","kāśū","mṛgī","ūrṇa","etad","śipi","ḍāla","īpsu","okas","aṃśa","cita","yāda","mūṣī","hīhī","kikī","gehe","hirā","asmi","tvaṃ","bida","pitā","hema","cīna","pūṣa","kiṭi","rumā","kāśi","nais","jarā","ūrja","aṃhu","śāṭī","yaty","pada","atra","aila","muni","ārti","mācī","yāga","jāty","kāma","śāla","java","laba","abja","jatū","aśri","asra","āsru","īrya","haya","ātta","anta","jhāṃ","śītī","ambā","yāva","gaha","rīti","tāpī","smat","kopa","gaja","laṭa","śeṣa","timi","yādo","rājī","līna","īṣad","sīmā","aṃśu","muny","mahā","ruta","roga","asma","yogi","gopa","māma","nemi","dāma","kṛtī","tūṣa","dolā","hīra","kuha","nānā","dāha","glau","śāna","gāna","iṣṭa","maha","tāḍī","veśa","suṣi","loma","veṇi","agnā","pītu","śaśī","sano","laya","śāra","gātu","urvī","ugra","ibha","śala","naiṣ","sāmi","pācī","kara","vedi","tila","ceto","divā","maṣī","kola","mūṣā","vīti","śiva","nīra","mīna","avat","nīti","mara","yātṛ","ātma","gadā","atad","tośa","pādū","caṇa","ukṣa","gosa","mṛta","dīdi","sūcī","kūṭa","gurv","nona","manu","deya","maru","pūya","mṛdv","trir","tisṛ","vṛti","jīra","tata","āviṣ","mūla","sītā","vayo","guda","nava","kiṇa","heti","sīma","ravi","toka","kṛṣī","sanī","keli","cīra","arśo","vāśī","yama","gala","rāji","bila","tuvī","bhoḥ","kṛṣi","tvan","anti","nāḍa","pata","triḥ","vāpa","ahaḥ","peṣī","cola","yātu","asva","śuni","ādhī","purā","āvir","viṭi","tuṣa","kuśi","māra","sula","sava","senā","dūṣi","sena","rajo","kṛśa","sāma","pūga","śālī","dāta","upta","keśa","saci","dādū","ubhā","ijya","dāda","payo","revā","hola","dāsa","para","arṇo","pāry","diva","dauṣ","śepa","vaco","kīśa","kṛti","hetu","kāla","meṣa","dāsī","jayā","jātī","gava","vāya","nāva","mada","lūna","āśir","lāla","lāḍa","rāta","jara","svar","sūna","koṣa","hala","sṛta","dāya","arcā","vātī","suga","nāku","sura","maśa","tadā","veya","cano","pitṛ","tūla","jāyā","vīci","jīva","tura","dāru","coda","loṇa","mātā","ārāt","jyog","dina","taṭa","tṛca","hita","śity","aham","phut","nīpa","kacu","vaśi","upti","āpad","goṇa","jahi","jīta","pāṇī","ṛkṣa","jhaṅ","prāṅ","śimi","cūta","sāsi","pāyu","sevi","arya","vīṇā","ahan","vāna","vela","viṣū","cedi","hūta","veṣa","viṣa","phet","kaṭu","śilā","uras","sutī","roṣa","sāri","nimi","ūṣma","pava","śilī","catū","uṣṇa","suma","yūpa","utsa","cīrī","yuta","cāpa","jman","līlā","kuhā","aśrī","syād","śāly","śira","śāha","tvaṅ","udra","ṭera","jūti","ṛkṇa","gata","pheṭ","gnās","sitā","sara","goṣu","paro","vāco","śaṇa","dvir","naḍa","tara","nāli","meru","sāda","tana","tejo","stry","uṣṇī","dari","kaṭi","śaka","nāda","vegi","apas","kuhū","baka","vaṭa","āyat","evam","śāpa","guṇī","manā","māla","kaca","mirā","jānī","yāta","cama","vaśā","rati","īdṛś","idam","hasa","kośa","rāsa","rahī","yāna","doha","dūra","gaty","kadā","siji","koli","bāhu","latā","bahī","meha","yaji","rāmā","vasu","ājya","ṛjra","gṛha","vāyv","sruk","peśī","rayi","śiro","helā","cāru","roma","sanā","bhos","āsya","avāc","kṛpā","dara","kīla","sadā","tālī","bīja","bāṇa","dhur","mayo","heya","naṭa","mṛdā","pāku","sīsa","nīlī","gira","rāṇa","ādhi","āyus","niśā","heḍa","pika","tārā","tṛpa","asti","tāḍa","samī","abhī","toya","paṇa","kṛmi","māna","smad","atho","śāda","pitr","śaśi","toda","ājñā","ruci","vāji","hāsa","giri","veṇī","kūdī","śuno","paṭa","dava","cera","gayā","enas","niji","paśv","snuk","ucca","stha","tvag","māhā","tūṇī","pāda","sūty","vāyu","pāśa","yuva","kiki","kṛta","aṭṭa","dūre","śvan","preṣ","punā","nīca","hava","soma","asad","jatu","kaṇa","aśva","śūra","yava","navī","jānu","nyag","rola","leha","lepa","etaj","śūla","pati","camū","pūta","nyak","sthā","ikṣu","sacā","ṛśya","surā","laga","sana","oḍra","peṭa","yato","nāsā","śacī","triy","parā","bisa","sārī","amla","śrut","phat","mṛdu","puṃs","lāja","aśni","vaca","bāhv","vema","pāpa","īśin","mūṣa","rasa","uṣaḥ","mūra","uṣar","dīna","jaya","pitu","paya","ayaḥ","māda","rāya","tṛṣu","kṣmā","ramā","veda","maka","tuvi","kuhu","moda","dhig","mṛdū","edha","citā","dhmā","vāma","saro","rāśī","nada","kṛka","kuca","atri","namo","dola","mṛga","kāru","jala","nāśa","mālu","śāma","gaḍu","mṛjā","keśi","koka","nāri","ayas","pāli","devi","gola","tāna","ārta","rasā","vāso","ahar","rāgi","sūta","lūma","alpa","kṛśī","indu","kālī","reṇu","guhā","rada","deśī","tanv","vasv","pūra","māyi","jāta","aṃsa","kṛpa","citi","pula","ārṣa","alaṃ","yāma","kalā","śūka","javā","bhās","loga","viṭa","śata","kāsa","neya","kṣud","yadu","sirā","kāca","asṛṅ","āsan","nadi","lāba","māsa","omyā","akkā","rāja","ruṣā","āyur","bhūr","kila","muru","śāhi","kāsū","khāṭ","tīra","tṛṇa","śāsa","mūlī","loca","ukti","hāyi","tṛṣā","gāli","vami","āṅga","daśa","śālā","joṣa","deva","sama","kari","vāṭa","śoṇa","raha","nama","doṣa","sūnu","maṇi","kāra","tola","akṣi","nīcā","kuru","agre","cāṭa","varī","athā","jeta","viṣu","raya","adhi","asan","aṅga","rāyo","ghṛṅ","pāma","śālu","gaṇi","vane","yoga","moṣa","paca","jāmi","netṛ","saya","strī","gati","koṭa","ahaṃ","pūjā","kati","devy","tanu","vādi","vedy","anna","tika","pūti","naiḥ","arṇa","jale","maya","śani","vāda","meda","hṛta","ketu","kala","vṛka","īryā","śāta","gaḍa","śoka","avāṅ","yoni","śami","pīvo","lūtā","śibi","rāti","udak","rohi","tāta","sūtī","saṭā","raṇa","vala","yata","rāśi","cūḍā","geya","cara","caṭu","samā","hṛdi","naiś","āpat","dūrī","puru","uṣma","asaj","dala","dāva","coḍa","kora","nṛpa","dūṣa","paru","pāre","rākā","dūta","uccā","vapu","ojas","avāk","śīla","puri","pāvā","viha","agra","pṛṣa","dviṭ","nāka","vāra","vṛṣā","caru","tati","vāla","bṛsī","narī","pāṇi","udaṅ","yāsa","vapā","paṭu","śaśa","hetv","kuto","diti","mala","sato","sūda","kuṭī","aśru","aṇḍa","gāja","huta","nāga","nata","taru","pāla","nāṭa","hary","ḍīna","śuka","pāṭī","homa","darī","rāga","kali","toṣa","śama","vāka","tiro","picu","bhru","mayu","yati","śeva","tari","pāṭa","huḍa","jaṭa","pāṇy","ciri","gīti","śiśu","aruṣ","dātṛ","keta","cela","nīvī","āyuṣ","pāta","vāja","asṛk","kaśā","goji","itas","jina","nāla","jyok","sani","kaṣā","asta","dauś","etan","āpta","māṣa","agni","īṣan","kena","tvat","leśa","adha","dura","kaṣa","tyaj","śāva","śūna","pāka","nahi","hima","uraḥ","adya","utka","koṇa","māyā","hāni","mata","nāḍī","ṛṣva","duvo","śāṇa","śivā","lava","niśi","dāśa","hāta","koṭi","purī","sāya","veṇā","hyaḥ","suta","dvis","āvṛt","rogi","śila","śoṣa","kana","śatā","daur","kava","vega","velā","kekā","svaḥ","bhra","śatī","deśa","cāṭu","pavi","vāry","reta","tris","puṭa","kāśa","pāya","arka","koṭī","moca","jaja","ūrṇā","kīṭa","nāgī","kūla","tulā","vora","dvāḥ","ayuj","gurū","svaś","veṇu","yuga","rāma","aśma","pīna","alam","vinā","ulkā","vṛji","livi","īṣat","kaṭī","simā","jāra","daka","divo","cetī","sūri","hīna","jāmī","asau","vācā","māṇi","ākta","śāci","paśu","hula","vāṇa","uṣat","kāpī","kṣam","nārī","kṣut","rūpa","naya","jaṭi","geha","pala","śucī","ajña","śaru","aram","mana","dvār","kuṭi","jāti","gopī","sutā","hiri","sūnā","śucy","kāya","naṭī","adas","dayā","mṛti","cora","vaśī","tālu","gaṇa","maṣy","vīra","vara","kula","juhū","kṛpī","vana","valī","nīḍa","kuṇi","cala","śman","jāla","nema","lālā","āśīr","druh","thūt","catu","srag","cāra","sado","vāpī","sevā","vāhi","māri","agha","ruru","rata","ṛṣṭi","tama","vīḷu","āvis","māṃs","mṛḍa","kūpa","vāta","iḍas","yaśo","mura","pota","śoṇī","tāma","dīpa","śimī","tugā","arci","nīta","udag","asat","dṛśi","diśā","sānu","ūrmi","āgas","śamī","ṛbhu","puṃś","adma","teja","japā","tala","udan","apsu","guṇa","mālā","pīta","raja","sādi","bahv","hāḍi","śuna","vāsa","dhūr","vāsu","hali","bhṛt","drāk","ahas","vṛṣa","nati","abda","galv","loha","sūpa","vayā","śuci","bījā","goṇī","gada","vida","manv","dama","yadā","nīla","pīḍā","aṅka","raho","vali","anas","tāra","kākā","neṣa","guṇi","puro","jita","ṭīkā","vāri","seṣu","sālā","ripu","āyuḥ","lopa","gama","vāli","dhik","daśā","vīta","mahī","śṛta","kelī","japa","pura","kavi","dyau","nāra","sācī","nāma","mūta","gokā","sāci","tapa","divi","dāra","śara","akṣa","sva","ilā","kāt","gāṃ","mṛn","oha","vāṭ","yut","pūr","eṣa","uśī","ādi","sma","āḍi","uṣa","gor","dhī","ṣaṭ","dyu","hal","uda","uru","tac","āre","āṭi","ṛta","niḥ","īra","dah","svī","naḍ","umā","vāk","āla","śva","puṃ","hyo","hṛd","ahī","dṛk","dam","eno","eṇa","ita","vāḥ","āśā","āyu","vāg","āji","san","yāt","ṛdū","iṣa","uḍu","eka","pūt","div","nāv","sti","viṇ","pha","taj","iha","cīt","mac","ślu","khe","gha","viḍ","ota","urā","paḍ","śam","yan","ṛte","nau","bha","ama","tan","tya","sig","āpo","mṛc","eḍa","kiṃ","ūpā","uṭa","ghu","saj","eva","dat","sṛk","ṛṣi","ina","bhṛ","tri","dīv","sub","āpi","ṛti","vat","nai","oka","pum","yad","śry","aya","āca","nis","dāś","yac","ūha","apa","duḥ","ṛju","ṛjū","vār","viṭ","dṛg","yaṅ","viś","dvā","dvi","ojo","cin","ahi","doḥ","ṛtu","elā","ūṣa","has","kva","niṣ","mud","bhū","iḍa","amu","uṣo","eta","ana","uṣā","pat","aṇū","nār","ṛtī","āśu","vāc","dvy","āma","kat","gav","iva","kim","jit","gīs","śvo","asi","ruṅ","ali","try","vāṅ","ūna","aṇu","ava","ayo","man","tva","urī","ruk","duś","cha","iṭa","ati","dus","huṃ","ago","tūr","guṃ","irā","sūt","āśī","yud","kha","gir","tat","gnā","hak","dru","yat","ekī","iṣu","āra","duṣ","ūrī","nir","yaṇ","dha","sad","svā","kal","tha","jha","gīḥ","liṅ","śaṃ","pan","hṛc","jñu","uro","hum","rai","ūru","ṣaḍ","ḍha","jyā","pṛt","mṛt","kad","śrī","hiṅ","hṛt","amā","duh","bho","mṛd","mām","dyo","nañ","ṣaṇ","dik","nas","āke","ūlī","tiṅ","prā","dut","dig","paj","dor","sac","tad","gīr","aṇī","ṛṇa","ūti","diṅ","sat","mṛl","jña","kṛp","buk","ehi","aga","aho","avi","śvā","sup","ṭha","hṛj","asu","rug","ari","īha","dur","āya","mat","tuj","pud","āḍī","dṛṅ","pac","īṣā","hrī","gīṣ","aru","pad","eṇī","tur","mad","kṛt","āli","īśa","śīt","cic","cid","nid","iḍā","aja","ala","āho","hṛl","hṛn","kam","iti","cit","bhī","idā","bhā","niś","kṣu","veṭ","kṣā","goṣ","ara"];
var FIRST_MEMBERS = new Set(FIRST_MEMBERS_LIST);
FIRST_MEMBERS_LIST = null; // free memory

function splitCompound(word) {
  if (!word || word.length < 5) return null;
  var w = word.trim().toLowerCase().replace(/[ḥṃ]$/, ''); // strip final visarga/anusvara
  var results = [];

  for (var i = 3; i < w.length - 1; i++) {
    var left = w.substring(0, i);
    var right = w.substring(i);

    // Direct match
    if (FIRST_MEMBERS.has(left) && right.length >= 2) {
      results.push({first: left, second: right, sandhi: false});
    }

    // Sandhi: ā at split point → a + ā (most common compound sandhi)
    if (left.length >= 3 && left[left.length - 1] === 'ā') {
      var base = left.substring(0, left.length - 1) + 'a';
      if (FIRST_MEMBERS.has(base) && right.length >= 2) {
        results.push({first: base, second: 'ā' + right, sandhi: true, rule: 'a+ā→ā'});
      }
    }
    // Sandhi: e at split → a + i/ī (guṇa)
    if (left.length >= 3 && left[left.length - 1] === 'e') {
      var base = left.substring(0, left.length - 1) + 'a';
      if (FIRST_MEMBERS.has(base) && right.length >= 2) {
        results.push({first: base, second: 'i' + right, sandhi: true, rule: 'a+i→e'});
      }
    }
    // Sandhi: o at split → a + u/ū (guṇa)
    if (left.length >= 3 && left[left.length - 1] === 'o') {
      var base = left.substring(0, left.length - 1) + 'a';
      if (FIRST_MEMBERS.has(base) && right.length >= 2) {
        results.push({first: base, second: 'u' + right, sandhi: true, rule: 'a+u→o'});
      }
    }
  }

  // Prefer longest first member
  results.sort(function(a, b) { return b.first.length - a.first.length; });
  return results.length ? results : null;
}

// ── NUMERAL DETECTION (Whitney §475–488) ──────────────────────────────────────
var SANSKRIT_NUMERALS = [
  // Cardinals + common combining forms
  {pre:'eka',    label:'eka- (1)'},
  {pre:'dvi',    label:'dvi- (2)'},
  {pre:'dvā',    label:'dvā- (2)'},
  {pre:'tri',    label:'tri- (3)'},
  {pre:'catur',  label:'catur- (4)'},
  {pre:'cataṣ',  label:'cataṣ- (4, f.)'},
  {pre:'pañca',  label:'pañca- (5)'},
  {pre:'ṣaṣ',    label:'ṣaṣ- (6)'},
  {pre:'ṣaḍ',    label:'ṣaḍ- (6)'},
  {pre:'sapta',  label:'sapta- (7)'},
  {pre:'aṣṭa',   label:'aṣṭa- (8)'},
  {pre:'aṣṭā',   label:'aṣṭā- (8)'},
  {pre:'nava',   label:'nava- (9)'},
  {pre:'daśa',   label:'daśa- (10)'},
  {pre:'daś',    label:'daś- (10)'},
  {pre:'ekādaśa', label:'ekādaśa- (11)'},
  {pre:'dvādaśa', label:'dvādaśa- (12)'},
  {pre:'viṃśati', label:'viṃśati- (20)'},
  {pre:'triṃśat', label:'triṃśat- (30)'},
  {pre:'catvāriṃśat', label:'catvāriṃśat- (40)'},
  {pre:'pañcāśat', label:'pañcāśat- (50)'},
  {pre:'ṣaṣṭi',   label:'ṣaṣṭi- (60)'},
  {pre:'saptati',  label:'saptati- (70)'},
  {pre:'aśīti',    label:'aśīti- (80)'},
  {pre:'navati',   label:'navati- (90)'},
  {pre:'śata',   label:'śata- (100)'},
  {pre:'sahasra', label:'sahasra- (1000)'},
];

function detectNumeral(word) {
  if (!word || word.length < 4) return null;
  var w = word.trim().toLowerCase();
  for (var i = 0; i < SANSKRIT_NUMERALS.length; i++) {
    var n = SANSKRIT_NUMERALS[i];
    if (w.startsWith(n.pre) && w.length > n.pre.length + 1) return n;
  }
  return null;
}

// Exocentric-bahuvrīhi guard for numeral compounds: numeral + body-part or
// possessive-attribute second member ("four-armed", "three-eyed", "one-leafed",
// "three-horned", "ten-charioted") denotes an external referent, not a dvigu
// collection/price (W0.1 restriction; H9109 audit rows: caturbhuja, dvipada,
// tripadā, trinetrā, triśirā, sahasradhāra, sahasrahasta, sahasraśīrṣā;
// GTD ZSN residuals: ekaparṇā, triśṛṅga, daśarathaḥ).
var NUMERAL_BV_BODY_PARTS = ['bhuja','pada','padā','pād','netra','netrā','śiras','śirā',
  'śīrṣa','śīrṣā','dhāra','hasta','karṇa','mukha','vaktra','locana','aṅgula',
  'aṅgulī','aṅguli','oṣṭha','jihvā',
  'parṇa','parṇā','śṛṅga','śṛṅgā','ratha','rathā'];

function numeralPointsBahuvrihi(word) {
  var sp = typeof splitCompound === 'function' ? splitCompound(word) : null;
  if (!sp || !sp.length) return false;
  // Require the first member to match the numeral stem itself, not a longer
  // stem that merely begins with it (e.g. daśarathaputraḥ → daśaratha + putra,
  // whose raw split[0] is daśa + rathaputra).
  var num = typeof detectNumeral === 'function' ? detectNumeral(word) : null;
  var fm = typeof firstMemberOf === 'function' ? firstMemberOf(word) : null;
  if (num && fm && foldStem(fm) !== foldStem(num.pre)) return false;
  var second = sp[0].second.toLowerCase().replace(/[ḥṃ]$/, '');
  for (var i = 0; i < NUMERAL_BV_BODY_PARTS.length; i++) {
    if (second === NUMERAL_BV_BODY_PARTS[i] || second.indexOf(NUMERAL_BV_BODY_PARTS[i]) === 0) return true;
  }
  return false;
}

// ── CASE ENDING DETECTION (for aluk check) ───────────────────────────────────
// Check if a word has a visible case ending in the FIRST member
// Typical aluk endings preserved inside compounds: -e (loc), -i (loc of i-stems),
// -au (loc of a-stems or nom.du), -āt (abl), -āya (dat), -ena (inst), -asya (gen)
function detectAlukEnding(word) {
  if (!word || word.length < 5) return null;
  var w = word.trim().toLowerCase();
  // Try to split: look for known case endings mid-word
  var patterns = [
    {re:/^(.{2,})(eṣu)(.{2,})/, ending:'eṣu', vibh:'loc.pl.'},
    {re:/^(.{2,})(ebhyaḥ)(.{2,})/, ending:'ebhyaḥ', vibh:'dat/abl.pl.'},
    {re:/^(.{2,})(āya)(.{2,})/, ending:'āya', vibh:'dat.sg.'},
    {re:/^(.{2,})(asmai)(.{2,})/, ending:'asmai', vibh:'dat.sg.'},
    {re:/^(.{2,})(asya)(.{2,})/, ending:'asya', vibh:'gen.sg.'},
    {re:/^(.{2,})(ena)(.{2,})/, ending:'ena', vibh:'inst.sg.'},
    {re:/^(.{2,})(āt)(.{2,})/, ending:'āt', vibh:'abl.sg.'},
  ];
  // A bare regex match is not evidence: āt/āya/ena also occur mid-word by
  // sandhi (duḥkha+atīta → duḥkhātīta, nyāya-). Accept an ending only when a
  // compound split puts it at the end of the first member and the stem in
  // front of it is a real stem (has a vowel).
  var sp = typeof splitCompound === 'function' ? splitCompound(word) : null;
  function plausibleAluk(ending) {
    if (!sp) return false;
    return sp.some(function(s) {
      var first = (s.first || '').toLowerCase();
      if (!first.endsWith(ending)) return false;
      var stem = first.slice(0, first.length - ending.length);
      return stem.length >= 1 && /[aāiīuūṛeo]/i.test(stem);
    });
  }
  for (var i = 0; i < patterns.length; i++) {
    var m = w.match(patterns[i].re);
    if (m && plausibleAluk(patterns[i].ending)) return {ending: patterns[i].ending, vibh: patterns[i].vibh};
  }
  // Classic aluk: -i/-e in first part for loc.sg. (yudhi-, divi-, grāme-)
  // These are short, detect known patterns
  var alukKnown = [
    {pre:'yudhi', vibh:'loc.sg. (yudh-)'},
    {pre:'divi',  vibh:'loc.sg. (div-)'},
    {pre:'grāme', vibh:'loc.sg. (grāma-)'},
    {pre:'vane',   vibh:'loc.sg. (vana-)'},
    {pre:'pure',   vibh:'loc.sg. (pura-)'},
    {pre:'kule',   vibh:'loc.sg. (kula-)'},
  ];
  for (var k = 0; k < alukKnown.length; k++) {
    if (w.startsWith(alukKnown[k].pre) && w.length > alukKnown[k].pre.length + 1) {
      return {ending: alukKnown[k].pre, vibh: alukKnown[k].vibh};
    }
  }
  return null;
}

// ── UTTARAPADA MARKER WORDS (from Pāṇini sūtras via Kulkarni & Kumar 2013) ──
// If the second member (<em>uttarapada</em>) matches one of these lists, we can suggest a case
var UTTARAPADA_MARKERS = {
  // dvitīyā (acc): right member is typically a ktānta (p.p.p.)
  // patita/mukta/cyuta/apeta sit only in pañcamī (their examples are ablative);
  // trāta sits in tṛtīyā (the agent of √trā is instrumental); sukha is both
  // accusative (muhūrtasukham) and dative (gosukham).
  dvitīyā: ['gata','atīta','śrita','āśrita','sthita','prāpta','sukha','āgata','upagata',
             'abhigata','hata','kṛta','bhūta','jāta'],
  // tṛtīyā (inst): means/instrument
  tṛtīyā: ['artha','kalaha','yuddha','saṃvāda','trāta'],
  // caturthī (dat): purpose — F=87%!
  caturthī: ['artha','bali','hita','sukha','rakṣita','śālā','dāru','mṛttikā','aṭana',
             'lobha','yogya','kṣama','priya','upayogya'],
  // pañcamī (abl): fear/separation — F=87%
  pañcamī: ['bhaya','bhīti','bhī','bhīta','mukta','cyuta','patita','apeta','bhraṣṭa',
            'vivikta','dur','ūna','hīna','stena'],
  // saptamī (loc): skill/competence
  saptamī: ['śauṇḍa','kuśala','nipuṇa','paṇḍita','siddha','dakṣa','pravīṇa','cheka',
            'pāṭava','prājña','vidagdha','abhijña','āsakta','rata','lubdha']
};

// Right members that are kṛdanta (verbal nouns) or ktānta participles. Used
// only to raise an «ambiguous» flag: a kṛdanta uttarapada fits both
// upapada-tatpuruṣa and vibhakti-tatpuruṣa (kṛṣṇaṃ śritaḥ), so on its own it
// must never assert «Да».
var KRDANTA_MARKERS = ['gata','jāta','śrita','kāra','gāmin','grāhin','vāsin','trāta',
                       'hata','kṛta','bhūta','prāpta','sthita','āgata','upagata',
                       'abhigata','atīta','āśrita','ja','śayana'];

// Check if uttarapada matches any marker list

// ── LOST-PATH DIAGNOSTICS ────────────────────────────────────────────────────
// For each option-node, explain WHY the user might have ended up here incorrectly
var LOST_DIAGNOSTICS = {
  ask_km_type: function(word) {
    return L(
      '<strong>Вы на шаге выбора подтипа karmadhāraya.</strong> Если ничего не подходит, возможно:'
      + '<br>• Если в виграхе части стоят в <em>разных</em> падежах, на вопрос об одинаковом падеже ответьте «Нет».'
      + '<br>• Слово вообще <strong>bahuvrīhi</strong>: весь композит описывает <em>внешний</em> объект (род ≠ роду правого компонента). Проверьте вопрос о роли всего композита.'
      + '<br>• Если первый элемент — числительное и итог обозначает совокупность/цену → это <strong>dvigu</strong>: выберите последний вариант.'
      + (word ? '<br>Слово: <em>' + word + '</em>. Проверьте виграху: обе части в номинативе?' : ''),
      '<strong>You are selecting a karmadhāraya subtype.</strong> If nothing fits, perhaps:'
      + '<br>• If the members have <em>different</em> cases in the vigraha, answer "No" to the same-case question.'
      + '<br>• The word is actually a <strong>bahuvrīhi</strong>: the whole compound describes an <em>external</em> referent. Check the question about the function of the whole compound.'
      + '<br>• If the first element is a numeral and the compound denotes a collection/price → it\'s <strong>dvigu</strong>: pick the last option.'
      + (word ? '<br>Word: <em>' + word + '</em>. Check vigraha: are both parts in nominative?' : '')
    );
  },
  ask_tp_case: function(word) {
    return L(
      '<strong>Вы на шаге выбора падежа татпуруши.</strong> Если ничего не подходит, возможно:'
      + '<br>• Это не вибхакти-татпуруша, а <strong>karmadhāraya</strong>: обе части в одном падеже (номинатив). На вопрос об одинаковом падеже ответьте «Да».'
      + '<br>• Это <strong>upapada-tatpuruṣa</strong>: правая часть — kṛdanta (отглагольное). Проверьте, требуется ли дополнение слева.'
      + '<br>• Это <strong>prādi-tatpuruṣa</strong>: левая часть — превербальный префикс (pra-, vi-, sam-…). Вернитесь и проверьте.'
      + '<br>• Это вообще <strong>bahuvrīhi</strong>: весь композит — прилагательное для внешнего объекта.'
      + (word ? '<br>Слово: <em>' + word + '</em>. Какой падеж принимает первая часть при раскрытии (виграхе)?' : ''),
      '<strong>You are selecting the tatpuruṣa case.</strong> If nothing fits, perhaps:'
      + '<br>• It\'s not vibhakti-tatpuruṣa but <strong>karmadhāraya</strong>: both parts in same case. Answer "Yes" to the same-case question.'
      + '<br>• It\'s <strong>upapada-tatpuruṣa</strong>: right member is a kṛdanta. Check whether a complement is required on the left.'
      + '<br>• It\'s <strong>prādi-tatpuruṣa</strong>: left is a preverb (pra-, vi-, sam-…). Go back and check.'
      + '<br>• It\'s actually a <strong>bahuvrīhi</strong>: the compound is an adjective for an external referent.'
      + (word ? '<br>Word: <em>' + word + '</em>. What case does the first member take in the vigraha?' : '')
    );
  },
  ask_bv_sub: function(word) {
    return L(
      '<strong>Вы выбираете подтип bahuvrīhi.</strong> Если ничего не подходит, возможно:'
      + '<br>• Слово — вообще не bahuvrīhi, а <strong>tatpuruṣa</strong> или <strong>karmadhāraya</strong>. На вопрос о роли всего композита ответьте «Нет».'
      + '<br>• Род композита совпадает с родом правого компонента → не bahuvrīhi.',
      '<strong>You are selecting a bahuvrīhi subtype.</strong> If nothing fits, perhaps:'
      + '<br>• The word is not a bahuvrīhi at all — it\'s a <strong>tatpuruṣa</strong> or <strong>karmadhāraya</strong>. Answer "No" to the question about the function of the whole compound.'
      + '<br>• The gender matches the final member → not bahuvrīhi.'
    );
  },
};

function showNoneFits() {
  var diag = LOST_DIAGNOSTICS[current];
  var msg = diag ? diag(currentWord) : L(
    'Если ни один вариант не подходит, вероятно, вы ошиблись на одном из предыдущих шагов. Нажмите «← Назад» или используйте «⤳ Перейти к…» для навигации.',
    'If none of the options fit, you likely took a wrong turn at an earlier step. Press "← Back" or use "⤳ Jump to…" to navigate.'
  );
  var el = document.getElementById('none-fits-box');
  if (el) { el.style.display = el.style.display === 'none' ? 'block' : 'none'; return; }
  var box = document.createElement('div');
  box.id = 'none-fits-box';
  box.style.cssText = 'margin-top:10px;padding:10px 13px;border-radius:6px;border:2px solid #e0c97a;background:#fefaed;font-size:.82rem;line-height:1.6;color:#4a3500;animation:fadeIn .3s';
  box.innerHTML = msg
    + '<div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap">'
    + '<button class="btn-back" onclick="goBack()">← ' + L('Назад','Back') + '</button>'
    + '<button class="btn-jump" onclick="toggleQuickNav()">⤳ ' + L('Перейти к…','Jump to…') + '</button>'
    + '<button class="btn-back" onclick="restart(true)" style="border-color:#e0b898">↺ ' + L('С начала','Restart') + '</button>'
    + '</div>';
  var container = document.querySelector('.opts-col');
  if (container) container.parentNode.insertBefore(box, container.nextSibling);
}

// Number of the compound itself, from its final ending: 'sgnt' for the
// neuter singular (-am), 'dupl' for dual/plural. The dvandva and samāhāra
// steps are distinguished by exactly this ending.
function compoundNumberEnding(word) {
  var w = (word || '').trim().toLowerCase();
  if (/(am|aṃ)$/.test(w)) return 'sgnt';
  if (/(au|ou|āḥ|ū)$/.test(w)) return 'dupl';
  return null;
}

function getAutoSuggestion(nodeId, word) {
  if (!word) return null;
  var w = word.trim().toLowerCase();
  var p = detectPrefix(word);

  // ── ask_tp_numeral: numeral first member in tatpuruṣa branch (samāhāra-dvigu) ──
  if (nodeId === 'ask_tp_numeral') {
    var tpNum = detectNumeral(word);
    var tpNumFirst = firstMemberOf(word);
    if (tpNum && (!tpNumFirst || foldStem(tpNumFirst) === foldStem(tpNum.pre))) {
      // Numeral + body-part or possessive-attribute second member = exocentric bahuvrīhi, not dvigu.
      if (numeralPointsBahuvrihi(word)) {
        return {
          suggest: 'no', certainty: 'likely',
          msg: L('Числительное <strong>' + tpNum.label + '</strong> + часть тела или внешний признак → слово обозначает внешнего носителя признака (<strong>bahuvrīhi</strong>: «четырёхрукий», «однолистный»), а не совокупность/цену → вероятно <strong>Нет</strong>.',
                 'Numeral <strong>' + tpNum.label + '</strong> + a body-part or possessive attribute → the compound denotes an external possessor of the trait (<strong>bahuvrīhi</strong>: "four-armed", "one-leafed"), not a collection/price → likely <strong>No</strong>.')
        };
      }
      return {
        suggest: 'yes', certainty: 'likely',
        msg: L('Первая часть — числительное <strong>' + tpNum.label + '</strong> → вероятен <strong>dvigu</strong> (совокупность/цена).',
               'First member is a numeral <strong>' + tpNum.label + '</strong> → likely <strong>dvigu</strong> (collection/price).')
      };
    }
    return {
      suggest: 'no', certainty: 'likely',
      msg: L('Числительное в первой части не обнаружено → вероятно <strong>Нет</strong>.',
             'No numeral detected in the first member → likely <strong>No</strong>.')
    };
  }

  // ── ask_km_type: a numeral first member points at the dvigu option ──
  if (nodeId === 'ask_km_type') {
    var kmNum = detectNumeral(word);
    var kmFirst = firstMemberOf(word);
    if (kmNum && (!kmFirst || foldStem(kmFirst) === foldStem(kmNum.pre)) && !numeralPointsBahuvrihi(word)) {
      return {
        suggest: 'yes', option: 'r_km_dvigu', certainty: 'likely',
        msg: L('Первая часть — числительное <strong>' + kmNum.label + '</strong> → вероятен <strong>dvigu</strong> (<a href="https://ashtadhyayi.com/sutraani/2/1/52" target="_blank" rel="noopener" onclick="window.open(this.href); return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.52</a>): вариант «Числительное в первой части (совокупность/цена)». Проверьте, что итог обозначает совокупность или цену, а не внешний предмет.',
               'First member is a numeral <strong>' + kmNum.label + '</strong> → likely <strong>dvigu</strong> (<a href="https://ashtadhyayi.com/sutraani/2/1/52" target="_blank" rel="noopener" onclick="window.open(this.href); return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.52</a>): the «Numeral first member (collection/price)» option. Check that the compound denotes a collection or a price, not an external referent.')
      };
    }
  }

  // ── ask_tp_prefix: check if first member is a prādi preverb ──
  if (nodeId === 'ask_tp_prefix') {
    var prefixFirst = firstMemberOf(word);
    var firstPre = preverbForStem(prefixFirst);
    if (firstPre) {
      return {
        suggest: 'yes', certainty: 'definite',
        msg: L('Первая часть разбиения <strong>' + (prefixFirst || firstPre.label) + '</strong> — превербальный префикс' + (firstPre.label !== prefixFirst ? ' (<strong>' + firstPre.label + '</strong>)' : '') + '. Ответ: <strong>Да</strong> → prādi/gati-tatpuruṣa.',
               'The first member of the split, <strong>' + (prefixFirst || firstPre.label) + '</strong>, is a preverb' + (firstPre.label !== prefixFirst ? ' (<strong>' + firstPre.label + '</strong>)' : '') + '. Answer: <strong>Yes</strong> → prādi/gati-tatpuruṣa.')
      };
    }
    if (p && (p.type === 'avyaya' || p.type === 'su_dur')) {
      if (prefixFirst) {
        return {
          suggest: 'ambiguous', certainty: 'check',
          msg: L('Слово начинается с <strong>' + p.label + '</strong>, но разбиение даёт первую часть <strong>' + prefixFirst + '</strong> — проверьте, преверб ли это.',
                 'The word starts with <strong>' + p.label + '</strong>, but the split gives <strong>' + prefixFirst + '</strong> as the first member — check whether it is a preverb.')
        };
      }
      return {
        suggest: 'yes', certainty: 'definite',
        msg: L('Первая часть — превербальный префикс <strong>' + p.label + '</strong>. Ответ: <strong>Да</strong> → prādi/gati-tatpuruṣa.',
               'First member is a preverb <strong>' + p.label + '</strong>. Answer: <strong>Yes</strong> → prādi/gati-tatpuruṣa.')
      };
    }
    if (w.length > 3) {
      return {
        suggest: 'no', certainty: 'likely',
        msg: L('Первая часть <strong>«⁠' + word + '⁠»</strong> не начинается с prādi-префикса → не prādi-tatpuruṣa. Ответ: <strong>Нет</strong>.',
               'First member of <strong>«⁠' + word + '⁠»</strong> does not start with a prādi prefix → not prādi-tatpuruṣa. Answer: <strong>No</strong>.')
      };
    }
  }

  // ── ask_tp_aluk: check if first member retains a case ending ──
  if (nodeId === 'ask_tp_aluk') {
    var aluk = detectAlukEnding(word);
    if (aluk) {
      return {
        suggest: 'yes', certainty: 'likely',
        msg: L('Обнаружено возможное сохранённое окончание <strong>' + aluk.vibh + '</strong> в первой части. Возможен aluk-samāsa.',
               'Detected possible retained ending <strong>' + aluk.vibh + '</strong> in first member. Possible aluk-samāsa.')
      };
    }
    if (w.length > 4) {
      return {
        suggest: 'no', certainty: 'likely',
        msg: L('Первая часть <strong>«⁠' + word + '⁠»</strong> — чистая основа без видимого падежного окончания → не aluk-samāsa. Ответ: <strong>Нет</strong>.',
               'First member of <strong>«⁠' + word + '⁠»</strong> is a plain stem with no visible case ending → not aluk-samāsa. Answer: <strong>No</strong>.')
      };
    }
  }

  // ── ask_tp_case: suggest case based on uttarapada marker words ──
  if (nodeId === 'ask_tp_case') {
    var caseSug = suggestCaseByUttarapada(word);
    if (caseSug && caseSug.length > 1) {
      // Several marker lists match: name them all instead of picking the first.
      var allCases = caseSug.map(function(c) {
        return '<strong>' + c.info.ru + '</strong> («' + c.marker + '»)';
      }).join(' / ');
      return {
        suggest: 'ambiguous', certainty: 'check',
        msg: L(
          'Уттарапада подходит под несколько падежей: ' + allCases + ' (<a href="https://ashtadhyayi.com/sutraani/2/1/24" target="_blank" rel="noopener" onclick="window.open(this.href); return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.24–41</a>) — выберите по виграхе.',
          'The final member matches several cases: ' + allCases + ' (<a href="https://ashtadhyayi.com/sutraani/2/1/24" target="_blank" rel="noopener" onclick="window.open(this.href); return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.24–41</a>) — choose from the vigraha.'
        )
      };
    }
    if (caseSug && caseSug.length === 1) {
      var best = caseSug[0];
      var secondWord = best.split ? best.split.second : '?';
      var msg = L(
        'Правая часть <strong>«' + secondWord + '»</strong> (маркер «' + best.marker + '») → вероятен <strong>' + best.info.ru + '</strong> (<a href="https://ashtadhyayi.com/sutraani/2/1/24" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Пан. 2.1.24–41</a>).',
        'Right member <strong>"' + secondWord + '"</strong> (marker "' + best.marker + '") → likely <strong>' + best.info.en + '</strong> (<a href="https://ashtadhyayi.com/sutraani/2/1/24" target="_blank" rel="noopener" onclick="window.open(this.href);return false;" style="color:inherit;text-decoration:none;border-bottom:1px dotted currentColor" title="ashtadhyayi.com">Pāṇ. 2.1.24–41</a>).'
      );
      return {suggest: 'yes', option: best.info.key, certainty: 'likely', msg: msg};
    }
  }

  // ── ask_dvandva: du./pl. enumerates; sg.nt. is the samāhāra shape ──
  if (nodeId === 'ask_dvandva') {
    var dvNum = compoundNumberEnding(word);
    if (dvNum === 'dupl') {
      return {
        suggest: 'yes', certainty: 'likely',
        msg: L('Окончание в двойственном/множественном числе → части перечисляются: вероятно <strong>Да</strong> (dvandva).',
               'Dual/plural ending → the members are enumerated: likely <strong>Yes</strong> (dvandva).')
      };
    }
    if (dvNum === 'sgnt') {
      return {
        suggest: 'ambiguous', certainty: 'check',
        msg: L('Ср.р. ед.ч. (-am) бывает и у samāhāra-двандвы, и у не-двандвы → <strong>неоднозначно</strong>: проверьте, перечисляются ли части.',
               'Neuter singular (-am) occurs both in samāhāra-dvandva and outside dvandva → <strong>ambiguous</strong>: check whether the members are enumerated.')
      };
    }
    return {
      suggest: 'no', certainty: 'likely',
      msg: L('Окончание не двойственное/множественное и не -am → вероятно <strong>Нет</strong> (не перечисление).',
             'Ending is neither dual/plural nor -am → likely <strong>No</strong> (not an enumeration).')
    };
  }

  // ── ask_samahara: the compound's own number/gender ──
  if (nodeId === 'ask_samahara') {
    var smNum = compoundNumberEnding(word);
    if (smNum === 'sgnt') {
      return {
        suggest: 'yes', certainty: 'likely',
        msg: L('Итог в ср.р. ед.ч. (-am) → вероятно <strong>Да</strong> (samāhāra).',
               'Result is neuter singular (-am) → likely <strong>Yes</strong> (samāhāra).')
      };
    }
    if (smNum === 'dupl') {
      return {
        suggest: 'no', certainty: 'likely',
        msg: L('Итог в двойственном/множественном числе → <strong>Нет</strong> (itaretara).',
               'Result is dual/plural → <strong>No</strong> (itaretara).')
      };
    }
  }

  // ── ask_bv_sub: sa- / prādi in the first member ──
  if (nodeId === 'ask_bv_sub') {
    var bvFirst = firstMemberOf(word);
    if (bvFirst) {
      var bvFold = foldStem(bvFirst);
      var bvKnown = (typeof KNOWN_SPLITS !== 'undefined') && (KNOWN_SPLITS[word.trim()] || KNOWN_SPLITS[w]);
      if (bvFold === 'sa' || bvFold === 'saha') {
        return {
          suggest: 'yes', option: 'r_bv_saha', certainty: 'likely',
          msg: L('Первая часть <strong>sa-</strong> (= вместе с) → <strong>saha-bahuvrīhi</strong> (первый вариант).',
                 'First member <strong>sa-</strong> (= together with) → <strong>saha-bahuvrīhi</strong> (first option).')
        };
      }
      if (preverbForStem(bvFirst)) {
        if (bvKnown) {
          return {
            suggest: 'yes', option: 'r_bv_pradi', certainty: 'likely',
            msg: L('Первая часть <strong>' + bvFirst + '</strong> — преверб → <strong>prādi-bahuvrīhi</strong> (второй вариант).',
                   'First member <strong>' + bvFirst + '</strong> is a preverb → <strong>prādi-bahuvrīhi</strong> (second option).')
          };
        }
        return {
          suggest: 'ambiguous', certainty: 'check',
          msg: L('Первая часть похожа на преверб (<strong>' + bvFirst + '</strong>), но разбиение не подтверждено → проверьте: saha / prādi / обычный bv.',
                 'First member looks like a preverb (<strong>' + bvFirst + '</strong>) but the split is not confirmed → check: saha / prādi / regular bv.')
        };
      }
      if (bvKnown) {
        return {
          suggest: 'yes', option: 'r_bahuvrishi', certainty: 'likely',
          msg: L('Первая часть <strong>' + bvFirst + '</strong> не sa- и не преверб → обычный <strong>bahuvrīhi</strong> (третий вариант).',
                 'First member <strong>' + bvFirst + '</strong> is neither sa- nor a preverb → regular <strong>bahuvrīhi</strong> (third option).')
        };
      }
      var bvSurf = detectPrefix(word);
      if (bvSurf && (bvSurf.type === 'avyaya' || bvSurf.type === 'su_dur')) {
        return {
          suggest: 'ambiguous', certainty: 'check',
          msg: L('Слово начинается с <strong>' + bvSurf.label + '</strong>, но разбиение даёт первую часть <strong>' + bvFirst + '</strong> → проверьте, prādi ли это.',
                 'Word starts with <strong>' + bvSurf.label + '</strong> but the split gives <strong>' + bvFirst + '</strong> → check whether it is prādi.')
        };
      }
    }
  }

  // ── ask_tp_special: kṛdanta on the right is a check, never an answer ──
  if (nodeId === 'ask_tp_special') {
    var tpKnown = (typeof KNOWN_SPLITS !== 'undefined') && (KNOWN_SPLITS[word.trim()] || KNOWN_SPLITS[w]);
    var tpSplit = typeof splitCompound === 'function' ? splitCompound(word) : null;
    var tpSecond = tpKnown && tpKnown[1] ? tpKnown[1] : (tpSplit && tpSplit[0] ? tpSplit[0].second : null);
    if (tpSecond) {
      var tpStem = tpSecond.toLowerCase().replace(/[ḥṃ]$/, '').replace(/ī$/, 'in');
      for (var tki = 0; tki < KRDANTA_MARKERS.length; tki++) {
        if (tpStem === KRDANTA_MARKERS[tki]) {
          return {
            suggest: 'ambiguous', certainty: 'check',
            msg: L('Правая часть «<strong>' + tpSecond + '</strong>» похожа на крданту: если левая — её обязательное дополнение → <strong>Да</strong> (upapada), иначе <strong>Нет</strong> (vibhakti-tatpuruṣa).',
                   'Right member «<strong>' + tpSecond + '</strong>» looks kṛdanta: if the left member is its required complement → <strong>Yes</strong> (upapada), otherwise <strong>No</strong> (vibhakti-tatpuruṣa).')
          };
        }
      }
    }
    var tpFirst = firstMemberOf(word);
    if (preverbForStem(tpFirst) || detectAlukEnding(word) || (suggestCaseByUttarapada(word) || []).length > 0) {
      return {
        suggest: 'no', certainty: 'likely',
        msg: L('Обнаружен признак prādi-, aluk- или падежного tatpuruṣa → вероятно <strong>Нет</strong> (не upapada).',
               'Detected prādi-, aluk-, or case-tatpuruṣa marker → likely <strong>No</strong> (not upapada).')
      };
    }
  }

  // ── check_avyayi (W1.2, strict D-6): MW `ind.` + confirmed avyaya/preverb first member ──
  // Excludes nañ/bahuvrīhi words that MW also tags `ind.` (e.g. akāraṇam, daṇḍādaṇḍi).
  if (nodeId === 'check_avyayi' && typeof W12_MW_LEXICON !== 'undefined' && W12_MW_LEXICON.ind) {
    var avBase = w.replace(/\s*\[.*$/, '').trim();
    var avFirst = firstMemberOf(word);
    var avIsInd = Boolean(W12_MW_LEXICON.ind[avBase]);
    var avPrefixOk = Boolean(
      (avFirst && (isKnownAvyaya(avFirst) || preverbForStem(avFirst))) ||
      (p && (p.type === 'avyaya' || p.type === 'su_dur'))
    );
    if (avIsInd && avPrefixOk) {
      var avLabel = (avFirst && (isKnownAvyaya(avFirst) || preverbForStem(avFirst))) ? avFirst : (p ? p.label : avFirst);
      return {
        suggest: 'yes', certainty: 'likely',
        msg: L('В словаре MW лемма отмечена как неизменяемая (<strong>ind.</strong>), а первая часть <strong>' + avLabel + '</strong> — преверб/avyaya → вероятно <strong>Да</strong> (avyayībhāva; в контексте при существительном проверьте prādi-bahuvrīhi).',
               'Monier-Williams marks this lemma as indeclinable (<strong>ind.</strong>) and the first member <strong>' + avLabel + '</strong> is a preverb/avyaya → likely <strong>Yes</strong> (avyayībhāva; if modifying a noun in context, check prādi-bahuvrīhi).')
      };
    }
  }

  // ── ask_dvandva_or_ubhaya (W1.2, strict D-6): MW POS lookup over split members ──
  if (nodeId === 'ask_dvandva_or_ubhaya' && typeof W12_MW_LEXICON !== 'undefined' && W12_MW_LEXICON.pos) {
    var duKnown = (typeof KNOWN_SPLITS !== 'undefined') && (KNOWN_SPLITS[word.trim()] || KNOWN_SPLITS[w]);
    var duSplit = !duKnown && typeof splitCompound === 'function' ? splitCompound(word) : null;
    var duRaw = duKnown ? [duKnown[0], duKnown[1]] : (duSplit && duSplit[0] ? [duSplit[0].first, duSplit[0].second] : null);
    if (duRaw && duRaw[0] && duRaw[1]) {
      var duMembers = [duRaw[0].toLowerCase()].concat(duRaw[1].toLowerCase().split('+')).map(function (s) { return s.trim(); }).filter(Boolean);
      var duTags = duMembers.map(function (m) { return W12_MW_LEXICON.pos[m] || null; });
      if (duMembers.length >= 2 && duTags.every(Boolean)) {
        var allStrictNoun = duTags.every(function (ts) {
          return ts.indexOf('mfn') === -1 && ts.some(function (t) { return t === 'm' || t === 'f' || t === 'n'; });
        });
        var allHasMfn = duTags.every(function (ts) { return ts.indexOf('mfn') !== -1; });
        if (allStrictNoun) {
          return {
            suggest: 'no', certainty: 'likely',
            msg: L('По данным MW все части (<strong>' + duMembers.join(' + ') + '</strong>) — существительные (без <em>mfn.</em>) → вероятно <strong>Нет</strong> (dvandva, не ubhayapada).',
                   'In Monier-Williams all members (<strong>' + duMembers.join(' + ') + '</strong>) are strictly nominal (no <em>mfn.</em>) → likely <strong>No</strong> (dvandva, not ubhayapada).')
          };
        }
        if (allHasMfn) {
          return {
            suggest: 'ambiguous', certainty: 'check',
            msg: L('В MW все части (<strong>' + duMembers.join(' + ') + '</strong>) имеют значения прилагательных (<em>mfn.</em>) и имён → проверьте по контексту: два признака одного предмета (<strong>Да</strong>, ubhayapada) или два предмета (<strong>Нет</strong>, dvandva).',
                   'In Monier-Williams all members (<strong>' + duMembers.join(' + ') + '</strong>) carry adjectival (<em>mfn.</em>) as well as nominal senses → check context: two qualities of one referent (<strong>Yes</strong>, ubhayapada) or two entities (<strong>No</strong>, dvandva).')
          };
        }
      }
    }
  }

  // ── ask_bv_role: aluk or uttarapada case marker points away from bahuvrīhi (No) ──
  if (nodeId === 'ask_bv_role') {
    if (detectAlukEnding(word) || (suggestCaseByUttarapada(word) || []).length > 0) {
      return {
        suggest: 'no', certainty: 'likely',
        msg: L('Обнаружен признак падежного или aluk-tatpuruṣa → вероятно <strong>Нет</strong> (не bahuvrīhi).',
               'Detected case- or aluk-tatpuruṣa marker → likely <strong>No</strong> (not bahuvrīhi).')
      };
    }
  }

  // ── ask_same_case: aluk or uttarapada case marker points to tatpuruṣa (No) ──
  if (nodeId === 'ask_same_case') {
    if (detectAlukEnding(word) || (suggestCaseByUttarapada(word) || []).length > 0) {
      return {
        suggest: 'no', certainty: 'likely',
        msg: L('Обнаружен признак падежного или aluk-tatpuruṣa (разные падежи в виграхе) → вероятно <strong>Нет</strong>.',
               'Detected case- or aluk-tatpuruṣa marker (different cases in vigraha) → likely <strong>No</strong>.')
      };
    }
    // Rescued fragment (retro 16-12-2026): stranded unmerged in the 15-12
    // shared tree; detectNumeral returns the SANSKRIT_NUMERALS entry (.pre),
    // not a .num field - the stranded version would have thrown TypeError.
    // Equality (not prefix) matters: daśaratha- starts with daśa- but is no
    // numeral - the prefix form produced 1 harmful hint (clickthrough).
    var numMatch = detectNumeral(word);
    var fm = firstMemberOf(word);
    var numFold = function (s) { return s.toLowerCase().replace(/[ḥṃ]$/, '').replace(/ā/g, 'a').replace(/ī/g, 'i').replace(/ū/g, 'u'); };
    if (numMatch && fm && numMatch.pre && numFold(fm) === numFold(numMatch.pre)) {
      return {
        suggest: 'yes', certainty: 'likely',
        msg: L('Первый член — числительное (dvigu ⊂ karmadhāraya) → вероятно <strong>Да</strong>.',
               'First member is a numeral (dvigu ⊂ karmadhāraya) → likely <strong>Yes</strong>.')
      };
    }
  }

  if (nodeId === 'start') {
    // Check avyaya wordlist first (definitive)
    if (isKnownAvyaya(word)) {
      // But if it also has a preverb → it's really being used as a compound prefix
      var isPreverb = p && (p.type === 'avyaya' || p.type === 'su_dur');
      return {
        suggest: 'yes',
        certainty: 'definite',
        msg: L(
          (isPreverb
            ? 'Слово начинается с <strong>' + p.label + '</strong> и является avyaya. '
            : 'Слово <strong>«⁠' + word + '⁠»</strong> присутствует в списке avyaya. ')
          + '<strong>Первый компонент — неизменяемое слово.</strong> Ответ: <strong>Да</strong>.',
          (isPreverb
            ? 'Word starts with <strong>' + p.label + '</strong> and is an avyaya. '
            : 'Word <strong>«⁠' + word + '⁠»</strong> is in the avyaya list. ')
          + '<strong>First member is an indeclinable.</strong> Answer: <strong>Yes</strong>.'
        )
      };
    }
    if (p) {
      if (p.type === 'avyaya') {
        // Same rule as the prefix step: the split's first member beats the
        // surface prefix (vi- inside vidyā is not the member vidyā-).
        var startFirst = firstMemberOf(word);
        if (startFirst && !preverbForStem(startFirst)) {
          return {
            suggest: 'ambiguous',
            certainty: 'check',
            msg: L(
              'Слово начинается с <strong>' + p.label + '</strong>, но первая часть разбиения — <strong>' + startFirst + '</strong>; проверьте, неизменяемое ли это слово.',
              'The word starts with <strong>' + p.label + '</strong>, but the split gives <strong>' + startFirst + '</strong> as the first member; check whether it is an indeclinable.'
            )
          };
        }
        return {
          suggest: 'yes',
          certainty: 'likely',
          msg: L(
            'Слово начинается с <strong>' + p.label + '</strong>'
            + (p.note ? ' (' + p.note + ')' : '')
            + ' — это avyaya-преверб. Вероятный ответ: <strong>Да</strong>.',
            'Word starts with <strong>' + p.label + '</strong>'
            + (p.note ? ' (' + p.note + ')' : '')
            + ' — an avyaya preverb. Likely answer: <strong>Yes</strong>.'
          )
        };
      }
      if (p.type === 'su_dur') {
        return {
          suggest: 'ambiguous',
          certainty: 'check',
          msg: L(
            'Слово начинается с <strong>' + p.label + '</strong>'
            + ' — может быть karmadhāraya ИЛИ avyayībhāva. Проверьте: итог = наречие?',
            'Word starts with <strong>' + p.label + '</strong>'
            + ' — could be karmadhāraya OR avyayībhāva. Check: is the result an adverb?'
          )
        };
      }
      if (p.type === 'nan') {
        return {
          suggest: 'no',
          certainty: 'definite',
          msg: L(
            'Слово начинается с <strong>' + p.label + '</strong> (nañ — отрицание). '
            + 'Это НЕ avyayībhāva. Ответ: <strong>Нет</strong> → tatpuruṣa или bahuvrīhi.',
            'Word starts with <strong>' + p.label + '</strong> (nañ — negation). '
            + 'NOT avyayībhāva. Answer: <strong>No</strong> → tatpuruṣa or bahuvrīhi.'
          )
        };
      }
    }
    // No prefix detected and not in avyaya list: definitive No
    if (word && word.length > 2) {
      return {
        suggest: 'no',
        certainty: 'likely',
        msg: L(
          'Слово <strong>«⁠' + word + '⁠»</strong> не начинается с известного авьяя-префикса<br>и не найдено в списке avyaya. Вероятный ответ: <strong>Нет</strong>.',
          'Word <strong>«⁠' + word + '⁠»</strong> does not start with a known avyaya prefix<br>and is not in the avyaya list. Likely answer: <strong>No</strong>.'
        )
      };
    }
  }
  return null;
}

function render() {
  cancelWordRender();
  isResultState = false;
  updateSideHistory();
  renderWordInput();  // update nav buttons state
  var node = NODES[current];
  if (!node) { renderResult(current); return; }
  var answered = answerCount(stepHistory);
  var pct = Math.round(100 * answered / (answered + REMAINING[current].max));
  document.getElementById('prog').style.width = pct+'%';

  // Word analysis hints
  var wordHints = getWordHints(currentWord);
  var hintHtml = wordHints.length
    ? '<div style="margin:6px 0 8px;padding:6px 10px;background:#eaf2f8;border-left:3px solid #a8cce0;border-radius:4px;font-size:.84rem;color:#2e4057">'
      + wordHints.join('<br>') + '</div>'
    : (currentWord ? '' : '<div style="margin:6px 0 8px;padding:6px 10px;background:#f5f3ee;border-left:3px solid #e0ddd4;border-radius:4px;font-size:.76rem;color:#aaa;font-style:italic">'
      + L('Введите слово выше для автоматического разбиения и подсказок','Enter a word above for automatic splitting and hints') + '</div>');

  // Auto-suggestion for the current step (two-stage: nudge first, full suggestion on click)
  var autoSug = getAutoSuggestion(current, currentWord);
  var autoSugHtml = '';
  if (autoSug) {
    if (!hintRevealed) {
      var nudge = STEP_NUDGES[current] ? STEP_NUDGES[current]() : L('Проверьте форму и роль первого члена сложного слова.', 'Check the form and role of the first member.');
      autoSugHtml = '<div style="margin:6px 0 8px;padding:7px 11px;background:#f7f5ef;border-left:3px solid #c9b98b;border-radius:4px;font-size:.84rem;color:#5c4d26;display:flex;align-items:center;justify-content:space-between;gap:8px">'
        + '<span>💡 ' + nudge + '</span>'
        + '<button onclick="revealHint()" style="flex-shrink:0;padding:3px 9px;font-size:.78rem;border:1px solid #c9b98b;border-radius:4px;background:#fff;color:#5c4d26;cursor:pointer">'
        + L('Показать ответ','Show hint') + '</button></div>';
    } else {
      var sugColor = autoSug.suggest === 'yes' ? '#d4f0e0' : autoSug.suggest === 'no' ? '#fde8e8' : '#fef3cd';
      var sugBorder = autoSug.suggest === 'yes' ? '#a8d5b8' : autoSug.suggest === 'no' ? '#e0b898' : '#e0c97a';
      var sugTextColor = autoSug.suggest === 'yes' ? '#1a6b3a' : autoSug.suggest === 'no' ? '#7b3f20' : '#7a5a00';
      autoSugHtml = '<div style="margin:6px 0 8px;padding:7px 11px;background:' + sugColor
        + ';border-left:3px solid ' + sugBorder + ';border-radius:4px;font-size:.86rem;color:' + sugTextColor + '">'
        + '⚡ ' + autoSug.msg + '</div>';
    }
  } else if (!currentWord) {
    if (current === 'ask_dvandva') {
      autoSugHtml = '<div style="margin:6px 0 8px;padding:8px 11px;background:#f5f3ee;border-left:3px solid #c9b98b;border-radius:4px;font-size:.81rem;color:#5c4d26">'
        + '<div><strong>' + L('Как начать:', 'Quick start:') + '</strong> '
        + L('1) выберите или введите слово → 2) отвечайте Да/Нет (💡 подсказка рядом) → 3) изучите виграху.',
            '1) pick or type a compound → 2) answer Yes/No (💡 hint available) → 3) read the vigraha.') + '</div>'
        + '<div style="margin-top:6px;display:flex;flex-wrap:wrap;gap:6px">'
        + '<button onclick="loadExample(\'rāmaputraḥ\')" style="padding:2px 8px;font-size:.78rem;border:1px solid #c9b98b;border-radius:12px;background:#fff;cursor:pointer">rāmaputraḥ</button>'
        + '<button onclick="loadExample(\'mātāpitarau\')" style="padding:2px 8px;font-size:.78rem;border:1px solid #c9b98b;border-radius:12px;background:#fff;cursor:pointer">mātāpitarau</button>'
        + '<button onclick="loadExample(\'pītāmbaraḥ\')" style="padding:2px 8px;font-size:.78rem;border:1px solid #c9b98b;border-radius:12px;background:#fff;cursor:pointer">pītāmbaraḥ</button>'
        + '</div></div>';
    } else {
      autoSugHtml = '<div style="margin:6px 0 8px;padding:7px 11px;background:#f5f3ee;border-left:3px solid #e0ddd4;border-radius:4px;font-size:.79rem;color:#aaa;font-style:italic">'
        + '⚡ ' + L('Подсказка появится после ввода слова','Suggestion will appear after entering a word') + '</div>';
    }
  }

  var html = '';

  // Quick Nav panel (hidden by default)
  html += '<div class="quick-nav-panel" id="quick-nav-panel">'
    + '<div style="font-size:.78rem;color:#888;margin-bottom:8px">' + L('Прямой переход к любому узлу дерева:','Jump directly to any tree node:') + '</div>';
  var lastGroup = null;
  JUMP_TARGETS.forEach(function(t) {
    var grp = typeof t.group === 'function' ? t.group() : t.group;
    if (grp && grp !== lastGroup) {
      html += '<div class="qn-group">' + grp + '</div>';
      lastGroup = grp;
    }
    var isCurrent = (t.id === current);
    html += '<button class="qn-item' + (isCurrent ? ' qn-current' : '') + '" onclick="jumpTo(\'' + t.id + '\')">'
      + t.label() + (isCurrent ? ' ◄' : '') + '</button>';
  });
  html += '</div>';

  html += '<div class="card">'+bcHtml()
    +'<div class="step-label">'
    +getStepLabel(current, answered + 1)+'</div>'
    +'<div class="question">'+node.q()+'</div>'
    +hintHtml
    +'<div class="hint">'+node.hint()+'</div>'
    +autoSugHtml
    +refsAndFreq(node);

  if (node.options) {
    html += '<div class="opts-col">';
    node.options.forEach(function(opt, idx){
      var fs = getFormalStatus(opt.next, currentWord);
      var disabled = fs.status === 'impossible';
      var extraStyle = disabled
        ? 'opacity:.55;cursor:not-allowed;background:#f8f0f0;border-color:#e0b8b8;color:#999;font-style:italic'
        : fs.status === 'unlikely'
          ? 'border-color:#e0c97a;background:#fefaed'
          : '';
      var badge = disabled
        ? ' <span style="font-size:.68rem;background:#fde8e8;color:#8b2020;padding:1px 6px;border-radius:8px;vertical-align:middle">' + L('⛔ невозможно','⛔ impossible') + '</span>'
        : fs.status === 'unlikely'
          ? ' <span style="font-size:.68rem;background:#fef3cd;color:#7a5a00;padding:1px 6px;border-radius:8px;vertical-align:middle">' + L('⚠ маловероятно','⚠ unlikely') + '</span>'
          : '';
      var reasonTip = fs.reason ? ' title="' + fs.reason.replace(/"/g,'&quot;') + '"' : '';
      var shortcut = '<span style="float:right;font-size:.65rem;color:#bbb;margin-left:8px">' + (idx+1) + '</span>';
      html += '<button class="btn-opt"' + reasonTip
        + (disabled ? ' disabled onclick="return false"' : ' onclick="goResult(\''+opt.next+'\',\''+opt.label().replace(/'/g,'&#39;').replace(/"/g,'&quot;')+'\')"')
        + ' style="' + extraStyle + '">'
        + shortcut + opt.label() + badge + '</button>';
    });
    html += '<div style="font-size:.68rem;color:#bbb;margin-top:4px">'
      + L('Клавиши 1–' + node.options.length + ' для выбора','Keys 1–' + node.options.length + ' to select') + '</div>';
    // "None fits" button for option-list nodes
    html += '<button class="btn-opt" onclick="showNoneFits()" style="margin-top:8px;border-color:#e0c97a;background:#fefaed;color:#7a5a00;font-size:.8rem">'
      + '❓ ' + L('Заблудился — ни один не подходит','Lost — none of these fit') + '</button>';
    html += '</div></div>';
  } else {
    var yl = L('Да →','Yes →') + '<span style="float:right;font-size:.65rem;color:rgba(255,255,255,.6);margin-left:8px">Enter / →</span>';
    var nl = L('Нет →','No →') + '<span style="float:right;font-size:.65rem;color:rgba(120,50,0,.5);margin-left:8px">Backspace / ←</span>';
    html += '</div><div class="btn-bar"><div class="btn-row">'
      +'<button class="btn btn-yes" id="btn-yes-main" onclick="goNode(\''+node.yes+'\',\''+L('Да →','Yes →')+'\',true)">'+yl+'</button>'
      +'<button class="btn btn-no"  id="btn-no-main"  onclick="goNode(\''+node.no+'\',\''+L('Нет →','No →')+'\',false)">'+nl+'</button>'
      +'</div>';
  }
  html += '</div></div>';
  document.getElementById('main-area').innerHTML = html;
}

function makeStep(nodeId, nextId, label, isYes) {
  var qFull = NODES[nodeId].q();
  var qShort = qFull.replace(/<[^>]+>/g,'').substring(0,25).replace(/\s+\S*$/,'')+'…';
  // Truncate long option labels for breadcrumbs (keep first ~25 chars)
  var shortLabel = label.replace(/<[^>]+>/g,'');
  if (shortLabel.length > 30) shortLabel = shortLabel.substring(0,28) + '…';
  return {nodeId:nodeId, nextId:nextId, qShort:qShort, label:shortLabel, yes:isYes};
}

function recordStep(nextId, label, isYes) {
  stepHistory.push(makeStep(current, nextId, label, isYes));
  nodeHistory.push(current);
}

var hintRevealed = false;
var usedHintThisWord = false;
var STEP_NUDGES = {
  ask_dvandva: function() { return L('Можно ли соединить части союзом «и» / «или»?', 'Can the members be joined with "and" / "or"?'); },
  ask_dvandva_type: function() { return L('Это перечень отдельных предметов (itaretara) или собирательное единственное число (samāhāra)?', 'Is it a list of individuals (itaretara) or a singular collective (samāhāra)?'); },
  ask_bv_role: function() { return L('Описывает ли всё слово внешний предмет («имеющий X»)?', 'Does the whole compound describe an external referent ("having X")?'); },
  ask_same_case: function() { return L('Согласуются ли оба члена в одном падеже, или первый зависит от второго?', 'Are both members in the same case, or does the first depend on the second?'); },
  ask_km_type: function() { return L('Это определение+существительное, приложение, сравнение (upamāna) или метафора (rūpaka)?', 'Is it adjective+noun, apposition, comparison (upamāna), or metaphor (rūpaka)?'); },
  ask_tp_numeral: function() { return L('Является ли первый член числительным (tri-, pañca-, dvi-)?', 'Is the first member a numeral (tri-, pañca-, dvi-)?'); },
  ask_tp_special: function() { return L('Является ли первый член неизменяемым словом, upapada или особой основой?', 'Is the first member an indeclinable, upapada, or special stem?'); },
  ask_tp_prefix: function() { return L('Начинается ли слово с отрицания (a-/an-/na-) или приставки (ku-/su-/pra-)?', 'Does it start with a negative (a-/an-/na-) or prefix (ku-/su-/pra-)?'); },
  ask_tp_aluk: function() { return L('Сохранилось ли падежное окончание у первого члена?', 'Is a case ending preserved on the first member?'); },
  ask_tp_case: function() { return L('Какой падеж (Acc., Instr., Dat., Abl., Gen., Loc.) связывает первый член со вторым в виграхе?', 'Which case (Acc., Instr., Dat., Abl., Gen., Loc.) links the first member to the second in the vigraha?'); }
};
function revealHint() { hintRevealed = true; usedHintThisWord = true; render(); }

function goNode(nextId, label, isYes) {
  hintRevealed = false;
  recordStep(nextId, label, isYes);
  if (nextId.startsWith('r_')) { renderResult(nextId); }
  else if (NODES[nextId]) { current = nextId; render(); }
  else { renderResult(nextId); }
}

function goResult(id, label) {
  recordStep(id, label, true);
  renderResult(id);
}

function goBack() {
  hintRevealed = false;
  if (!nodeHistory.length) return;
  current = nodeHistory.pop();
  stepHistory.pop();
  isResultState = false;
  render();
}

// Quick navigation: jump directly to any node
var JUMP_TARGETS = [
  {group:function(){return L('── Начало ──','── Start ──')}, id:'start', label:function(){return L('⓪ Начало: avyaya?','⓪ Start: avyaya?')}},
  {group:function(){return L('── Avyayībhāva ──','── Avyayībhāva ──')}, id:'check_avyayi', label:function(){return L('① Avyayībhāva: acc.sg.nt.?','① Avyayībhāva: acc.sg.nt.?')}},
  {group:function(){return L('── Dvandva ──','── Dvandva ──')}, id:'ask_dvandva', label:function(){return L('② Dvandva: равноправные?','② Dvandva: co-equal?')}},
  {group:'', id:'ask_dvandva_or_ubhaya', label:function(){return L('  → Оба прилагательных?','  → Both adjectives?')}},
  {group:'', id:'ask_samahara', label:function(){return L('  → Samāhāra vs itaretara','  → Samāhāra vs itaretara')}},
  {group:function(){return L('── Bahuvrīhi ──','── Bahuvrīhi ──')}, id:'ask_bv_role', label:function(){return L('③ Bahuvrīhi: прилагательное?','③ Bahuvrīhi: adjective?')}},
  {group:'', id:'ask_bv_sub', label:function(){return L('  → sa-/prādi-/обычный bv','  → sa-/prādi-/regular bv')}},
  {group:function(){return L('── Karmadhāraya ──','── Karmadhāraya ──')}, id:'ask_same_case', label:function(){return L('④ Одинаковый падеж?','④ Same case?')}},
  {group:'', id:'ask_km_type', label:function(){return L('  → Подтип karmadhāraya','  → Karmadhāraya subtype')}},
  {group:function(){return L('── Tatpuruṣa ──','── Tatpuruṣa ──')}, id:'ask_tp_numeral', label:function(){return L('  → Числительное: dvigu?', '  → Numeral: dvigu?')}},
  {group:'', id:'ask_tp_special', label:function(){return L('⑤ Upapada (kṛdanta)?','⑤ Upapada (kṛdanta)?')}},
  {group:'', id:'ask_tp_prefix', label:function(){return L('  → Prādi-префикс?','  → Prādi prefix?')}},
  {group:'', id:'ask_tp_aluk', label:function(){return L('  → Aluk-samāsa?','  → Aluk-samāsa?')}},
  {group:'', id:'ask_tp_case', label:function(){return L('  → Падеж татпуруши','  → Tatpuruṣa case')}},
];

function jumpTo(nodeId) {
  hintRevealed = false;
  if (!NODES[nodeId]) return;
  // Record a special "jump" step in history
  stepHistory.push({nodeId:current, nextId:nodeId, jump:true, qShort: '⤳ ' + nodeId.replace('ask_',''), label: '⤳', yes: null});
  nodeHistory.push(current);
  current = nodeId;
  isResultState = false;
  render();
  // close the nav panel
  var panel = document.getElementById('quick-nav-panel');
  if (panel) panel.style.display = 'none';
}

function toggleQuickNav() {
  var panel = document.getElementById('quick-nav-panel');
  if (!panel) return;
  var visible = panel.style.display === 'block';
  panel.style.display = visible ? 'none' : 'block';
}

// Explanations after the learner answers, not additional classification rules.
var STEP_CONTRASTS = {
  start: ['Проверьте, является ли первый член неизменяемым словом, а не просто начинается с тех же букв.',
          'Check whether the first member is an indeclinable, not just spelled like one at the start.'],
  check_avyayi: ['Для avyayībhāva важна наречная функция всего слова, а не одно лишь окончание.',
                 'Avyayībhāva depends on how the whole compound functions as an adverb, not on its ending alone.'],
  ask_dvandva: ['Dvandva перечисляет равноправные члены («X и Y»), а не подчиняет один другому.',
                'Dvandva coordinates equal members (“X and Y”), rather than subordinating one to the other.'],
  ask_dvandva_or_ubhaya: ['Два признака одного предмета отличаются от перечисления двух предметов.',
                          'Two qualities of one thing are different from two things in a list.'],
  ask_samahara: ['В samāhāra перечисленное образует одно целое, а в itaretara члены остаются отдельными.',
                 'Samāhāra treats the members as one collection; itaretara keeps them distinct.'],
  ask_bv_role: ['Bahuvrīhi описывает внешний предмет («тот, у кого X»), а не сам X.',
                'Bahuvrīhi describes an external referent (“one who has X”), not X itself.'],
  ask_bv_sub: ['Сопоставьте первый член с sa- «вместе с» и с превербами prādi.',
               'Compare the first member with sa- “together with” and the prādi preverbs.'],
  ask_same_case: ['Для проверки падежей раскройте оба члена в виграхе, а не судите по окончанию всего слова.',
                  'Compare both members in the vigraha, not just the ending of the compound.'],
  ask_km_type: ['Сравните роли членов в виграхе: например, iva выражает сравнение, а eva — отождествление.',
                'Compare the roles in the vigraha: for example, iva signals comparison, eva identification.'],
  ask_tp_numeral: ['Одного числительного мало: в этой ветви dvigu проверьте значение совокупности или цены.',
                   'A numeral alone is not enough: in this dvigu branch, check for a collection or price.'],
  ask_tp_special: ['Проверьте, требует ли отглагольный второй член обязательного дополнения слева.',
                   'Check whether the verbal derivative on the right requires the first member as its complement.'],
  ask_tp_prefix: ['Преверб должен быть самостоятельным первым членом разбора, а не частью более длинной основы.',
                  'A preverb must be the first member, not just the beginning of a longer stem.'],
  ask_tp_aluk: ['В aluk-tatpuruṣa падежное окончание первого члена сохраняется внутри слова.',
                'Aluk-tatpuruṣa retains the case ending of its first member inside the compound.'],
  ask_tp_case: ['Смотрите на падеж первого члена в виграхе, а не на падеж всего сложного слова.',
                'Look at the case of the first member in the vigraha, not the case of the whole compound.']
};

function contrastFor(nodeId, word) {
  var id = nodeId === 'ask_dvandva_2' ? 'ask_dvandva' : nodeId;
  if (id === 'ask_dvandva' && /^vidyādhana[mṃ]$/.test(word)) {
    return L('В <em>vidyā eva dhanam</em> знание отождествляется с богатством (rūpaka). Это не перечень «знание и богатство» (dvandva).',
             'In <em>vidyā eva dhanam</em> knowledge is identified with wealth (rūpaka), not listed alongside wealth (dvandva).');
  }
  var pair = STEP_CONTRASTS[id];
  return pair ? L(pair[0], pair[1]) : '';
}

function answerLabel(node, nextId) {
  if (!node.options) return node.yes === nextId ? L('Да →','Yes →') : L('Нет →','No →');
  var opt = node.options.find(function(o) { return o.next === nextId; });
  if (!opt) return '';
  // A sample inflection or corpus percentage is not part of the answer.
  var label = opt.label().replace(/<[^>]+>/g, '');
  return node === NODES.ask_tp_case ? label.split(/ \(| ★/)[0] : label;
}

// Several paths can lead to one result (e.g. dvigu via either case branch).
// A mistake is an edge from which the reference becomes unreachable, not a
// mismatch with one preferred path. Use IDs: labels are translated/truncated.
function findWrongStep(userResultKey, canonKey, steps, word) {
  if (!steps || userResultKey === canonKey || !RESULTS[canonKey]) return null;
  var live = new Map();
  function canReach(id) {
    if (id.startsWith('r_')) return id === canonKey;
    if (!live.has(id)) live.set(id, nextTargets(id, word).some(canReach));
    return live.get(id);
  }
  // A jump starts a new route. Never blame a learner for navigation, or for
  // an answer after a jump into a subtree that already excluded the target.
  for (var i = steps.length - 1; i >= 0; i--) {
    var step = steps[i];
    if (step.jump || !step.nodeId || !step.nextId) break;
    if (!canReach(step.nodeId) || canReach(step.nextId)) continue;
    var node = NODES[step.nodeId];
    var correction = nextTargets(step.nodeId, word).find(canReach);
    return {
      nodeId: step.nodeId, stepIndex: i, stepNum: answerCount(steps.slice(0, i + 1)),
      correctNext: correction,
      userLabel: answerLabel(node, step.nextId),
      correctLabel: answerLabel(node, correction),
      questionText: node.q()
    };
  }
  return null;
}

function renderResult(id) {
  cancelWordRender();
  var r = RESULTS[id];
  var canon = lookupCanonical(currentWord);
  var matchedWord = canon && Object.keys(CANONICAL_DB).find(function(k) { return CANONICAL_DB[k] === canon; });
  var draft = canon && CANONICAL_DB_EDITORIAL[matchedWord] === canon;
  var approximate = canon && currentWord.trim().normalize('NFC').toLowerCase() !== matchedWord;
  // Keep fuzzy suggestions and editorial drafts visible, but don't turn
  // unverified references into correct/wrong answers or learner scores.
  var graded = canon && !draft && !approximate;
  var verdict = graded ? (id === canon.key ? 'correct' : 'wrong') : null;
  var wrong = verdict === 'wrong' ? findWrongStep(id, canon.key, stepHistory, currentWord) : null;
  var entryTs = Date.now();
  var entry = {
    id: genId(), timestamp: entryTs, word: currentWord,
    result: r ? r.type() : id, resultKey: id,
    steps: stepHistory.slice(), answers: answerCount(stepHistory),
    verdict: verdict, refKey: graded ? canon.key : null,
    refResult: graded ? RESULTS[canon.key].type() + ' — ' + canon.src + (canon.note ? ' [' + canon.note + ']' : '') : null,
    canonNotFound: !!currentWord && !canon, matchedWord: matchedWord || null,
    draft: !!draft, approximate: !!approximate,
    elapsed: Math.max(0, Math.round((entryTs - startTime) / 1000)),
    wrongStep: wrong ? wrong.stepNum : null, wrongNode: wrong ? wrong.nodeId : null
  };
  lastAnalyzedWord = currentWord;
  isResultState = true;
  wordLog.push(entry);
  if (graded) saveLBEntry(currentWord, id, verdict === 'correct', entry.elapsed, entry.answers, entry.wrongStep);
  renderWordLog();
  if (adminMode) renderAdmin();
  drawResult(entry);
}

// Repaint without recording another attempt or restarting the clock.
function drawResult(entry) {
  var id = entry.resultKey, r = RESULTS[id];
  var entryId = entry.id, entryTs = entry.timestamp, elapsed = entry.elapsed;
  var canon = entry.matchedWord && CANONICAL_DB[entry.matchedWord];
  updateSideHistory();
  document.getElementById('prog').style.width = '100%';

  if (!r) {
    document.getElementById('main-area').innerHTML =
      '<div class="card">'+bcHtml()+'<p>'+L('Неизвестный тип','Unknown type')+': '+id+'</p>'
      +'<button class="btn-restart" onclick="restart()">'+L('↺ Новое слово','↺ New word')+'</button></div>';
    return;
  }

  var refs = r.refs[lang] || r.refs.ru;
  var exRows = r.examples.map(function(e){
    return '<div class="ex-row"><span class="ex-iast">'+mwLink(e.iast)+dcsLink(e.iast)+'</span>'
      +'<span class="ex-comp">'+e.comp()+'</span>'
      +' : '+inriaLink(e.v)+' — «⁠<em>'+e.t()+'</em>⁠» <span class="ex-src">'+e.src+'</span></div>';
  }).join('');
  var pairRows = r.pairs.map(function(p){
    return '<div class="pair-warn"><strong>⚠ '+L('Возможный конфликт с','Possible conflict with')+' '+p.with+':</strong> '+p.note()+'</div>';
  }).join('');

  var dtStr = new Date(entryTs).toLocaleString([], {day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit'});
  var wordBadge = currentWord ? '<div style="font-size:.95rem;font-style:italic;color:var(--accent);margin-bottom:6px">'+currentWord+'</div>' : '';
  var timeStr = elapsed < 60 ? elapsed + L(' сек',' sec') : Math.floor(elapsed/60) + L(' мин ',' min ') + (elapsed%60) + L(' сек',' sec');
  var idBadge = wordBadge + '<div style="text-align:right;font-size:.65rem;color:#aaa;margin-bottom:4px;font-style:normal">#'+entryId+' · '+dtStr+' · ⏱ '+timeStr+'</div>';
  document.getElementById('main-area').innerHTML =
    '<div class="result-card '+r.theme+'">'+idBadge+bcHtml()
    +'<div class="result-type">'+r.type()+'</div>'
    +'<div class="result-alt" style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap"><span>'+r.alt()+'</span><span class="pat" style="margin-bottom:0">'+L('Патанджали','Patañjali')+': <em>'+r.pat+'</em></span></div>'
    +'<div class="result-def">'+r.def()+'</div>'
    +'<div class="freq-row"><span class="freq-badge '+r.fdiff+'">'+r.freq()+'</span></div>'
    +'<div class="form-lbl">'+L('Формула виграхи','Vigraha formula')+':</div>'
    +'<div class="formula">'+r.formula()+'</div>'
    +'<div class="ex-block"><div class="ex-title">'+L('Примеры','Examples')+'</div>'+exRows+'</div>'
    +pairRows
    +'<div class="ref-chips" style="margin-top:9px">'+refs.map(function(s){return'<span class="ref-chip">'+s+'</span>'}).join('')+'</div>'
    +(function(){
      if (entry.teacherRef) {
        return '<div style="margin-top:12px">' + L('Эталон преподавателя: ', 'Teacher reference: ')
          + RESULTS[entry.refKey].type() + (id === entry.refKey ? ' ✓' : ' ✗') + '</div>';
      }
      if (!canon) {
        if (!entry.canonNotFound) return '';
        // Word was typed but not found in canonical DB
        return '<div style="margin-top:10px;padding:7px 10px;border-radius:6px;font-size:.79rem;'
          + 'border:1.5px solid #d4c9a8;background:#f5f0e6;color:#7a5a00">'
          + '⚐ ' + L('Слово «⁠'+currentWord+'⁠» не найдено в базе эталонов — результат не проверен.',
                      'Word «⁠'+currentWord+'⁠» not in reference database — result unverified.')
          + '</div>';
      }
      if (entry.draft || entry.approximate) {
        var reason = entry.draft ? L('Редакторский черновик', 'Editorial draft') : L('Похожее слово', 'Similar word');
        return '<div style="margin-top:12px;padding:10px;border:1px solid #d4c9a8;border-radius:6px">'
          + reason + ': <em>' + entry.matchedWord + '</em> · ' + RESULTS[canon.key].type()
          + (canon.vigraha ? '<br>' + canon.vigraha : '') + '<br>'
          + L('Автоматическая оценка не выставлена.', 'No automatic grade.') + '</div>';
      }
      var correct = id === canon.key;
      var borderColor = correct ? '#a8d5b8' : '#e0b898';
      var bgColor     = correct ? '#eaf4ee' : '#fdf0e8';
      var icon        = correct ? '✓' : '✗';
      var headline    = correct
        ? icon + ' ' + L('Верно — совпадает с эталоном', 'Correct — matches reference')
        : icon + ' ' + L('Расхождение с эталоном', 'Does not match reference');
      var refType   = RESULTS[canon.key] ? RESULTS[canon.key].type() : canon.key;
      var transHtml = canon.trans
        ? '<br><span style="font-size:.79rem;font-style:italic;color:#444">' + canon.trans + '</span>' : '';
      var noteHtml  = canon.note
        ? '<br><span style="color:#888;font-size:.75rem">' + L('Прим.','Note') + ': ' + canon.note + '</span>' : '';
      var wrongStepHtml = '';
      if (!correct) {
        var ws = findWrongStep(id, canon.key, entry.steps, entry.word);
        if (!ws && entry.steps.some(function(s) { return s.jump; })) {
          wrongStepHtml = '<div style="margin-top:6px">'
            + L('Прямой переход пропустил нужную ветвь. ', 'The shortcut skipped the required branch. ')
            + '<button class="btn-back" onclick="restart(true)">' + L('Разобрать с начала','Try from the start') + '</button></div>';
        } else if (ws) {
          var qText = ws.questionText ? '<div style="color:#888;font-size:.72rem;margin-bottom:2px">' + ws.questionText + '</div>' : '';
          var contrast = contrastFor(ws.nodeId, entry.matchedWord);
          var extraExplain = contrast
            ? '<div style="margin-top:4px;font-size:.79rem;color:#555">' + contrast + '</div>' : '';
          wrongStepHtml = '<div style="margin-top:6px;padding:6px 9px;background:rgba(0,0,0,.06);border-radius:4px;font-size:.76rem;line-height:1.55">'
            + qText
            + L('↳ Ошибка на шаге','↳ Error at step') + ' <strong>' + ws.stepNum + '</strong>: '
            + L('вы ответили','you chose') + ' <span style="color:#8b2020;font-weight:500">' + ws.userLabel + '</span>'
            + ' — ' + L('нужно было','should have been') + ' <button type="button" style="background:none;border:0;color:#1a6b3a;font:inherit;font-weight:500;cursor:pointer;text-decoration:underline" onclick="bcJump('+ws.stepIndex+')" title="'+L('Вернуться на этот шаг','Go back to this step')+'">' + ws.correctLabel + '</button>'
            + extraExplain
            + '</div>';
        }
      }
      var contrastHtml = canon.contrastVigraha
        ? '<div style="margin-top:4px;font-size:.76rem;color:#666">⚖ ' + L('Ср. близкий виграха:','Contrastive vigraha:') + ' <em>' + canon.contrastVigraha + '</em></div>'
        : '';
      return '<div style="margin-top:14px;margin-left:12px;padding:12px 15px;border-radius:8px;font-size:.88rem;border:2px solid '+borderColor+';background:'+bgColor+'">'
        + '<strong>' + headline + '</strong><br>'
        + '<em>' + refType + '</em>'
        + ' <span style="font-size:.74rem;color:#777">— ' + canon.src + '</span>'
        + transHtml + noteHtml + contrastHtml + wrongStepHtml + '</div>';
    })()
    /* vigraha table link removed — table not yet implemented */
    +'<br><button class="btn-restart" onclick="restart()">'+L('↺ Новое слово','↺ New word')+'</button>'
    +'</div>';
}

function restart(keepWord) {
  hintRevealed = false;
  usedHintThisWord = false;
  stepHistory = [];
  nodeHistory = [];
  startTime = Date.now();
  if (!keepWord) currentWord = '';
  current = 'start';
  isResultState = false;
  document.getElementById('prog').style.width = '0%';
  renderWordInput();
  render();
  updateSideHistory();
}


// ═══════════════════════════════════════════════════════════════════════════════
// ── LEADERBOARD & STATS (localStorage-based, ready for server migration) ─────
// ═══════════════════════════════════════════════════════════════════════════════

var LB_KEY = 'samasa_lb_';
var LB_NICK_KEY = 'samasa_nickname';

function getLBNick() {
  try { return localStorage.getItem(LB_NICK_KEY) || ''; } catch(e) { return ''; }
}
function saveLBNick(n) {
  try { localStorage.setItem(LB_NICK_KEY, n); } catch(e) {}
}

// Save analysis result to local storage
function saveLBEntry(word, resultKey, correct, elapsed, steps, wrongStep) {
  var nick = getLBNick();
  if (!nick) return;
  try {
    var entries = JSON.parse(localStorage.getItem(LB_KEY + 'entries') || '[]');
    entries.push({
      nick: nick,
      word: word,
      result: resultKey,
      correct: correct, // true/false/null
      elapsed: elapsed || 0,
      steps: steps || 0,
      wrongStep: wrongStep || '',
      usedHint: !!usedHintThisWord,
      ts: Date.now()
    });
    // Keep last 5000 entries max
    if (entries.length > 5000) entries = entries.slice(-5000);
    localStorage.setItem(LB_KEY + 'entries', JSON.stringify(entries));
  } catch(e) {}
}

function getLBEntries(period) {
  try {
    var entries = JSON.parse(localStorage.getItem(LB_KEY + 'entries') || '[]');
    var now = Date.now();
    var cutoff = 0;
    if (period === 'week') cutoff = now - 7 * 86400000;
    else if (period === 'month') cutoff = now - 30 * 86400000;
    return entries.filter(function(e) { return e.ts >= cutoff && typeof e.correct === 'boolean'; });
  } catch(e) { return []; }
}

function buildLeaderboard(period) {
  var entries = getLBEntries(period);
  var byNick = {};
  entries.forEach(function(e) {
    if (!byNick[e.nick]) byNick[e.nick] = {total: 0, correct: 0, wrong: 0, totalTime: 0};
    byNick[e.nick].total++;
    if (e.correct === true) byNick[e.nick].correct++;
    if (e.correct === false) byNick[e.nick].wrong++;
    byNick[e.nick].totalTime += (e.elapsed || 0);
  });
  // Score = correct * 100 + (total - wrong) * 10 - wrong * 50
  var rows = Object.keys(byNick).map(function(nick) {
    var d = byNick[nick];
    var score = d.correct * 100 + d.total * 10 - d.wrong * 50;
    return {nick: nick, score: Math.max(0, score), total: d.total, correct: d.correct, wrong: d.wrong, avgTime: d.total ? Math.round(d.totalTime / d.total) : 0};
  });
  rows.sort(function(a, b) { return b.score - a.score; });
  return rows;
}

function buildHardTypes(period) {
  var entries = getLBEntries(period);
  var byType = {};
  entries.forEach(function(e) {
    if (!e.result) return;
    if (!byType[e.result]) byType[e.result] = {total: 0, wrong: 0};
    byType[e.result].total++;
    if (e.correct === false) byType[e.result].wrong++;
  });
  var rows = Object.keys(byType).map(function(t) {
    var d = byType[t];
    return {type: t.replace('r_','').replace(/_/g,' '), total: d.total, wrong: d.wrong, errRate: d.total ? Math.round(d.wrong / d.total * 100) : 0};
  });
  rows.sort(function(a, b) { return b.errRate - a.errRate; });
  return rows.filter(function(r) { return r.total >= 2; }).slice(0, 8);
}

function buildErrorWords(period) {
  var entries = getLBEntries(period);
  var byWord = {};
  entries.forEach(function(e) {
    if (!e.word) return;
    if (!byWord[e.word]) byWord[e.word] = {total: 0, wrong: 0, wrongStep: ''};
    byWord[e.word].total++;
    if (e.correct === false) {
      byWord[e.word].wrong++;
      byWord[e.word].wrongStep = e.wrongStep || '';
    }
  });
  var rows = Object.keys(byWord).map(function(w) {
    var d = byWord[w];
    return {word: w, total: d.total, wrong: d.wrong, errRate: d.total ? Math.round(d.wrong / d.total * 100) : 0};
  });
  rows.sort(function(a, b) { return b.wrong - a.wrong; });
  return rows.filter(function(r) { return r.wrong >= 1; }).slice(0, 10);
}

var currentLBPeriod = 'week';

function renderLB() {
  var nick = getLBNick();
  var nickField = document.getElementById('lb-nick');
  if (nickField && nick) nickField.value = nick;

  var rows = buildLeaderboard(currentLBPeriod);
  var html = rows.length ? rows.map(function(r, i) {
    var medal = i === 0 ? '🥇' : i === 1 ? '🥈' : i === 2 ? '🥉' : (i+1)+'.';
    var isMe = r.nick === nick;
    return '<div class="lb-row" style="'+(isMe?'background:#fff8e1;font-weight:600':'')+'">'
      +'<span class="lb-rank">'+medal+'</span>'
      +'<span class="lb-name">'+r.nick+'</span>'
      +'<span style="font-size:.72rem;color:#888;margin-right:8px">'+r.correct+'/'+r.total+'</span>'
      +'<span class="lb-score">'+r.score+'</span></div>';
  }).join('') : '<div style="text-align:center;color:#aaa;padding:20px;font-size:.85rem">'+L('Пока нет данных. Введите ник и начните анализировать!','No data yet. Enter a nickname and start analyzing!')+'</div>';
  var periodEntries = getLBEntries(currentLBPeriod);
  var noHintCount = periodEntries.filter(function(e) { return !e.usedHint; }).length;
  var noHintPct = periodEntries.length ? Math.round((noHintCount / periodEntries.length) * 100) : 0;
  var hintSummary = periodEntries.length
    ? '<div style="font-size:.76rem;color:#666;margin-bottom:6px">' + L('Без подсказок:', 'Solved without hints:') + ' <strong>' + noHintPct + '%</strong> (' + noHintCount + '/' + periodEntries.length + ')</div>'
    : '';
  document.getElementById('lb-list').innerHTML = hintSummary + html;

  // Hard types
  var hardTypes = buildHardTypes(currentLBPeriod);
  document.getElementById('lb-hard-types').innerHTML = hardTypes.length ? hardTypes.map(function(r) {
    return '<div class="lb-err-row"><span style="font-style:italic">'+r.type+'</span><span style="color:#c44">'+r.errRate+'% '+L('ошибок','errors')+' ('+r.wrong+'/'+r.total+')</span></div>';
  }).join('') : '<div style="color:#aaa;font-size:.8rem;padding:4px">—</div>';

  // Error words
  var errWords = buildErrorWords(currentLBPeriod);
  document.getElementById('lb-err-words').innerHTML = errWords.length ? errWords.map(function(r) {
    var stepInfo = r.wrongStep ? ' <span style="font-size:.7rem;color:#888">('+L('шаг','step')+' '+r.wrongStep+')</span>' : '';
    return '<div class="lb-err-row">'
      +'<span style="font-style:italic;cursor:pointer;color:var(--accent2);text-decoration:underline" onclick="closeLB();loadExample(\''+r.word.replace(/'/g,"\\'")+'\')">'+r.word+'</span>'
      +'<span style="color:#c44">'+r.wrong+' '+L('ош.','err.')+stepInfo+'</span></div>';
  }).join('') : '<div style="color:#aaa;font-size:.8rem;padding:4px">—</div>';

  // Lang labels
  document.getElementById('lb-hard-title').textContent = L('Самые трудные типы','Hardest compound types');
  document.getElementById('lb-err-title').textContent = L('Слова с частыми ошибками','Most error-prone words');
}

function openLB() {
  document.getElementById('lb-overlay').classList.add('active');
  renderLB();
}
function closeLB() {
  document.getElementById('lb-overlay').classList.remove('active');
}
function saveNick() {
  var nick = (document.getElementById('lb-nick').value || '').trim().substring(0, 20);
  if (nick) { saveLBNick(nick); renderLB(); }
}
function showLBTab(period, btn) {
  currentLBPeriod = period;
  document.querySelectorAll('.lb-tabs button').forEach(function(b){b.classList.remove('active')});
  if (btn) btn.classList.add('active');
  renderLB();
}

// ── INIT ──────────────────────────────────────────────────────────────────────
document.getElementById('btn-'+lang).classList.add('active');
renderWordInput();
render();

// ── EXAMPLE WORDS (Leitan, shuffled) ─────────────────────────────────────────
var EXAMPLE_WORDS = Object.keys(KNOWN_SPLITS);
// Shuffle using Fisher-Yates
for (var _i = EXAMPLE_WORDS.length - 1; _i > 0; _i--) {
  var _j = Math.floor(Math.random() * (_i + 1));
  var _t = EXAMPLE_WORDS[_i]; EXAMPLE_WORDS[_i] = EXAMPLE_WORDS[_j]; EXAMPLE_WORDS[_j] = _t;
}
// Show only first ~30 to keep sidebar manageable
EXAMPLE_WORDS = EXAMPLE_WORDS.slice(0, 30)

function renderExampleWords() {
  var el = document.getElementById('example-words');
  if (!el) return;
  el.innerHTML = EXAMPLE_WORDS.map(function(w) {
    return '<span style="font-size:.72rem;font-style:italic;color:var(--accent2);cursor:pointer;'
      + 'padding:2px 7px;border-radius:8px;background:#f0f4f8;border:1px solid #d8e4ee;'
      + 'transition:background .15s;white-space:nowrap;'
      + 'font-family:\'Noto Serif\',\'DejaVu Serif\',\'Times New Roman\',serif;line-height:1.5" '
      + 'onclick="loadExample(\'' + w.replace(/'/g, "\\'") + '\')" '
      + 'title="' + (CANONICAL_DB[w.toLowerCase()] ? CANONICAL_DB[w.toLowerCase()].src : '') + '">'
      + w + '</span>';
  }).join('');
}

function loadExample(word) {
  currentWord = word;
  restart(true);
  var field = document.getElementById('word-field');
  if (field) field.value = word;
}

renderExampleWords();

// Global keyboard shortcuts
document.addEventListener('keydown', function(e) {
  // Don't fire when typing in any input field
  if (document.activeElement && (document.activeElement.tagName === 'INPUT' || document.activeElement.tagName === 'TEXTAREA')) return;

  if (e.key === 'Enter' && document.activeElement && /^(BUTTON|A)$/.test(document.activeElement.tagName)) return;

  // B = Back (works in any state, including results)
  if (e.key === 'b' || e.key === 'B') {
    if (nodeHistory.length) { e.preventDefault(); goBack(); }
    return;
  }

  if (isResultState) return;

  var node = NODES[current];
  if (!node) return;

  if (node.options) {
    // Digit keys select options (including option 8 for dvigu).
    var num = parseInt(e.key);
    if (num >= 1 && num <= node.options.length) {
      var opt = node.options[num-1];
      var fs = getFormalStatus(opt.next, currentWord);
      if (fs.status !== 'impossible') goResult(opt.next, opt.label());
    }
  } else {
    // Yes: Enter, ArrowRight, Y
    if (e.key === 'Enter' || e.key === 'ArrowRight' || e.key === 'y' || e.key === 'Y') {
      e.preventDefault();
      goNode(node.yes, L('Да →','Yes →'), true);
    }
    // No: Backspace, ArrowLeft, N, Escape
    if (e.key === 'Backspace' || e.key === 'ArrowLeft' || e.key === 'n' || e.key === 'N' || e.key === 'Escape') {
      e.preventDefault();
      goNode(node.no, L('Нет →','No →'), false);
    }
  }
});