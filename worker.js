/**
 * Cirrus Redact — Worker za spletno stran.
 * - Static Assets: celotna spletna stran (mapa website/)
 * - POST /api/subscribe: prijava na e-novice → shranjevanje v D1
 * - GET  /CirrusRedact-windows.zip: prenos builda iz R2 (pretočno)
 */

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (url.pathname === '/api/subscribe') {
      if (request.method !== 'POST') {
        return jsonResponse({ error: 'Metoda ni dovoljena.' }, 405);
      }
      return handleSubscribe(request, env);
    }

    if (url.pathname === '/CirrusRedact-windows.zip') {
      return serveDownload(request, env);
    }

    return env.ASSETS.fetch(request);
  },
};

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8' },
  });
}

async function handleSubscribe(request, env) {
  let body;
  try {
    body = await request.json();
  } catch {
    return jsonResponse({ error: 'Neveljavna zahteva.' }, 400);
  }

  // Honeypot: polje "website" mora ostati prazno (polnijo ga samo bot-i).
  if (body.website) {
    return jsonResponse({ ok: true });
  }

  const email = String(body.email || '').trim().toLowerCase();
  const consent = body.consent === true;

  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || email.length > 254) {
    return jsonResponse({ error: 'Vnesite veljaven e-poštni naslov.' }, 400);
  }
  if (!consent) {
    return jsonResponse({ error: 'Za prijavo je potrebno soglasje za prejemanje obvestil.' }, 400);
  }

  try {
    await env.DB.prepare(
      'INSERT INTO signups (email, consent_given) VALUES (?, 1)'
    ).bind(email).run();
  } catch (e) {
    if (String(e && e.message).includes('UNIQUE')) {
      return jsonResponse({ ok: true, message: 'Ta e-poštni naslov je že prijavljen. Hvala!' });
    }
    throw e;
  }

  return jsonResponse({ ok: true, message: 'Prijava je uspela. Hvala! Obvestili vas bomo o novostih.' });
}

async function serveDownload(request, env) {
  const object = await env.DOWNLOADS.get('CirrusRedact-windows.zip');
  if (!object) {
    return new Response('Datoteka še ni naložena.', { status: 404 });
  }
  const headers = new Headers();
  object.writeHttpMetadata(headers);
  headers.set('content-length', String(object.size));
  headers.set('content-disposition', 'attachment; filename="CirrusRedact-windows.zip"');
  headers.set('etag', object.httpEtag);
  // Podpora za nadaljevanje prenosa (Range) pride iz R2 samodejno pri get() z range glavo;
  // za enostavnost strežemo celoten objekt.
  return new Response(object.body, { headers });
}
