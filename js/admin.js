// ADMIN: Datenbankverwaltung. Spricht nur mit api/admin/admin_db.php.
// Der Server prüft bei jeder Anfrage, ob der eingeloggte Benutzer Admin ist.
let csrf = '';
let types = {}; // erlaubte Datentypen für neue Spalten {int: 'Ganzzahl', ...}
let current = null; // aktuell angezeigte Tabelle (Antwort von action=table)
let editKey = null; // Primärschlüssel der Zeile, die bearbeitet wird (null = neue Zeile)

// Text aus der Datenbank sicher ins HTML einsetzen.
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const $ = id => document.getElementById(id);
const SHORT_TEXT = 80; // so viele Zeichen zeigt die Übersicht, der Rest steht beim Bearbeiten im Feld
const TOAST_MS = 2600;
const dateTime = s => new Date(s.replace(' ', 'T')).toLocaleString('de-CH', { dateStyle: 'medium', timeStyle: 'short' });

// SYMBOLE wie im Shop: schlichte Linien-Icons statt Zierzeichen, erben die Textfarbe
const svg = (path, size = 16) => `<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${path}</svg>`;
const ICON_LOCK = svg('<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>', 14);
const ICON_CHECK = svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>');
const ICON_ALERT = svg('<path d="M12 4l9 16H3L12 4z"/><path d="M12 10v4M12 17.2v.1"/>');
const ICON_INFO = svg('<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 7.8v.1"/>');
const ICON_CLOSE = svg('<path d="M6 6l12 12M18 6L6 18"/>', 20);
// Tabellen des Shops: Schloss-Symbol, Screenreader hören "geschützt"
const lockedName = (core, name) => (core ? `<span class="locked" title="Tabelle des Shops: kann nicht gelöscht werden">${ICON_LOCK}<span class="sr-only">geschützt:</span></span> ` : '') + esc(name);

// FORMULAR ABSENDEN mit Doppelklick-Schutz: Der Absende-Knopf ist gesperrt, bis der Server
// geantwortet hat (sonst wird z. B. eine Zeile oder eine Antwort zweimal gespeichert).
function onSubmit(form, handler) {
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const button = form.querySelector('button[type=submit]');
    if (button.disabled) return;
    button.disabled = true;
    try {
      await handler(e)
    } finally {
      button.disabled = false
    }
  })
}

const NOT_FOUND_STATUS = 404; // err.status, z. B. Support-Anfrage inzwischen gelöscht

// SERVER: GET mit Parametern oder POST (JSON + CSRF-Token) an eine Datei in api/admin/.
async function callAdmin(file, params, data) {
  let res, json;
  try {
    res = await fetch('api/admin/' + file + (params ? '?' + new URLSearchParams(params) : ''), data ? {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': csrf },
      body: JSON.stringify(data)
    } : {});
    json = await res.json()
  } catch {
    throw new Error('Server nicht erreichbar. Bitte Seite neu laden.')
  }
  if (res.status === 401) return denied(json.error);
  if (!res.ok) throw Object.assign(new Error(json.error || 'Unbekannter Fehler.'), { sql: json.sql, status: res.status });
  return json
}

const adminApi = (params, data) => callAdmin('admin_db.php', params, data);

// ADMIN-LOGIN: Ohne gültigen Admin-Login (401) erscheint das Login-Formular.
// War man gerade am Arbeiten (Leerlauf, Passwort geändert), sagt eine bleibende Zeile, was los ist;
// vorher stand nur kurz „Admin-Login erforderlich.“ da. Eingaben (Antwort, SQL) bleiben stehen.
const ADMIN_EXPIRED = 'Deine Admin-Anmeldung ist abgelaufen (z. B. nach längerer Pause). Bitte melde dich wieder an.';
function denied(text) {
  const wasWorking = !$('adminMain').hidden;
  showLogin();
  if (!wasWorking) throw new Error(text);
  loginMessage(ADMIN_EXPIRED);
  throw new Error(ADMIN_EXPIRED)
}

