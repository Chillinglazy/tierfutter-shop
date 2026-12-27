// PRODUKTE: Werden beim Laden der Seite aus der Datenbank geholt (products.php).
// Namen, Preise und Filtereigenschaften in phpMyAdmin in der Tabelle products ändern.
let products = [];
let productById = new Map(); // product_id → Produkt, damit nicht in Schleifen in der Liste gesucht wird
// WARENKORB: Als Gast auf diesem Gerät (localStorage), nach dem Login in der Datenbank.
const GUEST_CART_KEY = 'tierfutter-cart';
// Gast-Warenkorb aus localStorage lesen: kaputter Inhalt = leer, Einträge ohne ganze Menge ≥ 1 fallen weg
function readGuestCart(text) {
  try {
    const cart = JSON.parse(text || '{}');
    if (!cart || typeof cart !== 'object' || Array.isArray(cart)) return {};
    return Object.fromEntries(Object.entries(cart).filter(([, qty]) => Number.isInteger(qty) && qty >= 1))
  } catch {
    return {}
  }
}
let basket = {};
try {
  basket = readGuestCart(localStorage.getItem(GUEST_CART_KEY))
} catch {}
let currentUser = null; // {name} wenn eingeloggt
let authMode = 'login';
let afterLogin = null; // nach dem Anmelden ausführen (z. B. Plan speichern, Bestellung fortsetzen)
let cartQueue = Promise.resolve(); // Warenkorb-Anfragen nacheinander senden
let cartLoadFailed = false; // Konto-Warenkorb konnte nach dem Login nicht geladen werden
let confirmingClear = false; // Rückfrage "Warenkorb leeren?" ist gerade offen
let guestCartToMerge = {}; // Gast-Warenkorb, der beim Login noch nicht übernommen werden konnte
const money = n => 'CHF ' + n.toFixed(2);
// Text aus der Datenbank sicher ins HTML einsetzen (< > & " ' werden unschädlich).
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
// Aufzählung aus der Datenbank ("Diät · Harnwege · 6 × 200 g") als normalen Text mit Kommas zeigen.
// Optik-Prüfer 27.12.2026: ohne das Schild der Karte (stand doppelt: Schild „Diät“ und Zeile „Diät, …“) und
// Mengen ohne Umbruch (auf dem Handy brach „6 × 200 / g“ zwischen Zahl und Einheit).
const NBSP = '\u00a0';
const productDetails = p => String(p.description ?? '').split(' · ')
  .filter(part => part && part !== p.special)
  .map(part => /\d/.test(part) ? part.replaceAll(' ', NBSP) : part)
  .join(', ');
const FILTER_IDS = ['animal', 'type', 'special', 'taste', 'weight', 'age'];
const MAX_QUANTITY = 99; // gleich wie MAX_QUANTITY in includes/config.php
const MAX_QUANTITY_TEXT = 'Mehr als ' + MAX_QUANTITY + ' Stück pro Produkt gehen nicht in den Warenkorb.';
const fieldValue = id => document.getElementById(id).value;
// DATUM aus der Datenbank ("2026-12-25 13:05:00") schweizerisch anzeigen
const toDate = s => new Date(s.replace(' ', 'T'));
const dateTime = s => toDate(s).toLocaleString('de-CH', { dateStyle: 'medium', timeStyle: 'short' });
const dateOnly = s => toDate(s).toLocaleDateString('de-CH');

// Antwort-Status, auf die die Seite besonders reagiert (err.status von api())
const SESSION_EXPIRED_STATUS = 401; // Anmeldung abgelaufen (Leerlauf, Passwort geändert)
const NOT_FOUND_STATUS = 404;      // z. B. Support-Anfrage inzwischen gelöscht
const CART_CHANGED_STATUS = 409;   // Warenkorb im Konto weicht von der Anzeige ab (api/shop/order.php)
const EMAIL_TAKEN_STATUS = 409;    // Registrieren: E-Mail hat schon ein Konto (api/konto/register.php)

// SERVER: PHP-Datei im Ordner api/ aufrufen, z. B. api('shop/cart.php'). Mit data als POST (JSON), sonst GET.
async function api(file, data) {
  let res, json;
  try {
    res = await fetch('api/' + file, data ? {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    } : {});
    json = await res.json()
  } catch {
    throw new Error('Server nicht erreichbar. Bitte Seite neu laden oder später erneut versuchen.')
  }
  if (res.status === 401 && currentUser) throw sessionExpired();
  if (!res.ok) throw Object.assign(new Error(json.error || 'Unbekannter Fehler.'), { status: res.status, wartung: json.wartung === true });
  return json
}

// ANMELDUNG ABGELAUFEN: Der Server kennt die Session nicht mehr (z. B. nach langer Pause).
// Wieder als Gast anzeigen, damit "Anmelden" sichtbar ist; der Warenkorb liegt weiter im Konto.
const CART_LOAD_FAILED = 'Dein Warenkorb konnte nicht geladen werden. Öffne den Warenkorb und tippe auf «Neu laden».';
const SESSION_EXPIRED = 'Deine Anmeldung ist abgelaufen. Bitte melde dich wieder an, dein Warenkorb ist im Konto gespeichert.';
function sessionExpired() {
  const email = currentUser.email || '';
  currentUser = null;
  cartLoadFailed = false;
  basket = {};
  showUser();
  save();
  if (document.getElementById('cart').open) renderCart();
  toast(SESSION_EXPIRED);
  // expired + email: Formulare können gleich das Anmeldefenster für dieses Konto anbieten (askLoginAgain)
  return Object.assign(new Error(SESSION_EXPIRED), { status: SESSION_EXPIRED_STATUS, expired: true, email })
}

// MITTEN IM AUSFÜLLEN ABGELAUFEN (Bestellen, Plan speichern, Support): Anmeldefenster gleich über dem
// Formular öffnen, E-Mail des Kontos vorausgefüllt. Die Eingaben dahinter bleiben stehen (vorher musste
// man das Formular schliessen, sich oben anmelden und z. B. die Adresse neu eintippen); then läuft danach.
const RELOGIN_TEXT = 'Deine Anmeldung ist abgelaufen (z. B. nach längerer Pause oder einer Passwort-Änderung). Melde dich wieder an, deine Eingaben bleiben stehen.';
function askLoginAgain(email, then = null) {
  openLoginThen(then);
  document.getElementById('email').value = email;
  document.getElementById('authMessage').textContent = RELOGIN_TEXT;
  document.getElementById(email ? 'password' : 'email').focus()
}

// PRODUKTKARTE: gleiche Darstellung im Sortiment und im Ernährungsplan.
// SYMBOLE (Linien-Icons statt Emojis, erben die Textfarbe)
const svg = path => `<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${path}</svg>`;
const ICON_CART = svg('<path d="M5 8h14l-1.2 11.1a2 2 0 0 1-2 1.9H8.2a2 2 0 0 1-2-1.9L5 8zM9 8V6a3 3 0 0 1 6 0v2"/>');
const ICON_CHECK = svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>');
const ICON_ALERT = svg('<path d="M12 4l9 16H3L12 4z"/><path d="M12 10v4M12 17.2v.1"/>');
const ICON_PAW = svg('<circle cx="6.5" cy="10" r="1.7"/><circle cx="10" cy="6" r="1.7"/><circle cx="14" cy="6" r="1.7"/><circle cx="17.5" cy="10" r="1.7"/><path d="M12 12c-2.8 0-5 3-5 5 0 1.5 1.3 2.2 2.6 1.8L12 18l2.4.8c1.3.4 2.6-.3 2.6-1.8 0-2-2.2-5-5-5z"/>');
const ICON_TRASH = svg('<path d="M4 7h16M10 11v6M14 11v6M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12M9 7V4h6v3"/>');

