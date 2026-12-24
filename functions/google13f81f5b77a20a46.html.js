// Google Search Console verification. Served from a Function because Cloudflare Pages redirects *.html to the extensionless URL.
export const onRequest = () => new Response('google-site-verification: google13f81f5b77a20a46.html', { headers: { 'content-type': 'text/html; charset=utf-8' } });