// Meldung unter dem Login-Formular. Optik-Prüfer 27.12.2026: Auf niedrigen Bildschirmen (Handy quer,
// 200 % Zoom) stand sie unter dem Rand, nach dem Absenden sah man nichts. Darum ins Bild holen.
function loginMessage(text) {
  $('loginMessage').textContent = text;
  $('loginMessage').scrollIntoView({ block: 'nearest' })
}

function showLogin() {
  $('adminMain').hidden = true;
  $('logoutAdmin').hidden = true;
  $('denied').hidden = false;
  $('adminUser').textContent = '';
  $('loginEmail').focus()
}

// Anmelden über api/admin/admin_login.php: prüft Passwort UND Rolle admin.
onSubmit($('adminLogin'), async e => {
  $('loginMessage').textContent = '';
  try {
    const res = await fetch('api/admin/admin_login.php', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: $('loginEmail').value, password: $('loginPassword').value })
    }).catch(() => null);
    const json = res && await res.json().catch(() => null);
    if (!json) throw new Error('Server nicht erreichbar. Bitte Seite neu laden oder später erneut versuchen.');
    if (!res.ok) throw new Error(json.error || 'Login fehlgeschlagen.');
    e.target.reset();
    $('denied').hidden = true;
    start()
  } catch (err) {
    loginMessage(err.message)
  }
});

// Admin abmelden: beendet nur den Zugang zur Datenbankverwaltung. Neu laden entfernt auch die geladenen
// Kundendaten aus der Seite. Klappt es nicht, bleibt man angemeldet und erfährt es (geteiltes Gerät).
$('logoutAdmin').addEventListener('click', async () => {
  try {
    await callAdmin('admin_login.php', null, { action: 'logout' });
    location.reload()
  } catch (err) {
    toast('Abmelden hat nicht geklappt. ' + err.message)
  }
});

// ZURÜCK-KNOPF: Der Browser kann die Seite samt Kundendaten aus seinem Speicher holen, auch wenn man sich
// inzwischen (z. B. im Shop) abgemeldet hat. Darum erst zeigen, wenn der Server den Admin-Login bestätigt.
window.addEventListener('pageshow', async e => {
  if (!e.persisted || $('adminMain').hidden) return;
  document.body.style.visibility = 'hidden';
  try {
    showWartung(await callAdmin('wartung.php'));
    document.body.style.visibility = ''
  } catch {
    location.reload()
  }
});

let toastTimer;
function toast(text) {
  const t = $('toast');
  t.textContent = text;
  t.style.display = 'block';
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.style.display = 'none', TOAST_MS)
}

// TABELLENLISTE links
async function loadTables() {
  const res = await adminApi({ action: 'tables' });
  csrf = res.csrf;
  types = res.types;
  $('tableList').innerHTML = res.tables.map(t => `<li><button type="button" data-table="${esc(t.name)}" class="${current && current.name === t.name ? 'active' : ''}"><span>${lockedName(t.core, t.name)}</span> <small>${t.rows}</small></button></li>`).join('');
  document.querySelectorAll('.type-select').forEach(s => {
    if (!s.options.length) s.innerHTML = typeOptions()
  })
}

// Auswahl der erlaubten Datentypen für neue Spalten
const typeOptions = () => '<option value="">Bitte wählen</option>' + Object.entries(types).map(([k, v]) => `<option value="${esc(k)}">${esc(v)}</option>`).join('');

// ANSICHT wechseln: Tabelle, SQL-Editor oder Support (die anderen ausblenden, Knöpfe markieren)
function showView(view) {
  $('welcome').hidden = true;
  $('tableView').hidden = view !== 'table';
  $('sqlView').hidden = view !== 'sql';
  $('supportView').hidden = view !== 'support';
  $('sqlOpen').classList.toggle('active', view === 'sql');
  $('supportOpen').classList.toggle('active', view === 'support');
  // gewählte Tabelle links markieren (current ist nur bei der Tabellenansicht gesetzt)
  document.querySelectorAll('#tableList button').forEach(b => b.classList.toggle('active', view === 'table' && b.dataset.table === current.name))
}