// note: Zusatzzeile über dem Preis (Plan: „Passt zu …“). Optik-Prüfer 27.12.2026: stand sie unter dem Knopf,
// verschob eine zweizeilige Notiz Preis und Knopf, die Preise einer Reihe standen nicht auf gleicher Höhe.
function productCard(p, note = '') {
  return `<article class="card" data-product-id="${p.product_id}">
  <div class="product-art" style="--tint:${esc(p.tint)};--bag:${esc(p.color)}">
  ${p.special ? `<span class="badge${p.special === 'Diät' ? ' is-diet' : ''}">${esc(p.special)}</span>` : ''}
  <div class="bag">
  <small>TIERFUTTER-SHOP</small>
  <div class="animal">${ICON_PAW}</div>
  <b>${esc(p.taste)}</b>
  <div class="flavour">NATUR IM NAPF</div>
  <small>${esc(p.size)}</small>
  </div>
  </div>
  <div class="card-body">
  <p class="meta">${esc(p.animal)}, ${esc(p.food_type)}</p>
  <h3>${esc(p.name)}</h3>
  ${p.tag ? `<p class="claim">${esc(p.tag)}</p>` : ''}
  <p class="desc">${esc(productDetails(p))}</p>
  ${note ? `<p class="fits">${note}</p>` : ''}
  <div class="price-line"><strong>${money(p.price)}</strong></div>
  <button class="add" type="button" onclick="add(${p.product_id}, this)" aria-label="${esc(p.name)} in den Warenkorb legen">${ICON_CART}<span>In den Warenkorb</span></button>
  </div>
  </article>`
}

// KATEGORIEN: Kachel setzt den passenden Filter (alle anderen zurück) und zeigt das Sortiment.
function showCategory(tile) {
  FILTER_IDS.forEach(id => document.getElementById(id).value = '');
  document.getElementById('animal').value = tile.dataset.animal;
  document.getElementById('special').value = tile.dataset.special;
  render();
  const smooth = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.getElementById('sortiment').scrollIntoView({ behavior: smooth ? 'smooth' : 'auto' })
}

// Anzahl Produkte pro Kachel, sobald die Produkte geladen sind
function updateCategoryCounts() {
  document.querySelectorAll('.cat').forEach(tile => {
    const { animal, special } = tile.dataset;
    const n = products.filter(p => (!animal || p.animal === animal) && (!special || p.special === special)).length;
    if (n) tile.querySelector('.cat-count').textContent = n + (n === 1 ? ' Produkt' : ' Produkte')
  })
}

// BEWEGUNG: Bereiche und Produktkarten blenden beim Scrollen sanft ein (nur was ins Bild kommt).
// Ohne IntersectionObserver oder bei "Bewegung reduzieren" passiert nichts: alles ist sofort sichtbar.
const REVEAL_STEP_MS = 60;   // Versatz zwischen Karten einer Reihe
const REVEAL_COLUMNS = 4;    // so viele Karten stehen höchstens nebeneinander
const revealObserver = 'IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches
  ? new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    revealObserver.unobserve(e.target);
    e.target.classList.add('is-visible');
    // danach Klassen entfernen, damit Hover-Effekte wieder normal greifen
    e.target.addEventListener('transitionend', () => {
      e.target.classList.remove('reveal', 'is-visible');
      e.target.style.removeProperty('--reveal-delay')
    }, { once: true })
  }), { rootMargin: '0px 0px -6% 0px' })
  : null;
if (revealObserver) document.documentElement.classList.add('js-reveal');

function reveal(elements, stagger) {
  if (!revealObserver) return;
  [...elements].forEach((el, i) => {
    el.classList.add('reveal');
    if (stagger) el.style.setProperty('--reveal-delay', (i % REVEAL_COLUMNS) * REVEAL_STEP_MS + 'ms');
    revealObserver.observe(el)
  })
}

// PRODUKTLISTE: Auswahl anhand der Filter anzeigen.
function render() {
  const vals = Object.fromEntries(FILTER_IDS.map(id => [id, fieldValue(id)]));

  const list = products.filter(p => (!vals.animal || p.animal === vals.animal) && (!vals.type || p.food_type === vals.type) && (!vals.special || p.special === vals.special) && (!vals.taste || p.taste === vals.taste) && (!vals.age || (+vals.age >= p.age_min && +vals.age <= p.age_max)) && (!vals.weight || (+vals.weight >= p.weight_min && +vals.weight <= p.weight_max)));

  sortProducts(list, fieldValue('sort'));
  document.getElementById('resultCount').textContent = list.length === 1 ? '1 Produkt' : list.length + ' Produkte';

  showProductCards(list);

  document.getElementById('filterInfo').textContent = vals.age || vals.weight ? 'Beispielauswahl nach Alter und Gewicht, keine Fütterungsempfehlung.' : 'Die Auswahl passt sich sofort an.'
}
// TEMPO: Karten nur neu bauen, wenn sich die Auswahl ändert. Beim Tippen ('1' → '12' → '12.5') bleibt sie
// meist gleich; ein Neubau kostet auf schwachen Handys spürbar Zeit und liesse alle Karten neu einblenden.
let shownCards = null; // Schlüssel der angezeigten Auswahl (Produktnummern oder Leer-Text)
function showProductCards(list) {
  const html = list.length ? '' : '<div class="empty">' + emptyFilterText() + '</div>';
  const key = html || list.map(p => p.product_id).join();
  if (key === shownCards) return;
  shownCards = key;
  // alte Karten nicht mehr beobachten, bevor sie ersetzt werden
  if (revealObserver) document.querySelectorAll('#products .card.reveal').forEach(el => revealObserver.unobserve(el));
  document.getElementById('products').innerHTML = html || list.map(p => productCard(p)).join('');
  reveal(document.querySelectorAll('#products .card'), true)
}
FILTER_IDS.forEach(id => document.getElementById(id).addEventListener('input', render));
document.getElementById('sort').addEventListener('change', render);

// LEERE AUSWAHL: Bei einer unmöglichen Zahl (z. B. Gewicht -5) sagen, was nicht stimmt.
function emptyFilterText() {
  const invalid = ['weight', 'age'].filter(id => !document.getElementById(id).validity.valid);
  if (invalid.length) return (invalid.includes('weight') ? 'Bitte ein Gewicht über 0 kg eingeben' : 'Bitte ein Alter ab 0 Jahren eingeben') + '.<br>Oder setze die Auswahl zurück.';
  return 'Für diese Auswahl gibt es noch kein Beispielprodukt.<br>Probiere andere Filter oder setze die Auswahl zurück.'
}

// SORTIEREN: '' = Reihenfolge aus der Datenbank (Empfehlung)
function sortProducts(list, by) {
  const byName = (a, b) => a.name.localeCompare(b.name, 'de');
  if (by === 'preis-auf') list.sort((a, b) => a.price - b.price || byName(a, b));
  if (by === 'preis-ab') list.sort((a, b) => b.price - a.price || byName(a, b));
  if (by === 'name') list.sort(byName)
}

// SEO: Produkte als strukturierte Daten (schema.org) für Suchmaschinen, einmal nach dem Laden
function productStructuredData() {
  const data = {
    '@context': 'https://schema.org', '@type': 'ItemList', name: 'Tierfutter-Sortiment',
    itemListElement: products.map((p, i) => ({
      '@type': 'ListItem', position: i + 1,
      item: {
        '@type': 'Product', name: p.name, description: p.description, category: p.animal + ' · ' + p.food_type,
        brand: { '@type': 'Brand', name: 'Tierfutter-Shop' },
        offers: { '@type': 'Offer', price: Number(p.price).toFixed(2), priceCurrency: 'CHF', availability: 'https://schema.org/InStock' }
      }
    }))
  };
  const tag = document.createElement('script');
  tag.type = 'application/ld+json';
  tag.textContent = JSON.stringify(data);
  document.head.appendChild(tag)
}

// FILTER: Alle Eingaben zurücksetzen.
function resetFilters() {
  FILTER_IDS.forEach(id => document.getElementById(id).value = '');
  render()
}

// Gast-Warenkorb speichern und Anzahl im Header anzeigen.
function save() {
  if (!currentUser) try {
    localStorage.setItem(GUEST_CART_KEY, JSON.stringify(basket))
  } catch {}
  const count = document.getElementById('count');
  const items = Object.values(basket).reduce((a, b) => a + b, 0);
  if (count.dataset.ready && items > +count.textContent) bumpCart();
  count.dataset.ready = '1'; // beim ersten Anzeigen (Seite laden) nicht hüpfen
  count.textContent = items;
  count.classList.toggle('is-zero', items === 0)
}

// Warenkorb-Knopf hüpft kurz, wenn etwas dazukommt
function bumpCart() {
  const button = document.querySelector('.cart-btn');
  button.classList.remove('bump');
  void button.offsetWidth; // Animation neu starten, auch bei schnellen Klicks
  button.classList.add('bump')
}

