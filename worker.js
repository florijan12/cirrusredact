/**
 * Cirrus Redact — Worker za spletno stran.
 * - Static Assets: celotna spletna stran (mapa website/)
 * - POST /api/subscribe: prijava na e-novice → shranjevanje v D1
 * - GET  /CirrusRedact.rar: prenos builda iz R2 (pretočno)
 * - GET  /CirrusRedact-windows.zip: prejšnji ZIP build (združljivost)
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

    if (url.pathname === '/CirrusRedact.rar') {
      return serveDownload(request, env, 'CirrusRedact.rar');
    }

    if (url.pathname === '/CirrusRedact-windows.zip') {
      return serveDownload(request, env, 'CirrusRedact-windows.zip');
    }

    return withSecurityHeaders(env.ASSETS.fetch(request));
  },
};

// Baseline security headers applied to static asset / HTML responses.
// Inline <style>/<script> are used by the site, so style-src/script-src allow
// 'unsafe-inline'; the meaningful hardening is object-src, base-uri,
// frame-ancestors, form-action and the transport/clickjacking/MIME headers.
const SECURITY_HEADERS = {
  'content-security-policy':
    "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; " +
    "img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; " +
    "base-uri 'self'; frame-ancestors 'none'; form-action 'self'",
  'x-content-type-options': 'nosniff',
  'referrer-policy': 'strict-origin-when-cross-origin',
  'permissions-policy': 'camera=(), microphone=(), geolocation=()',
  'x-frame-options': 'DENY',
};

async function withSecurityHeaders(responsePromise) {
  const response = await responsePromise;
  const headers = new Headers(response.headers);
  for (const [k, v] of Object.entries(SECURITY_HEADERS)) {
    if (!headers.has(k)) headers.set(k, v);
  }
  return new Response(response.body, {
    status: response.status,
    statusText: response.statusText,
    headers,
  });
}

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

async function serveDownload(request, env, key) {
  if (request.method !== 'GET' && request.method !== 'HEAD') {
    return new Response('Metoda ni dovoljena.', { status: 405, headers: { Allow: 'GET, HEAD' } });
  }
  const rangeHeaders = request.headers.has('If-Range') ? undefined : request.headers;
  let object;
  try {
    object = await env.DOWNLOADS.get(key, { onlyIf: request.headers, range: rangeHeaders });
  } catch (error) {
    if (error instanceof Error && error.message.endsWith('(10039)')) {
      const head = await env.DOWNLOADS.head(key);
      if (!head) return new Response('Datoteka še ni naložena.', { status: 404 });
      return new Response('Range Not Satisfiable', {
        status: 416,
        headers: { 'Content-Range': `bytes */${head.size}` },
      });
    }
    throw error;
  }
  if (!object) {
    return new Response('Datoteka še ni naložena.', { status: 404 });
  }
  const headers = new Headers();
  object.writeHttpMetadata(headers);
  headers.set('etag', object.httpEtag);
  headers.set('accept-ranges', 'bytes');
  headers.set('cache-control', 'no-cache');
  headers.set('content-disposition', `attachment; filename="${key}"`);
  if (!('body' in object)) {
    return new Response(null, { status: 304, headers });
  }
  headers.set('content-length', String(object.size));
  const range = object.range;
  if (
    request.headers.has('range') && range && 'offset' in range &&
    typeof range.offset === 'number' && typeof range.length === 'number' &&
    range.length > 0 && range.length < object.size
  ) {
    const end = range.offset + range.length - 1;
    headers.set('content-range', `bytes ${range.offset}-${end}/${object.size}`);
    headers.set('content-length', String(range.length));
    return new Response(request.method === 'HEAD' ? null : object.body, { status: 206, headers });
  }
  return new Response(request.method === 'HEAD' ? null : object.body, { headers });
}