$('tableList').addEventListener('click', e => {
  const button = e.target.closest('button[data-table]');
  if (button) openTable(button.dataset.table, 1).catch(err => toast(err.message))
});

// TABELLE anzeigen: Spalten, Daten, Seiten
async function openTable(name, page) {
  current = await adminApi({ action: 'table', name, page });
  showView('table');
  $('tableName').innerHTML = lockedName(current.core, current.name);
  $('dropTableBtn').hidden = current.core;

  // SPALTEN
  $('columnTable').innerHTML = '<tr><th>Spalte</th><th>Datentyp</th><th>Leer erlaubt</th><th>Standardwert</th><th>Schlüssel</th><th></th></tr>' + current.columns.map(c => {
    const key = [c.primary ? 'Primärschlüssel' : '', current.references[c.name] ? 'verweist auf ' + current.references[c.name] : '', c.auto_increment ? 'zählt automatisch' : ''].filter(Boolean).join(', ');
    const locked = c.primary || current.core_columns.includes(c.name);
    return `<tr><td><b>${esc(c.name)}</b></td><td>${esc(c.type)}</td><td>${c.nullable ? 'ja' : 'nein'}</td><td>${c.has_default ? esc(c.default) : ''}</td><td>${esc(key)}</td><td>${locked ? '' : `<button class="link danger" type="button" data-col="${esc(c.name)}" onclick="dropColumn(this.dataset.col)">löschen</button>`}</td></tr>`
  }).join('');

  // DATEN
  const pk = current.primary_key;
  $('rowInfo').textContent = `${current.total} Zeilen` + (current.pages > 1 ? ` · Seite ${current.page} von ${current.pages}` : '');
  $('rowTable').innerHTML = '<tr>' + current.columns.map(c => `<th>${esc(c.name)}</th>`).join('') + '<th></th></tr>' + (current.rows.map((r, i) => '<tr>' + current.columns.map(c => `<td>${r[c.name] === null ? '<i class="null">NULL</i>' : esc(short(r[c.name]))}</td>`).join('') + `<td class="row-actions">${pk.length ? `<button class="link" type="button" onclick="openRow(${i})">bearbeiten</button> <button class="link danger" type="button" onclick="deleteRow(${i})">löschen</button>` : ''}</td></tr>`).join('') || `<tr><td colspan="${current.columns.length + 1}">Noch keine Daten.</td></tr>`);

  // SEITEN
  $('pager').innerHTML = current.pages > 1 ? Array.from({ length: current.pages }, (_, i) => `<button type="button" class="${i + 1 === current.page ? 'active' : ''}" onclick="openTable(current.name, ${i + 1})">${i + 1}</button>`).join('') : ''
}

// Lange Texte in der Übersicht kürzen (beim Bearbeiten steht der ganze Text im Feld).
const short = v => String(v).length > SHORT_TEXT ? String(v).slice(0, SHORT_TEXT) + '…' : v;

// Werte der Primärschlüssel-Spalten einer Zeile
const rowKey = row => Object.fromEntries(current.primary_key.map(k => [k, row[k]]));