// MELDUNG unten in der Mitte. Als Popover liegt sie über offenen Dialogen (sonst hinter deren grauem Hintergrund).
const TOAST_MS = 2200;             // kurze Meldung (z. B. „Im Warenkorb“)
const TOAST_MS_PRO_ZEICHEN = 55;   // Lesezeit pro Zeichen bei langen Meldungen (ca. 18 Zeichen/Sekunde)
// 27.12.2026 (Optik-Prüfer): lange Meldungen wie „Anmeldung abgelaufen“ (110 Zeichen) verschwanden nach
// 2,2 s, bevor man sie fertig lesen konnte → Anzeigedauer wächst mit der Textlänge.
const toastDauer = text => Math.max(TOAST_MS, text.length * TOAST_MS_PRO_ZEICHEN);
let toastTimer;
function toast(text) {
  const t = document.getElementById('toast');
  t.textContent = text;
  t.style.display = 'block';
  if (t.showPopover) {
    t.popover = 'manual';
    if (t.matches(':popover-open')) t.hidePopover(); // neu öffnen = wieder zuoberst
    t.showPopover()
  }
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    t.style.display = 'none';
    if (t.hidePopover && t.matches(':popover-open')) t.hidePopover()
  }, toastDauer(text))
}

// Eingeloggt: Änderung an cart.php senden, Antwort ist der neue Warenkorb.
function cartRequest(data) {
  cartQueue = cartQueue.catch(() => {}).then(() => api('shop/cart.php', data)).then(res => {
    basket = res.items;
    save();
    if (document.getElementById('cart').open) renderCart()
  });
  return cartQueue
}

async function add(id, button) {
  if ((basket[id] || 0) >= MAX_QUANTITY) return toast(MAX_QUANTITY_TEXT);
  if (currentUser) {
    try {
      await cartRequest({ action: 'add', product_id: id })
    } catch (err) {
      return toast(err.message)
    }
  } else {
    basket[id] = (basket[id] || 0) + 1;
    save()
  }
  const product = productById.get(id);
  toast((product ? '«' + product.name + '»' : 'Produkt') + ' liegt im Warenkorb');
  if (button) showAdded(button)
}

// RÜCKMELDUNG am Knopf: kurz "Hinzugefügt" mit Häkchen, danach wieder normal
const ADDED_MS = 1600; // so lange bleibt die Bestätigung stehen
function showAdded(button) {
  const label = button.querySelector('span');
  button.classList.add('added');
  button.querySelector('svg').outerHTML = ICON_CHECK;
  label.textContent = 'Hinzugefügt';
  clearTimeout(button.addedTimer);
  button.addedTimer = setTimeout(() => {
    button.classList.remove('added');
    button.querySelector('svg').outerHTML = ICON_CART;
    label.textContent = 'In den Warenkorb'
  }, ADDED_MS)
}

function change(id, n) {
  if (n > 0 && (basket[id] || 0) >= MAX_QUANTITY) return toast(MAX_QUANTITY_TEXT);
  if (currentUser) return cartRequest({ action: 'change', product_id: id, delta: n }).catch(err => toast(err.message));
  basket[id] = Math.min((basket[id] || 0) + n, MAX_QUANTITY);
  if (basket[id] <= 0) delete basket[id];
  save();
  renderCart()
}

// WARENKORBFENSTER: Mengen und Gesamtpreis anzeigen.
// Produkte, die im Warenkorb liegen (Reihenfolge wie im Sortiment)
const cartProducts = () => products.filter(p => basket[p.product_id]);

function renderCart() {
  const items = cartProducts();
  const focusedId = document.activeElement && document.activeElement.dataset.qtyFor; // Fokus im Mengenfeld behalten
  renderCartTools();
  if (currentUser && cartLoadFailed) {
    // Angemeldet, aber der Konto-Warenkorb fehlt: nicht "leer" melden, "Neu laden" steht darunter
    return showCartMessage('Dein Warenkorb konnte gerade nicht geladen werden. Er bleibt in deinem Konto gespeichert. Tippe auf «Neu laden».')
  }
  if (!products.length && Object.keys(basket).length) {
    // Produkte konnten nicht geladen werden: nicht "leer" melden, der Warenkorb ist ja noch da
    return showCartMessage('Dein Warenkorb kann gerade nicht angezeigt werden, weil die Produkte nicht geladen wurden. Er bleibt gespeichert. Bitte lade die Seite später neu.')
  }

  document.getElementById('cartItems').innerHTML = items.length ? items.map(cartRow).join('') : 'Dein Warenkorb ist noch leer.';
  const count = items.reduce((sum, p) => sum + basket[p.product_id], 0);
  document.getElementById('total').innerHTML = items.length
    ? `<span>Total <small>(${count} Artikel)</small></span><strong>${money(cartTotal())}</strong>`
    : '';
  document.getElementById('orderBtn').hidden = !items.length;
  if (focusedId) {
    const input = document.querySelector(`[data-qty-for="${focusedId}"]`);
    if (input) input.focus()
  }
}

// Eine Zeile im Warenkorb: kleine Packung, Name, Grösse und Stückpreis, Menge (−/Feld/+), Zeilensumme, entfernen
function cartRow(p) {
  const id = p.product_id;
  return `<div class="cart-row">` +
    `<span class="cart-thumb" style="--bag:${esc(p.color)}">${ICON_PAW}</span>` +
    `<div class="cart-info"><strong>${esc(p.name)}</strong><small>${esc(p.size)}, je ${money(p.price)}</small></div>` +
    `<button class="cart-remove" type="button" onclick="removeFromCart(${id})" aria-label="${esc(p.name)} entfernen">${ICON_TRASH}</button>` +
    `<div class="qty"><button type="button" onclick="change(${id},-1)" aria-label="Menge reduzieren">−</button>` +
    `<input class="qty-input" type="number" inputmode="numeric" min="0" max="${MAX_QUANTITY}" step="1" value="${basket[id]}" data-qty-for="${id}" aria-label="Menge ${esc(p.name)}" onchange="setQuantity(${id}, this)">` +
    `<button type="button" onclick="change(${id},1)" aria-label="Menge erhöhen">+</button></div>` +
    `<span class="cart-line">${money(p.price * basket[id])}</span></div>`
}

function showCartMessage(text) {
  document.getElementById('cartItems').textContent = text;
  document.getElementById('total').textContent = '';
  document.getElementById('orderBtn').hidden = true
}

// Knöpfe unter der Liste: "Neu laden" (nur mit Konto) und "Warenkorb leeren" (nur wenn etwas drin ist),
// oder an ihrer Stelle die Rückfrage vor dem Leeren.
function renderCartTools() {
  const hasItems = Object.keys(basket).length > 0;
  if (!hasItems) confirmingClear = false;
  document.getElementById('cartReload').hidden = !currentUser;
  document.getElementById('cartClear').hidden = !hasItems;
  document.getElementById('cartTools').hidden = confirmingClear || !(currentUser || hasItems);
  document.getElementById('cartConfirm').hidden = !confirmingClear
}

// MENGE EINTIPPEN: 0 entfernt das Produkt, mehr als 99 wird auf 99 begrenzt, Unsinn stellt die alte Menge wieder her.
function setQuantity(id, input) {
  const typed = input.value.trim();
  const n = Number(typed);
  if (typed === '' || !Number.isInteger(n) || n < 0) {
    toast('Bitte eine ganze Zahl von 1 bis ' + MAX_QUANTITY + ' eingeben (0 entfernt das Produkt).');
    return renderCart()
  }
  if (n === 0) return removeFromCart(id);
  if (n > MAX_QUANTITY) toast(MAX_QUANTITY_TEXT);
  const quantity = Math.min(n, MAX_QUANTITY);
  if (currentUser) return cartRequest({ action: 'set', product_id: id, quantity }).catch(cartFailed);
  basket[id] = quantity;
  save();
  renderCart()
}

function removeFromCart(id) {
  if (currentUser) return cartRequest({ action: 'remove', product_id: id }).catch(cartFailed);
  delete basket[id];
  save();
  renderCart()
}

// Änderung abgelehnt: Meldung zeigen und die gültige Menge wieder anzeigen
function cartFailed(err) {
  toast(err.message);
  if (document.getElementById('cart').open) renderCart()
}

// WARENKORB LEEREN: zuerst im Fenster nachfragen, dann alles entfernen
function askClearCart() {
  confirmingClear = true;
  renderCartTools();
  document.getElementById('cartClearNo').focus()
}

function cancelClearCart() {
  confirmingClear = false;
  renderCartTools();
  document.getElementById('cartClear').focus()
}

async function clearCart() {
  const button = document.getElementById('cartClearYes');
  button.disabled = true;
  try {
    if (currentUser) {
      await cartRequest({ action: 'clear' })
    } else {
      basket = {};
      save()
    }
    toast('Dein Warenkorb ist jetzt leer.')
  } catch (err) {
    toast(err.message)
  } finally {
    button.disabled = false;
    confirmingClear = false;
    renderCart()
  }
}

function cartTotal() {
  return cartProducts().reduce((sum, p) => sum + p.price * basket[p.product_id], 0)
}

function openCart() {
  confirmingClear = false;
  renderCart();

  document.getElementById('cart').showModal()
}

// LOGIN UND REGISTRIERUNG: Formular im Dialog, Prüfung in register.php / login.php.
function openAuth(mode) {
  authMode = mode;
  document.getElementById('authForm').reset();

  document.getElementById('authMessage').textContent = '';
  document.getElementById('authTeam').hidden = true;

  const reg = mode === 'register';

  document.getElementById('authTitle').textContent = reg ? 'Schön, dass du da bist.' : 'Willkommen zurück.';
  document.getElementById('authNote').textContent = reg ? 'Erstelle ein Konto mit Name, E-Mail und Passwort. Dein Warenkorb wird danach in deinem Konto gespeichert.' : 'Melde dich mit deiner E-Mail und deinem Passwort an.';
  document.getElementById('nameLabel').style.display = reg ? 'block' : 'none';
  document.getElementById('name').required = reg;
  document.getElementById('password').autocomplete = reg ? 'new-password' : 'current-password';
  document.getElementById('authSubmit').textContent = reg ? 'Registrieren' : 'Anmelden';
  document.getElementById('authSwitchText').textContent = reg ? 'Schon ein Konto?' : 'Noch kein Konto?';
  document.getElementById('authSwitch').textContent = reg ? 'Anmelden' : 'Registrieren';
  document.getElementById('forgotBtn').hidden = reg;
  const auth = document.getElementById('auth');
  if (!auth.open) auth.showModal()
}

// ANMELDEN, DANACH then() AUSFÜHREN (Plan speichern, Bestellung fortsetzen …). Der Auftrag gilt, bis man
// angemeldet ist oder Anmelde- und Passwort-vergessen-Fenster beide schliesst (forgetAfterLoginWhenClosed).
function openLoginThen(then) {
  openAuth('login');
  afterLogin = then
}

// Anmelde- und Passwort-vergessen-Fenster beide zu, ohne Login: nichts mehr nachträglich ausführen.
// Der Umweg „Passwort vergessen?“ → „Zurück zum Anmelden“ behält den Auftrag (z. B. Plan speichern).
// (close kommt erst nach dem Öffnen des anderen Fensters an, darum genügt der Blick auf beide.)
function forgetAfterLoginWhenClosed() {
  if (!currentUser && !document.getElementById('auth').open && !document.getElementById('reset').open) afterLogin = null
}
['auth', 'reset'].forEach(id => document.getElementById(id).addEventListener('close', forgetAfterLoginWhenClosed));

// Im Dialog zwischen Anmelden und Registrieren wechseln.
// Eingetippte E-Mail und Passwort bleiben beim Wechsel stehen.
document.getElementById('authSwitch').addEventListener('click', () => {
  const email = fieldValue('email'), password = fieldValue('password');
  openAuth(authMode === 'register' ? 'login' : 'register');
  document.getElementById('email').value = email;
  document.getElementById('password').value = password
});
document.getElementById('authForm').addEventListener('submit', async e => {
  e.preventDefault();
  const reg = authMode === 'register';
  const button = document.getElementById('authSubmit');
  const data = {
    email: document.getElementById('email').value,
    password: document.getElementById('password').value
  };
  if (reg) data.name = document.getElementById('name').value;
  button.disabled = true;
  try {
    const res = await api(reg ? 'konto/register.php' : 'konto/login.php', data);
    const cartOk = await loggedIn(res.user, true);
    document.getElementById('auth').close();
    if (cartOk) toast('Hallo ' + res.user.name + ', schön, dass du da bist.');
    // Kam der Login z. B. von "Anmelden und Plan speichern": den Plan jetzt wirklich speichern
    const next = afterLogin;
    afterLogin = null;
    if (next) next()
  } catch (err) {
    document.getElementById('authMessage').textContent = err.message;
    // Wartung: Hier kann sich niemand anmelden, auch Admins nicht. Ihnen den Weg zum Admin-Login zeigen.
    document.getElementById('authTeam').hidden = !err.wartung;
    // Schon ein Konto, Passwort vergessen? Den Weg dorthin gleich hier zeigen (sonst erst über „Anmelden“)
    if (reg && err.status === EMAIL_TAKEN_STATUS) document.getElementById('forgotBtn').hidden = false
  } finally {
    button.disabled = false
  }
});

// PASSWORT VERGESSEN (api/konto/passwort.php): ohne Schlüssel einen Link per E-Mail anfordern,
// mit dem Schlüssel aus dem Link (#passwort-neu=…) ein neues Passwort setzen.
const RESET_HASH = '#passwort-neu=';
const RESET_LINK_INVALID = 400;   // passwort.php: Link ungültig, abgelaufen oder schon benutzt
const RESET_UNAVAILABLE = 503;    // passwort.php: E-Mail-Versand aus oder kaputt → Weg zum Support zeigen
let resetToken = '';

// Feld zeigen und Pflicht machen, oder ausblenden
function showResetField(labelId, visible) {
  const label = document.getElementById(labelId);
  label.hidden = !visible;
  label.querySelector('input').required = visible
}

function openReset(token = '') {
  resetToken = token;
  const setzen = token !== '';
  document.getElementById('resetForm').reset();
  document.getElementById('resetMessage').textContent = '';
  document.getElementById('resetTitle').textContent = setzen ? 'Neues Passwort setzen' : 'Passwort vergessen?';
  document.getElementById('resetNote').textContent = setzen
    ? 'Wähle ein neues Passwort mit mindestens 8 Zeichen.'
    : 'Gib die E-Mail-Adresse deines Kontos ein. Wir schicken dir einen Link, mit dem du ein neues Passwort setzen kannst.';
  showResetField('resetEmailLabel', !setzen);
  showResetField('resetPasswordLabel', setzen);
  showResetField('resetPassword2Label', setzen);
  document.getElementById('resetSubmit').textContent = setzen ? 'Passwort speichern' : 'Link schicken';
  document.getElementById('resetSupport').hidden = true;
  const dialog = document.getElementById('reset');
  if (!dialog.open) dialog.showModal()
}

// Link aus der E-Mail geöffnet: Schlüssel sofort aus der Adresszeile entfernen (nicht im Verlauf lassen)
function openResetFromLink() {
  if (!location.hash.startsWith(RESET_HASH)) return;
  const token = location.hash.slice(RESET_HASH.length);
  history.replaceState(null, '', location.pathname + location.search);
  openReset(token)
}

async function requestResetLink() {
  const res = await api('konto/passwort.php', { action: 'anfordern', email: fieldValue('resetEmail') });
  document.getElementById('resetMessage').textContent = res.message
}

// Neues Passwort gespeichert: zum Anmelden mit vorausgefüllter E-Mail (wer schon angemeldet ist, bleibt es)
async function setNewPassword() {
  const res = await api('konto/passwort.php', { action: 'setzen', token: resetToken, password: fieldValue('resetPassword') });
  document.getElementById('reset').close();
  if (currentUser) return toast('Dein Passwort ist geändert.');
  openAuth('login');
  document.getElementById('email').value = res.email;
  document.getElementById('authMessage').textContent = 'Dein Passwort ist geändert. Melde dich jetzt mit dem neuen Passwort an.';
  document.getElementById('password').focus()
}

// Auch wenn der Link in einen schon offenen Shop-Tab eingefügt wird (Seite lädt dann nicht neu)
window.addEventListener('hashchange', openResetFromLink);
document.getElementById('forgotBtn').addEventListener('click', () => {
  const email = fieldValue('email');
  document.getElementById('auth').close();
  openReset();
  document.getElementById('resetEmail').value = email
});
// Zurück zum Anmelden: eine schon getippte E-Mail mitnehmen
document.getElementById('resetBack').addEventListener('click', () => {
  const email = fieldValue('resetEmail');
  document.getElementById('reset').close();
  openAuth('login');
  document.getElementById('email').value = email
});