// ZEILE hinzufügen (index null) oder bearbeiten
function openRow(index) {
  const row = index === null ? null : current.rows[index];
  editKey = row ? rowKey(row) : null;
  $('rowTitle').textContent = (row ? 'Zeile bearbeiten · ' : 'Neue Zeile · ') + current.name;
  $('rowMessage').textContent = '';
  $('rowFields').innerHTML = current.columns.map(c => {
    const value = row ? row[c.name] : '';
    const hint = [c.type, c.nullable ? 'darf leer sein' : 'Pflichtfeld', c.auto_increment ? 'automatisch' : '', current.references[c.name] ? 'verweist auf ' + current.references[c.name] : ''].filter(Boolean).join(' · ');
    const enumValues = (c.type.match(/^enum\((.*)\)$/) || [])[1];
    let input;
    if (enumValues) {
      const options = enumValues.split(',').map(v => v.trim().slice(1, -1).replace(/''/g, "'"));
      input = `<select name="${esc(c.name)}">${c.nullable || !row ? '<option value=""></option>' : ''}${options.map(o => `<option${o === value ? ' selected' : ''}>${esc(o)}</option>`).join('')}</select>`
    } else if (/text$/.test(c.type)) {
      input = `<textarea name="${esc(c.name)}" rows="3">${esc(value)}</textarea>`
    } else {
      input = `<input name="${esc(c.name)}" value="${esc(value)}"${c.auto_increment && !row ? ' placeholder="automatisch"' : ''}>`
    }
    return `<label>${esc(c.name)} <small>${esc(hint)}</small>${input}</label>`
  }).join('');
  $('rowDialog').showModal()
}

onSubmit($('rowForm'), async e => {
  const values = {};
  const oldRow = editKey && current.rows.find(r => current.primary_key.every(k => String(r[k]) === String(editKey[k])));
  current.columns.forEach(c => {
    const value = e.target.elements[c.name].value;
    // Beim Bearbeiten nur geänderte Felder senden
    if (oldRow && value === String(oldRow[c.name] ?? '')) return;
    values[c.name] = value
  });
  try {
    if (editKey && !Object.keys(values).length) return $('rowDialog').close();
    const res = await adminApi(null, editKey ? { action: 'update', table: current.name, key: editKey, values } : { action: 'insert', table: current.name, values });
    $('rowDialog').close();
    toast(res.message);
    await refresh()
  } catch (err) {
    $('rowMessage').textContent = err.message
  }
});

async function deleteRow(index) {
  const key = rowKey(current.rows[index]);
  const text = Object.entries(key).map(([k, v]) => `${k} = ${v}`).join(', ');
  if (!confirm(`Zeile mit ${text} aus ${current.name} löschen?`)) return;
  try {
    toast((await adminApi(null, { action: 'delete', table: current.name, key })).message);
    await refresh()
  } catch (err) {
    toast(err.message)
  }
}

// SPALTEN ergänzen / löschen
onSubmit($('addColumnForm'), async e => {
  try {
    const res = await adminApi(null, { action: 'add_column', table: current.name, column: { name: $('newColName').value, type: $('newColType').value, nullable: $('newColNull').checked } });
    e.target.reset();
    toast(res.message);
    await refresh()
  } catch (err) {
    toast(err.message)
  }
});

async function dropColumn(name) {
  if (!confirm(`Spalte ${name} mit allen Werten aus ${current.name} löschen?`)) return;
  try {
    toast((await adminApi(null, { action: 'drop_column', table: current.name, column: name })).message);
    await refresh()
  } catch (err) {
    toast(err.message)
  }
}

// NEUE TABELLE
function addCreateColumn() {
  $('createColumns').insertAdjacentHTML('beforeend', `<div class="create-col">
  <label>Spaltenname<input class="col-name" maxlength="64" placeholder="z. B. name"></label>
  <label>Datentyp<select class="col-type">${typeOptions()}</select></label>
  <label class="check"><input class="col-null" type="checkbox"> darf leer sein</label>
  <button class="link danger" type="button" onclick="this.parentElement.remove()" aria-label="Spalte entfernen">${ICON_CLOSE}</button>
  </div>`)
}

function openCreateTable() {
  $('createForm').reset();
  $('createColumns').innerHTML = '';
  $('createMessage').textContent = '';
  addCreateColumn();
  $('createDialog').showModal()
}

onSubmit($('createForm'), async e => {
  // Zeilen ohne Spaltennamen werden ignoriert
  const columns = [...document.querySelectorAll('.create-col')].map(div => ({
    name: div.querySelector('.col-name').value.trim(),
    type: div.querySelector('.col-type').value,
    nullable: div.querySelector('.col-null').checked
  })).filter(c => c.name);
  try {
    const res = await adminApi(null, { action: 'create_table', name: $('createName').value, columns });
    $('createDialog').close();
    toast(res.message);
    await loadTables();
    await openTable(res.name, 1)
  } catch (err) {
    $('createMessage').textContent = err.message
  }
});