// Kein E-Mail-Versand möglich: Support-Formular öffnen, Kategorie Konto und E-Mail schon ausgefüllt
document.getElementById('resetSupport').addEventListener('click', () => {
  const email = fieldValue('resetEmail');
  document.getElementById('reset').close();
  document.getElementById('spCategory').value = 'Konto';
  document.getElementById('spSubject').value ||= 'Passwort vergessen';
  if (!currentUser) document.getElementById('spEmail').value ||= email;
  document.getElementById('supportForm').scrollIntoView({ behavior: 'smooth', block: 'start' });
  document.getElementById('spMessage').focus({ preventScroll: true })
});

// Link ungültig/abgelaufen/schon benutzt: gleich auf „Neuen Link anfordern“ umschalten (statt eines
// „Passwort speichern“, das nie mehr wirkt) und erklären, was passiert ist.
function showResetError(err) {
  if (resetToken && err.status === RESET_LINK_INVALID) openReset();
  document.getElementById('resetMessage').textContent = err.message;
  // in der Wartung ist auch das Support-Formular zu
  document.getElementById('resetSupport').hidden = err.status !== RESET_UNAVAILABLE || err.wartung
}
document.getElementById('resetForm').addEventListener('submit', async e => {
  e.preventDefault();
  const message = document.getElementById('resetMessage');
  if (resetToken && fieldValue('resetPassword') !== fieldValue('resetPassword2')) {
    message.textContent = 'Die beiden Passwörter sind nicht gleich.';
    return
  }
  const button = document.getElementById('resetSubmit');
  button.disabled = true;
  message.textContent = '';
  document.getElementById('resetSupport').hidden = true;
  try {
    await (resetToken ? setNewPassword() : requestResetLink())
  } catch (err) {
    showResetError(err)
  } finally {
    button.disabled = false
  }
});

// Nach dem Login: Gast-Warenkorb in die Datenbank übernehmen und Header anpassen.
// Gibt false zurück, wenn der Warenkorb nicht geladen werden konnte (der Login gilt trotzdem).
async function loggedIn(user, mergeGuestCart) {
  currentUser = user;
  guestCartToMerge = mergeGuestCart ? basket : {};
  showUser();
  try {
    await loadAccountCart();
    return true
  } catch {
    if (currentUser) toast(CART_LOAD_FAILED); // bei abgelaufener Anmeldung kam schon eine Meldung
    return false
  }
}

// Konto-Warenkorb vom Server holen; ein noch offener Gast-Warenkorb wird dabei übernommen.
async function loadAccountCart() {
  const guest = guestCartToMerge;
  try {
    await cartRequest(Object.keys(guest).length ? { action: 'merge', items: guest } : undefined)
  } catch (err) {
    cartLoadFailed = true;
    basket = {};
    save();
    throw err
  }
  cartLoadFailed = false;
  guestCartToMerge = {};
  try {
    localStorage.removeItem(GUEST_CART_KEY)
  } catch {}
}

// MEHRERE FENSTER: Ändert ein anderer Tab den Gast-Warenkorb, hier dasselbe anzeigen
// (sonst überschreibt dieser Tab beim nächsten Klick die Produkte des anderen).
// Wurde er dort entfernt, hat sich der Kunde dort angemeldet: Anmeldung hier übernehmen.
window.addEventListener('storage', e => {
  if (e.key !== GUEST_CART_KEY || currentUser) return;
  if (e.newValue === null) return restoreSession().catch(() => {});
  basket = readGuestCart(e.newValue);
  save();
  if (document.getElementById('cart').open) renderCart()
});

// WARENKORB "Neu laden" (nur mit Konto): holt den Warenkorb nochmals vom Server, z. B. wenn er nach
// dem Login nicht kam (Datenbank kurz weg, Wartung) oder auf einem anderen Gerät geändert wurde.
// Lädt bei Bedarf auch die Produkte nach.
async function reloadCart() {
  const button = document.getElementById('cartReload');
  button.disabled = true;
  try {
    if (!products.length) await loadProducts();
    await loadAccountCart();
    toast('Warenkorb neu geladen')
  } catch (err) {
    if (currentUser) toast(err.message) // bei abgelaufener Anmeldung kam schon eine Meldung
  } finally {
    button.disabled = false;
    renderCart()
  }
}

async function logout() {
  let res;
  try {
    res = await api('konto/logout.php', {})
  } catch (err) {
    return toast(err.message)
  }
  currentUser = null;
  cartLoadFailed = false;
  basket = {};
  showUser();
  save();
  // WARTUNG: Ohne Admin-Vorschau antwortet der Shop nicht mehr, auch „Anmelden“ hier nicht.
  // Neu laden zeigt die Wartungsseite mit dem Link zum Admin-Login.
  if (res.wartung) return location.reload();
  // Optik-Prüfer 26.12.2026: Der fokussierte Menüknopf verschwindet beim Abmelden, der Fokus fiel
  // auf den Seitenanfang. Darum auf „Anmelden“ setzen (Tastatur bleibt an derselben Stelle im Kopf).
  document.getElementById('loginBtn').focus();
  toast('Bis bald!')
}

// ZURÜCK-KNOPF: Der Browser kann die Seite samt Bestellungen und Anfragen aus seinem Speicher holen, auch wenn
// man inzwischen abgemeldet ist. Stimmt das angezeigte Konto nicht mehr mit dem Server überein: neu laden.
window.addEventListener('pageshow', async e => {
  if (!e.persisted || !currentUser) return;
  const { user } = await api('konto/session.php').catch(() => ({ user: null }));
  if (user?.email !== currentUser?.email) location.reload()
});

// HEADER: Konto-Menü des eingeloggten Users oder Anmelde-Knöpfe anzeigen.
function showUser() {
  const name = currentUser ? String(currentUser.name || '').trim() : '';
  closeAccountMenu();
  document.getElementById('account').hidden = !currentUser;
  document.getElementById('userInfo').textContent = name.split(/\s+/)[0];
  document.getElementById('accountFull').textContent = name;
  document.getElementById('avatar').textContent = initials(name);
  document.getElementById('adminBtn').hidden = !(currentUser && currentUser.admin);
  loadUnread();
  updatePlanSave();
  fillSupportForm();
  document.getElementById('registerBtn').hidden = !!currentUser;
  document.getElementById('loginBtn').hidden = !!currentUser;
  // Link aus der E-Mail im angemeldeten Shop geöffnet: „Zurück zum Anmelden“ führte ins Leere
  document.getElementById('resetBack').parentElement.hidden = !!currentUser;
  document.getElementById('cartNote').textContent = currentUser ? 'Dein Warenkorb ist in deinem Konto gespeichert.' : 'Als Gast wird der Warenkorb auf diesem Gerät gespeichert. Du kannst auch ohne Konto bestellen.'
}

// SUPPORT-ANTWORTEN: Zahl ungelesener Antworten am Konto-Knopf und bei "Meine Support-Anfragen".
// Fällt die Abfrage aus (z. B. Datenbank-Update fehlt), bleibt die Zahl einfach weg.
async function loadUnread() {
  if (!currentUser) return setUnread(0);
  try {
    setUnread((await api('support/tickets.php?unread=1')).unread)
  } catch {
    setUnread(0)
  }
}

function setUnread(count) {
  const n = Math.max(0, parseInt(count, 10) || 0);
  const badge = document.getElementById('ticketsCount');
  badge.textContent = n;
  badge.hidden = n === 0;
  document.getElementById('accountDot').hidden = n === 0;
  document.getElementById('accountBtn').setAttribute('aria-label',
    'Konto-Menü' + (n ? ', ' + n + (n === 1 ? ' neue Antwort' : ' neue Antworten') + ' vom Support' : ''))
}

// Wer den Tab wieder öffnet, sieht inzwischen eingegangene Antworten.
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'visible') loadUnread()
});

// Anfangsbuchstaben für den runden Konto-Knopf ("Quang Huynh Minh" → "QM").
function initials(name) {
  const parts = name.split(/\s+/).filter(Boolean);
  if (!parts.length) return '?';
  const last = parts.length > 1 ? parts[parts.length - 1][0] : '';
  return (parts[0][0] + last).toUpperCase()
}

// KONTO-MENÜ: öffnen/schliessen, schliesst bei Klick daneben und mit Escape.
function toggleAccountMenu() {
  const menu = document.getElementById('accountMenu');
  if (menu.hidden) openAccountMenu();
  else closeAccountMenu()
}