// TABELLE LÖSCHEN (nur eigene Tabellen, Name muss eingetippt werden)
function openDropTable() {
  $('dropForm').reset();
  $('dropName').textContent = current.name;
  $('dropMessage').textContent = '';
  $('dropDialog').showModal()
}

onSubmit($('dropForm'), async e => {
  try {
    const res = await adminApi(null, { action: 'drop_table', table: current.name, confirm: $('dropConfirm').value });
    $('dropDialog').close();
    toast(res.message);
    current = null;
    $('tableView').hidden = true;
    $('welcome').hidden = false;
    await loadTables()
  } catch (err) {
    $('dropMessage').textContent = err.message
  }
});

// Nach jeder Änderung: aktuelle Tabelle und Zeilenzahlen neu laden.
async function refresh() {
  await openTable(current.name, current.page);
  await loadTables()
}

// SQL-EDITOR: Stored Procedures mit CALL aufrufen. Spricht nur mit api/admin/sql_editor.php,
// das genau einen Befehl CALL sp_...(...) annimmt und alle Ergebnisse als Tabellen zurückgibt.
let procs = []; // [{name, params: [{mode, name, type}]}]

const sqlApi = data => callAdmin('sql_editor.php', null, data);

async function openSqlEditor() {
  current = null;
  showView('sql');
  $('sqlInput').focus();
  try {
    const res = await sqlApi();
    csrf = res.csrf;
    procs = res.procedures;
    $('sqlProcCount').textContent = procs.length;
    $('sqlProcList').innerHTML = procs.map((p, i) => `<li><button type="button" data-proc="${i}" title="In den Editor einfügen"><b>${esc(p.name)}</b><small>(${p.params.map(a => esc((a.mode === 'IN' ? '' : a.mode + ' ') + a.name + ' ' + a.type)).join(', ')})</small></button></li>`).join('') || '<li class="sql-hint">Keine Prozeduren gefunden.</li>';
    // Hinweis: Damit die Liste erscheint, muss 2_procedures-online.sql importiert sein.
    const mode = $('sqlMode');
    mode.hidden = !!procs.length && res.procedures_mode;
    mode.className = 'sql-mode' + (procs.length ? '' : ' warn');
    mode.innerHTML = !procs.length
      ? ICON_ALERT + ' In dieser Datenbank gibt es keine Stored Procedures. Zuerst 2_procedures-online.sql in phpMyAdmin importieren.'
      : ICON_INFO + ' Die Prozeduren sind vorhanden, die Website selbst nutzt sie aber nicht (DB_PROCEDURES ist in config.local.php nicht auf true). Aufrufen kannst du sie hier trotzdem.'
  } catch (err) {
    showSqlError(err.message)
  }
}

// Klick auf eine Prozedur: Vorlage mit Beispielwerten einfügen (OUT-Parameter als @variable).
$('sqlProcList').addEventListener('click', e => {
  const button = e.target.closest('button[data-proc]');
  if (!button) return;
  const p = procs[button.dataset.proc];
  const args = p.params.map(a => {
    if (a.mode !== 'IN') return '@' + a.name.replace(/^p_/, '');
    if (/int|decimal|float|double|numeric/.test(a.type)) return '1';
    if (/password/.test(a.name)) return "'NeuesPasswort123'";
    if (a.name === 'p_role') return "'admin'";
    if (/^(date|datetime|timestamp)/.test(a.type)) return "'2026-01-01'";
    return `'${a.name.replace(/^p_/, '')}'`
  });
  const input = $('sqlInput');
  input.value = `CALL ${p.name}(${args.join(', ')});`;
  input.focus();
  // ersten Wert markieren, damit man ihn gleich überschreiben kann
  const open = input.value.indexOf('(') + 1;
  const first = args[0] || '';
  input.setSelectionRange(open, open + first.length)
});