function openAccountMenu() {
  document.getElementById('accountMenu').hidden = false;
  document.getElementById('accountBtn').setAttribute('aria-expanded', 'true');
  document.querySelector('#accountMenu [role=menuitem]').focus()
}

function closeAccountMenu() {
  document.getElementById('accountMenu').hidden = true;
  document.getElementById('accountBtn').setAttribute('aria-expanded', 'false')
}

// Menüeintrag ausführen und das Menü dabei schliessen.
function runMenuItem(action) {
  closeAccountMenu();
  action()
}

document.addEventListener('click', e => {
  if (!e.target.closest('#account')) closeAccountMenu()
});
// Mit der Tabulatortaste aus dem Menü hinaus: Menü schliessen (sonst liegt es offen über der Seite)
document.addEventListener('focusin', e => {
  if (!e.target.closest('#account')) closeAccountMenu()
});

document.addEventListener('keydown', e => {
  const menu = document.getElementById('accountMenu');
  if (menu.hidden) return;
  if (e.key === 'Escape') {
    closeAccountMenu();
    document.getElementById('accountBtn').focus();
    return
  }
  if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
  // Pfeiltasten wandern durch die sichtbaren Einträge.
  const items = [...menu.querySelectorAll('[role=menuitem]:not([hidden])')];
  const step = e.key === 'ArrowDown' ? 1 : -1;
  const next = (items.indexOf(document.activeElement) + step + items.length) % items.length;
  items[next].focus();
  e.preventDefault()
});

// BESTELLEN: Formular öffnen, bei eingeloggten Usern Name und E-Mail vorausfüllen.
function openCheckout() {
  const form = document.getElementById('checkoutForm');
  form.reset();
  form.hidden = false;
  document.getElementById('checkoutDone').hidden = true;
  document.getElementById('checkoutMessage').textContent = '';
  document.getElementById('cardNote').hidden = true;
  if (currentUser) {
    const [first, ...rest] = currentUser.name.split(' ');
    document.getElementById('coFirst').value = first;
    document.getElementById('coLast').value = rest.join(' ');
    document.getElementById('coEmail').value = currentUser.email || ''
  }
  showCheckoutTotal();
  document.getElementById('cart').close();
  document.getElementById('checkout').showModal()
}

// Hinweis bei Kreditkarte: keine Kartendaten in diesem Shop
document.querySelectorAll('input[name="payment"]').forEach(r => r.addEventListener('change', () => {
  document.getElementById('cardNote').hidden = document.querySelector('input[name="payment"]:checked').value !== 'Kreditkarte'
}));

// Eingaben des Bestellformulars für order.php
function checkoutData() {
  const checked = id => document.getElementById(id).checked;
  return {
    first_name: fieldValue('coFirst'),
    last_name: fieldValue('coLast'),
    email: fieldValue('coEmail'),
    phone: fieldValue('coPhone'),
    street: fieldValue('coStreet'),
    zip: fieldValue('coZip'),
    city: fieldValue('coCity'),
    payment_method: document.querySelector('input[name="payment"]:checked').value,
    terms: checked('coTerms'),
    privacy: checked('coPrivacy'),
    newsletter: checked('coNewsletter'),
    account: !!currentUser, // Server meldet, falls die Anmeldung inzwischen abgelaufen ist
    items: basket // nur für Gäste, Preise rechnet der Server
  }
}

// Bestellung angekommen: Warenkorb leeren und Danke-Text statt Formular zeigen
function showOrderDone(firstName, res) {
  basket = {};
  save();
  document.getElementById('checkoutForm').hidden = true;
  document.getElementById('checkoutDoneText').textContent = 'Danke, ' + firstName + '! Deine Bestellung Nr. ' + res.order_id + ' über ' + money(res.total) + ' ist eingegangen.';
  document.getElementById('checkoutDone').hidden = false;
  // Dialog während des Sendens geschlossen? Bestätigung trotzdem zeigen, sonst ist nur der Warenkorb weg.
  const dialog = document.getElementById('checkout');
  if (!dialog.open) dialog.showModal();
  if (currentUser) fillSupportForm() // neue Bestellung im Support-Formular auswählbar
}

document.getElementById('checkoutForm').addEventListener('submit', async e => {
  e.preventDefault();
  const button = document.getElementById('checkoutSubmit');
  const data = checkoutData();
  button.disabled = true;
  try {
    showOrderDone(data.first_name, await api('shop/order.php', data))
  } catch (err) {
    document.getElementById('checkoutMessage').textContent = err.message;
    if (err.status === CART_CHANGED_STATUS) await showCurrentCart();
    if (err.expired) askLoginAgain(err.email, checkoutAfterRelogin)
  } finally {
    button.disabled = false
  }
});

// Wieder angemeldet (askLoginAgain): Adresse steht noch, Total kommt aus dem Konto-Warenkorb
function checkoutAfterRelogin() {
  showCheckoutTotal();
  document.getElementById('checkoutMessage').textContent = 'Du bist wieder angemeldet. Prüfe das Total und tippe nochmals auf «Zahlungspflichtig bestellen».'
}

// WARENKORB GEÄNDERT (z. B. in einem anderen Fenster bestellt oder angemeldet): Der Server bestellt nur,
// was hier angezeigt wird. Sonst den aktuellen Stand holen und das neue Total zeigen.
async function showCurrentCart() {
  try {
    await restoreSession()
  } catch {}
  showCheckoutTotal()
}

function showCheckoutTotal() {
  document.getElementById('checkoutTotal').textContent = 'Gesamt: ' + money(cartTotal())
}

// MEINE BESTELLUNGEN: Liste aus orders.php
async function openOrders() {
  const list = document.getElementById('ordersList');
  list.textContent = 'Wird geladen …';
  document.getElementById('orders').showModal();
  try {
    const { orders } = await api('shop/orders.php');
    list.innerHTML = orders.length ? orders.map(o => `<div class="order">
      <div class="order-head"><strong>Nr. ${o.order_id}</strong><span>${dateTime(o.ordered_at)}</span></div>
      ${o.items.map(i => `<div class="order-line"><span>${i.quantity} × ${esc(i.product_name)}</span><span>${money(i.unit_price * i.quantity)}</span></div>`).join('')}
      <div class="order-line"><strong>Gesamt</strong><strong>${money(o.total)}</strong></div>
      <small>${esc(o.payment_method)}</small>
      </div>`).join('') : 'Du hast noch keine Bestellungen.'
  } catch (err) {
    list.textContent = err.message
  }
}
// ERNÄHRUNGSPLAN: Krankheiten als Kacheln (Mehrfachauswahl), Plan von diet_plan.php holen und anzeigen.
const stepIcons = {
  Futter: svg('<path d="M4 11h16a8 8 0 0 1-16 0zM8 7c0-1.5 1-2 1-3M12 7c0-1.5 1-2 1-3M16 7c0-1.5 1-2 1-3"/>'),
  Tagesablauf: svg('<circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/>'),
  Leckerlis: svg('<path d="M7 9a2.5 2.5 0 1 1 3-3l4 4a2.5 2.5 0 1 1 3 3 2.5 2.5 0 1 1-3 3l-4-4a2.5 2.5 0 1 1-3-3z"/>'),
  Vermeiden: svg('<circle cx="12" cy="12" r="8"/><path d="M6.5 6.5l11 11"/>'),
  Kontrolle: svg('<path d="M9 4h6v3H9zM7 5.5H5.5V20h13V5.5H17M9 13l2 2 4-4"/>'),
  Wichtig: ICON_ALERT
};
let shownPlan = null; // {condition_ids, animal, pet_name} des angezeigten Plans

const CONDITIONS_FAILED = 'Die Krankheiten konnten gerade nicht geladen werden. Tippe auf «Plan anzeigen», um es nochmals zu versuchen.';
async function loadConditions() {
  const box = document.getElementById('planConditions');
  try {
    const { conditions } = await api('ernaehrungsplan/diet_plan.php');
    box.innerHTML = conditions.map(c => `<label class="choice">
      <input name="planCondition" type="checkbox" value="${c.condition_id}">
      <span><strong>${esc(c.name)}</strong><small>${esc(c.goal)}</small><em class="choice-check">${ICON_CHECK} gewählt</em></span>
      </label>`).join('')
  } catch {
    box.innerHTML = '<p class="demo">' + esc(CONDITIONS_FAILED) + '</p>'
  }
}