$('sqlRun').addEventListener('click', runSql);
$('sqlClear').addEventListener('click', () => {
  $('sqlInput').value = '';
  $('sqlInput').focus()
});
$('sqlInput').addEventListener('keydown', e => {
  if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
    e.preventDefault();
    runSql()
  }
});

async function runSql() {
  const sql = $('sqlInput').value;
  if (!sql.trim()) return $('sqlInput').focus();
  $('sqlRun').disabled = true;
  $('sqlOutput').innerHTML = '<p class="sql-hint">Wird ausgeführt …</p>';
  try {
    const res = await sqlApi({ sql });
    showSqlResults(res)
  } catch (err) {
    showSqlError(err.message, err.sql)
  } finally {
    $('sqlRun').disabled = false
  }
}

// AUSGABE: jedes Ergebnis (Result Set) als eigene Tabelle, OUT-Variablen zuletzt.
function showSqlResults(res) {
  const time = new Date().toLocaleTimeString('de-CH');
  const sets = res.results.filter(r => !r.variables);
  let html = `<p class="sql-ok">${ICON_CHECK} Ausgeführt um ${time} in ${res.ms} ms · ${sets.length ? sets.length + ' Ergebnis' + (sets.length > 1 ? 'se' : '') : 'kein Ergebnis (Befehl ohne Ausgabe)'}</p>`;
  html += `<p class="sql-sent">Gesendet: <code>${esc(res.sql)}</code>${res.params.length ? ' mit Werten <code>' + esc(res.params.map(v => v === null ? 'NULL' : JSON.stringify(v)).join(', ')) + '</code>' : ''}</p>`;
  if (res.message) html += `<p class="sql-ok">${esc(res.message)}</p>`;
  html += res.results.map((r, i) => {
    const title = r.variables ? 'OUT-Variablen' : `Ergebnis ${i + 1}`;
    const info = r.variables ? '' : ` <small>${r.total} Zeile${r.total === 1 ? '' : 'n'}${r.total > r.rows.length ? ` · die ersten ${r.rows.length} angezeigt` : ''}</small>`;
    const head = '<tr>' + r.columns.map(c => `<th>${esc(c)}</th>`).join('') + '</tr>';
    const body = r.rows.map(row => '<tr>' + row.map(v => `<td title="${v === null ? '' : esc(v)}">${v === null ? '<i class="null">NULL</i>' : esc(short(v))}</td>`).join('') + '</tr>').join('')
      || `<tr><td colspan="${r.columns.length}">Keine Zeilen.</td></tr>`;
    return `<h3>${title}${info}</h3><div class="admin-scroll"><table class="admin-table">${head}${body}</table></div>`
  }).join('');
  $('sqlOutput').innerHTML = html
}

function showSqlError(text, sql) {
  $('sqlOutput').innerHTML = `<p class="sql-error">${ICON_ALERT} ${esc(text)}</p>` + (sql ? `<p class="sql-sent">Gesendet: <code>${esc(sql)}</code></p>` : '')
}

// SUPPORT: Anfragen der Kunden. Spricht nur mit api/admin/support.php.
let ticketId = null; // aktuell geöffnete Anfrage

const supportApi = (params, data) => callAdmin('support.php', params, data);

// Anzahl offener Anfragen neben dem Knopf "Support"
function showOpenCount(open) {
  $('supportCount').textContent = open;
  $('supportCount').hidden = !open
}

async function openSupport() {
  current = null;
  showView('support');
  await loadSupport();
  // schmaler Bildschirm: Liste steht unter der Tabellenliste
  if (matchMedia('(max-width: 900px)').matches) $('supportView').scrollIntoView({ behavior: 'smooth', block: 'start' })
}

async function loadSupport() {
  try {
    const res = await supportApi({ status: $('supportFilter').value });
    csrf = res.csrf;
    showOpenCount(res.open);
    $('supportKeep').textContent = 'Datenschutz: Erledigte Anfragen werden ' + res.keep_months + ' Monate nach der letzten Änderung automatisch gelöscht.';
    if (res.cleaned) toast(res.cleaned === 1 ? '1 alte erledigte Anfrage wurde gelöscht' : res.cleaned + ' alte erledigte Anfragen wurden gelöscht');
    $('supportTable').innerHTML = '<tr><th>Nr.</th><th>Status</th><th>Betreff</th><th>Von</th><th>Kategorie</th><th>Nachrichten</th><th>Geändert</th></tr>'
      + (res.tickets.map(t => `<tr class="support-row${t.ticket_id === ticketId ? ' active' : ''}" data-ticket="${t.ticket_id}" tabindex="0">
        <td>${t.ticket_id}</td><td><span class="status status-${esc(t.status.replace(' ', '-'))}">${esc(t.status)}</span></td>
        <td>${esc(short(t.subject))}${t.last_sender === 'kunde' && t.status !== 'erledigt' ? ' <span class="support-new" title="Letzte Nachricht vom Kunden" role="img" aria-label="Letzte Nachricht vom Kunden"></span>' : ''}</td>
        <td>${esc(t.name)}${t.guest ? ' <small>(Gast)</small>' : ''}</td><td>${esc(t.category)}</td><td>${t.messages}</td><td>${dateTime(t.updated_at)}</td></tr>`).join('')
      || '<tr><td colspan="7">Keine Anfragen.</td></tr>')
  } catch (err) {
    toast(err.message)
  }
}

async function openTicket(id, data) {
  try {
    const res = data ? await supportApi(null, data) : await supportApi({ ticket_id: id });
    const t = res.ticket;
    ticketId = t.ticket_id;
    $('supportDetail').hidden = false;
    $('supportTitle').textContent = `Nr. ${t.ticket_id} · ${t.subject}`;
    $('supportMeta').innerHTML = `<span class="status status-${esc(t.status.replace(' ', '-'))}">${esc(t.status)}</span>
      ${esc(t.category)}${t.order_id ? ' · Bestellung Nr. ' + t.order_id : ''} · von <b>${esc(t.name)}</b>${t.guest ? ' (Gast)' : ''}
      · <a href="mailto:${encodeURIComponent(t.email).replace(/%40/g, '@')}?subject=${encodeURIComponent('Ihre Anfrage Nr. ' + t.ticket_id + ': ' + t.subject)}">${esc(t.email)}</a>
      · gestellt am ${dateTime(t.created_at)}`;
    $('supportThread').innerHTML = res.messages.map(m => `<div class="msg msg-${esc(m.sender)}"><small>${m.sender === 'support' ? 'Support' + (m.author ? ' (' + esc(m.author) + ')' : '') : 'Kunde'} · ${dateTime(m.created_at)}</small><p>${esc(m.message)}</p></div>`).join('');
    $('supportGuestNote').hidden = !t.guest;
    $('supportStatus').value = t.status;
    $('supportReply').value = data && data.action === 'reply' ? '' : $('supportReply').value;
    await loadSupport();
    $('supportDetail').scrollIntoView({ behavior: 'smooth', block: 'start' });
    return true
  } catch (err) {
    toast(err.message);
    if (err.status === NOT_FOUND_STATUS) closeTicket() // inzwischen gelöscht (z. B. von einem anderen Admin)
    return false
  }
}

// Anfrage zuklappen und die aktuelle Liste zeigen
function closeTicket() {
  ticketId = null;
  $('supportDetail').hidden = true;
  $('supportReply').value = '';
  return loadSupport()
}

$('supportFilter').addEventListener('change', loadSupport);
$('supportTable').addEventListener('click', e => {
  const row = e.target.closest('tr[data-ticket]');
  if (row) {
    $('supportReply').value = '';
    openTicket(+row.dataset.ticket)
  }
});
$('supportTable').addEventListener('keydown', e => {
  if (e.key === 'Enter' && e.target.matches('tr[data-ticket]')) e.target.click()
});
onSubmit($('supportReplyForm'), async e => {
  if (await openTicket(ticketId, { action: 'reply', ticket_id: ticketId, message: $('supportReply').value })) toast('Antwort gespeichert')
});
onSubmit($('supportStatusForm'), async e => {
  if (await openTicket(ticketId, { action: 'status', ticket_id: ticketId, status: $('supportStatus').value })) toast('Status gespeichert')
});