document.getElementById('planForm').addEventListener('submit', async e => {
  e.preventDefault();
  const animal = document.querySelector('input[name="planAnimal"]:checked')?.value || '';
  const ids = [...document.querySelectorAll('input[name="planCondition"]:checked')].map(c => +c.value);
  const message = document.getElementById('planMessage');
  if (!document.querySelector('input[name="planCondition"]')) {
    // Liste kam beim Laden der Seite nicht: jetzt nochmals holen
    message.textContent = 'Krankheiten werden geladen …';
    await loadConditions();
    message.textContent = document.querySelector('input[name="planCondition"]') ? 'Bitte mindestens eine Krankheit auswählen.' : CONDITIONS_FAILED;
    return
  }
  if (!ids.length) {
    message.textContent = 'Bitte mindestens eine Krankheit auswählen.';
    return document.getElementById('planConditions').scrollIntoView({ behavior: 'smooth', block: 'center' })
  }
  const button = document.getElementById('planSubmit');
  button.disabled = true;
  await showPlan(ids, animal, document.getElementById('planPet').value.trim());
  button.disabled = false
});

// Zeilen mit gleicher Überschrift (z. B. zweimal "Wichtig") in einer Karte zeigen
function stepCards(steps) {
  const groups = new Map(); // Überschrift → Texte, in der Reihenfolge des ersten Auftretens
  steps.forEach(s => groups.has(s.label) ? groups.get(s.label).push(s.text) : groups.set(s.label, [s.text]));
  return [...groups].map(([label, texts]) => `<div class="plan-step${label === 'Wichtig' ? ' important' : ''}">
    <span class="step-icon">${stepIcons[label] || ICON_CHECK}</span>
    <div><strong>${esc(label)}</strong>${texts.map(t => `<p>${esc(t)}</p>`).join('')}</div>
    </div>`).join('')
}

// ALLE PASSENDEN PRODUKTE eines Plans, jedes nur einmal, mit den Krankheiten, zu denen es passt
function planProducts(conditions) {
  const fits = new Map(); // product_id → Namen der Krankheiten
  conditions.forEach(c => c.product_ids.forEach(id => {
    if (!fits.has(id)) fits.set(id, []);
    fits.get(id).push(c.name)
  }));
  return [...fits].filter(([id]) => productById.has(id)).map(([id, names]) => ({ product: productById.get(id), fits: names }))
}

function planHeadHtml(plan, pet, several) {
  const title = plan.conditions.map(c => esc(c.name)).join(' + ');
  return `<div class="plan-head">
      <div class="plan-head-text">
      <p class="plan-kicker">Ernährungsplan für ${plan.animal === 'Hund' ? 'Hunde' : 'Katzen'}${several ? ', ' + plan.conditions.length + ' Krankheiten' : ''}</p>
      <h3>${pet ? 'Für ' + esc(pet) + ': ' : ''}${title}</h3>
      ${several ? '' : `<p><strong>Ziel:</strong> ${esc(plan.conditions[0].goal)}</p>`}
      </div>
      <div class="plan-actions">
      <button class="btn solid" type="button" id="planSave" onclick="savePlan()"></button>
      <button class="btn" type="button" onclick="window.print()">Drucken</button>
      </div>
      </div>`
}

// Mehrere Krankheiten: Warnung, Kombinations-Hinweise und Sprungmarken zu den Teilplänen
function planCombinedHtml(plan) {
  return `<div class="plan-combined">
        <strong>${ICON_ALERT} Mehrere Krankheiten gleichzeitig</strong>
        <p>Die einzelnen Pläne können sich widersprechen. Futter nicht selbst kombinieren und nicht mehrere Diätfutter mischen. Welche Diät Vorrang hat, legt die Tierarztpraxis fest.</p>
        ${plan.notes.map(n => `<p><b>${n.names.map(esc).join(' + ')}:</b> ${esc(n.note)}</p>`).join('')}
        </div>
        <nav class="plan-jump">${plan.conditions.map(c => `<a href="#plan-c${c.condition_id}">${esc(c.name)}</a>`).join('')}</nav>`
}

function planPartsHtml(plan, several) {
  return plan.conditions.map(c => `<section class="plan-part" id="plan-c${c.condition_id}">
        ${several ? `<h3 class="plan-part-title">${esc(c.name)}</h3><p class="plan-goal"><strong>Ziel:</strong> ${esc(c.goal)}</p>` : ''}
        <div class="plan-steps">${stepCards(c.steps)}</div>
        </section>`).join('')
}

function planProductsHtml(plan, several) {
  const cards = planProducts(plan.conditions).map(({ product, fits }) => several
    ? `<div class="plan-product">${productCard(product, 'Passt zu: ' + fits.map(esc).join(', '))}</div>`
    : productCard(product)).join('');
  return `<h3 class="plan-products-title">Empfohlene Produkte für ${plan.animal === 'Hund' ? 'deinen Hund' : 'deine Katze'}</h3>
      <div class="grid">${cards || '<div class="empty">Für diese Auswahl gibt es noch kein passendes Produkt.</div>'}</div>`
}

async function showPlan(ids, animal, pet) {
  const result = document.getElementById('planResult');
  const message = document.getElementById('planMessage');
  message.textContent = '';
  try {
    const { plan } = await api('ernaehrungsplan/diet_plan.php?condition_ids=' + encodeURIComponent(ids.join(',')) + '&animal=' + encodeURIComponent(animal));
    shownPlan = { condition_ids: plan.conditions.map(c => c.condition_id), animal: plan.animal, pet_name: pet };
    const several = plan.conditions.length > 1;
    result.innerHTML = planHeadHtml(plan, pet, several)
      + (several ? planCombinedHtml(plan) : '')
      + planPartsHtml(plan, several)
      + planProductsHtml(plan, several)
      + '<p class="plan-warning"><strong>Tierarztpraxis kontaktieren:</strong> Die Produkte sind Beispiele aus unserem Sortiment. Welche Diät, welche Menge und wie lange, legst du gemeinsam mit deiner Tierarztpraxis fest.</p>';
    result.hidden = false;
    updatePlanSave();
    result.scrollIntoView({ behavior: 'smooth', block: 'start' })
  } catch (err) {
    message.textContent = err.message
  }
}

// Speichern-Knopf: eingeloggt speichern, sonst zuerst einloggen und danach gleich speichern.
function updatePlanSave() {
  const button = document.getElementById('planSave');
  if (button) button.textContent = currentUser ? 'Plan speichern' : 'Anmelden und Plan speichern';
}

async function savePlan() {
  if (!currentUser) {
    return openLoginThen(savePlan)
  }
  const button = document.getElementById('planSave');
  if (button) button.disabled = true; // Doppelklick speichert sonst zweimal
  try {
    await api('ernaehrungsplan/saved_plans.php', { action: 'save', ...shownPlan });
    toast('Plan gespeichert – zu finden im Konto-Menü unter «Meine Ernährungspläne»')
  } catch (err) {
    if (err.expired) askLoginAgain(err.email, savePlan);
    else toast(err.message)
  } finally {
    if (button) button.disabled = false
  }
}

// MEINE PLÄNE: gespeicherte Pläne des Kunden (saved_plans.php)
async function openPlans(data) {
  const list = document.getElementById('plansList');
  if (!data) {
    list.textContent = 'Wird geladen …';
    document.getElementById('plans').showModal()
  }
  try {
    const { plans } = await api('ernaehrungsplan/saved_plans.php', data);
    list.innerHTML = plans.length ? plans.map(p => `<div class="order saved-plan">
      <div><strong>${p.pet_name ? esc(p.pet_name) + ': ' : ''}${p.conditions.map(c => esc(c.name)).join(' + ')}</strong><br>
      <small>${esc(p.animal)}, gespeichert am ${dateOnly(p.created_at)}</small></div>
      <div class="dialog-buttons">
      <button class="btn solid" onclick="openSavedPlan(this.dataset.ids, this.dataset.animal, this.dataset.pet)" data-ids="${p.conditions.map(c => c.condition_id).join(',')}" data-animal="${esc(p.animal)}" data-pet="${esc(p.pet_name)}">Anzeigen</button>
      <button class="btn" onclick="openPlans({ action: 'delete', plan_id: ${p.plan_id} })">Löschen</button>
      </div>
      </div>`).join('') : 'Du hast noch keine Pläne gespeichert. Erstelle einen Plan und klicke auf «Plan speichern».'
  } catch (err) {
    list.textContent = err.message
  }
}