// Anfrage endgültig löschen (nach Rückfrage), danach zurück zur Liste
$('supportDelete').addEventListener('click', async () => {
  const id = ticketId;
  if (!id || !confirm(`Anfrage Nr. ${id} mit allen Nachrichten endgültig löschen? Das lässt sich nicht rückgängig machen.`)) return;
  try {
    await supportApi(null, { action: 'delete', ticket_id: id });
    await closeTicket();
    toast('Anfrage Nr. ' + id + ' gelöscht')
  } catch (err) {
    toast(err.message);
    if (err.status === NOT_FOUND_STATUS) closeTicket()
  }
});

// WARTUNGSMODUS: Kunden sehen wartung.html, Admins arbeiten weiter (api/admin/wartung.php).
// Solange er an ist, gibt der Server diesem Browser ein geheimes Vorschau-Cookie (HttpOnly),
// damit der Admin den Shop trotzdem sieht. JavaScript setzt dafür nichts selbst.
function showWartung(res) {
  if (!res) return;
  if (res.csrf) csrf = res.csrf;
  $('maintBox').hidden = false;
  $('maintBox').classList.toggle('on', res.aktiv);
  $('maintState').textContent = res.aktiv
    ? 'Eingeschaltet seit ' + dateTime(res.seit) + '. Kunden sehen die Wartungsseite, du siehst den Shop als Vorschau.'
    : 'Ausgeschaltet. Der Shop ist für alle normal erreichbar.';
  $('maintToggle').textContent = res.aktiv ? 'Wartung beenden' : 'Wartung einschalten';
  $('maintToggle').classList.toggle('solid', !res.aktiv);
  document.querySelector('.notice').classList.toggle('maint-on', res.aktiv);
  document.querySelector('.notice').textContent = res.aktiv
    // normale Schreibweise statt Grossbuchstaben mit Mittelpunkt (wirkte wie eine Vorlage; Optik-Prüfer 27.12.2026)
    ? 'Wartungsmodus aktiv: Kunden sehen die Wartungsseite.'
    : 'Admin-Bereich: Änderungen wirken sofort in der Datenbank.'
}

$('maintToggle').addEventListener('click', async () => {
  const an = !$('maintBox').classList.contains('on');
  if (an && !confirm('Wartungsmodus einschalten? Kunden sehen dann statt des Shops die Wartungsseite, bis du ihn wieder ausschaltest.')) return;
  $('maintToggle').disabled = true;
  try {
    showWartung(await callAdmin('wartung.php', null, { action: an ? 'an' : 'aus' }));
    toast(an ? 'Wartungsmodus ist eingeschaltet' : 'Der Shop ist wieder für alle offen')
  } catch (err) {
    toast(err.message)
  }
  $('maintToggle').disabled = false
});

// START: Zugriff prüfen und Tabellen laden.
function start() {
  fetch('api/konto/session.php').then(r => r.json()).then(res => {
    if (res.user?.admin) $('adminUser').textContent = 'Admin: ' + res.user.name
  }).catch(() => {});
  loadTables().then(() => {
    $('adminMain').hidden = false;
    $('logoutAdmin').hidden = false;
    supportApi().then(res => res && showOpenCount(res.open)).catch(() => {});
    callAdmin('wartung.php').then(showWartung).catch(() => {})
  }).catch(err => {
    // z. B. Datenbank weg: nicht nur kurz einblenden (sonst bleibt eine leere Seite), sondern stehen lassen
    if (!$('denied').hidden) return;
    showLogin();
    loginMessage(err.message + ' Bitte die Seite später neu laden.')
  })
}
start()