function openSavedPlan(idList, animal, pet) {
  const ids = idList.split(',').map(Number);
  document.getElementById('plans').close();
  document.querySelectorAll('input[name="planAnimal"]').forEach(r => r.checked = r.value === animal);
  document.querySelectorAll('input[name="planCondition"]').forEach(c => c.checked = ids.includes(+c.value));
  document.getElementById('planPet').value = pet || '';
  showPlan(ids, animal, pet || '')
}

// SUPPORT: häufige Fragen (faq.php), Anfrage-Formular und "Meine Anfragen" (tickets.php)

async function loadFaq() {
  const list = document.getElementById('faqList');
  try {
    const { faq } = await api('support/faq.php');
    list.innerHTML = faq.map(f => `<details class="faq"><summary>${esc(f.question)}</summary><p>${esc(f.answer)}</p></details>`).join('')
      || '<p class="demo">Noch keine Fragen erfasst.</p>'
  } catch (err) {
    list.innerHTML = '<p class="demo">Die häufigen Fragen konnten nicht geladen werden. Du kannst uns trotzdem eine Anfrage schicken oder an aiyana.leemann@tierfutter-shop.ch schreiben.</p>'
  }
}

// Formular an Gast / eingeloggten User anpassen: eingeloggt sind Name und E-Mail fest (aus dem Konto),
// dazu kann man eine eigene Bestellung auswählen.
async function fillSupportForm() {
  const name = document.getElementById('spName');
  const email = document.getElementById('spEmail');
  const orderLabel = document.getElementById('spOrderLabel');
  name.disabled = email.disabled = !!currentUser;
  name.value = currentUser ? currentUser.name : '';
  email.value = currentUser ? currentUser.email || '' : '';
  document.getElementById('supportNote').textContent = currentUser
    ? 'Du bist angemeldet. Unsere Antwort findest du im Konto-Menü unter «Meine Support-Anfragen».'
    : 'Als Gast antworten wir dir per E-Mail. Mit Konto findest du unsere Antworten im Konto-Menü unter «Meine Support-Anfragen».';
  orderLabel.hidden = true;
  if (!currentUser) return;
  try {
    const { orders } = await api('shop/orders.php');
    document.getElementById('spOrder').innerHTML = '<option value="">Keine</option>' + orders.map(o => `<option value="${o.order_id}">Nr. ${o.order_id} vom ${dateOnly(o.ordered_at)}, ${money(o.total)}</option>`).join('');
    orderLabel.hidden = !orders.length
  } catch {}
}

document.getElementById('supportForm').addEventListener('submit', async e => {
  e.preventDefault();
  const button = document.getElementById('supportSubmit');
  const message = document.getElementById('supportMessage');
  button.disabled = true;
  message.textContent = '';
  try {
    const res = await api('support/tickets.php', {
      action: 'create',
      name: fieldValue('spName'),
      email: fieldValue('spEmail'),
      category: fieldValue('spCategory'),
      order_id: fieldValue('spOrder'),
      subject: fieldValue('spSubject'),
      message: fieldValue('spMessage'),
      website: fieldValue('spWebsite'),
      account: !!currentUser
    });
    ['spCategory', 'spOrder', 'spSubject', 'spMessage'].forEach(id => document.getElementById(id).value = '');
    message.textContent = 'Danke! Deine Anfrage Nr. ' + res.ticket_id + ' ist eingegangen. ' + (currentUser ? 'Unsere Antwort findest du im Konto-Menü unter «Meine Support-Anfragen».' : 'Wir antworten dir per E-Mail.')
  } catch (err) {
    message.textContent = err.message;
    if (err.expired) askLoginAgain(err.email, () => message.textContent = 'Du bist wieder angemeldet. Tippe nochmals auf «Anfrage senden».')
  } finally {
    button.disabled = false
  }
});

// MEINE ANFRAGEN: Verlauf jeder Anfrage, darunter ein Feld für eine weitere Nachricht.
async function openTickets(data) {
  const list = document.getElementById('ticketsList');
  if (!data) {
    list.textContent = 'Wird geladen …';
    const dialog = document.getElementById('tickets');
    if (!dialog.open) dialog.showModal()
  }
  try {
    const { tickets } = await api('support/tickets.php', data);
    list.innerHTML = tickets.length ? tickets.map((t, i) => `<details class="order ticket${t.unread ? ' unread' : ''}"${i === 0 || t.unread ? ' open' : ''}>
      <summary class="order-head"><strong>Nr. ${t.ticket_id}: ${esc(t.subject)}</strong>${t.unread ? '<span class="new-tag">Neue Antwort</span>' : ''}<span class="status status-${esc(t.status.replace(' ', '-'))}">${esc(t.status)}</span></summary>
      <small>${esc(t.category)}${t.order_id ? ', Bestellung Nr. ' + t.order_id : ''}, gestellt am ${dateTime(t.created_at)}</small>
      ${t.messages.map(m => `<div class="msg msg-${esc(m.sender)}"><small>${m.sender === 'support' ? 'Support' : 'Du'}, ${dateTime(m.created_at)}</small><p>${esc(m.message)}</p></div>`).join('')}
      <form class="ticket-reply" data-ticket="${t.ticket_id}">
      <label>Weitere Nachricht<textarea maxlength="2000" required rows="3"></textarea></label>
      <button class="btn solid" type="submit">Nachricht senden</button>
      </form>
      </details>`).join('') : 'Du hast noch keine Support-Anfragen. Stelle eine Frage im Bereich «Support» weiter unten auf der Seite.';
    if (tickets.some(t => t.unread)) markTicketsRead()
  } catch (err) {
    if (data) throw err;
    list.textContent = err.message
  }
}

// Die Antworten sind jetzt sichtbar → als gelesen speichern, Zahl im Header weg.
async function markTicketsRead() {
  try {
    setUnread((await api('support/tickets.php', { action: 'read' })).unread)
  } catch {}
}

document.getElementById('ticketsList').addEventListener('submit', async e => {
  e.preventDefault();
  const form = e.target;
  const button = form.querySelector('button');
  button.disabled = true;
  try {
    await openTickets({ action: 'reply', ticket_id: +form.dataset.ticket, message: form.querySelector('textarea').value });
    toast('Nachricht gesendet')
  } catch (err) {
    toast(err.message);
    button.disabled = false;
    if (err.expired) askLoginAgain(err.email); // Nachricht bleibt im Feld, danach nochmals senden
    if (err.status === NOT_FOUND_STATUS) openTickets() // Anfrage inzwischen gelöscht: aktuelle Liste zeigen
  }
});

document.querySelectorAll('dialog').forEach(d => d.addEventListener('click', e => {
  if (e.target === d) {
    const r = d.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) d.close()
  }
}));
// START: Produkte laden, dann prüfen, ob noch eine Session besteht.
async function loadProducts() {
  try {
    products = (await api('shop/products.php')).products;
    productById = new Map(products.map(p => [p.product_id, p]));
    // Gast-Warenkorb: Produkte entfernen, die es nicht mehr gibt.
    Object.keys(basket).forEach(id => productById.has(+id) || delete basket[id]);
    render();
    productStructuredData();
    updateCategoryCounts()
  } catch (err) {
    document.getElementById('resultCount').textContent = '';
    shownCards = null; // die Fehlermeldung ersetzt die Karten
    document.getElementById('products').innerHTML = '<div class="empty">Die Produkte konnten nicht geladen werden.<br>' + esc(err.message) + '</div>'
  }
  save()
}
save();
reveal(document.querySelectorAll('.perks, .plan, .finder, #sortiment > .section-head, .support, .foot'));
loadConditions();
loadFaq();
openResetFromLink();
fillSupportForm();
// Besteht auf dem Server eine Anmeldung? Dann Konto und Warenkorb anzeigen.
// request: schon gestartete Session-Abfrage (beim Seitenstart) oder eine neue.
async function restoreSession(request = api('konto/session.php')) {
  const res = await request;
  if (res.user) await loggedIn(res.user, false)
}

// TEMPO: Session gleich mitfragen statt erst nach den Produkten (spart eine Server-Runde);
// angemeldet wird erst, wenn die Produkte da sind (der Warenkorb braucht sie).
const sessionRequest = api('konto/session.php');
sessionRequest.catch(() => {}); // Fehler behandelt die Kette unten, keine Meldung "unbehandelt"
loadProducts().then(() => restoreSession(sessionRequest)).catch(() => {
  // z. B. User in der Datenbank gelöscht: wieder als Gast anzeigen.
  currentUser = null;
  showUser()
});
