// Etapa de compra do RadarClientes PRO. Identificação do fornecedor vem de secrets do Worker (nunca do repositório).
const CHECKOUT = 'https://pay.kiwify.com.br/4JQ9X0G';
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const HEAD = {
  'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow',
  'referrer-policy': 'strict-origin-when-cross-origin', 'x-content-type-options': 'nosniff', 'x-frame-options': 'DENY',
  'content-security-policy': "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
};
const page = body => `<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>Confirmar compra | RadarClientes PRO</title>
<style>body{margin:0;padding:1.25rem;background:#f5f8fa;color:#0f172a;font:1rem/1.6 system-ui,sans-serif;overflow-wrap:anywhere}main{max-width:36rem;margin:auto}h1{line-height:1.2;font-size:1.6rem}h2{font-size:1.1rem}section{background:#fff;border:1px solid #cbd5e1;border-radius:12px;padding:1rem;margin:1rem 0}a{color:#1d4ed8}.cta{display:flex;justify-content:center;align-items:center;min-height:48px;border-radius:12px;background:#176837;color:#fff;font-weight:700;text-decoration:none}a:focus-visible{outline:3px solid #2563eb;outline-offset:3px}</style></head>
<body><main>${body}</main></body></html>`;
export default {
  async fetch(req, env) {
    if (req.method !== 'GET' && req.method !== 'HEAD') return new Response(null, { status: 405, headers: { allow: 'GET, HEAD' } });
    if (new URL(req.url).pathname !== '/') return new Response(null, { status: 404 });
    const razao = env.FORNECEDOR_RAZAO, endereco = env.FORNECEDOR_ENDERECO;
    if (!razao || !endereco) return new Response(page('<h1>Compra temporariamente indisponível</h1><p>Escreva para <a href="mailto:contato@wrgestao.com">contato@wrgestao.com</a>.</p>'), { status: 503, headers: HEAD });
    return new Response(page(`<h1>Confira antes de pagar</h1>
<section><h2>Sua compra</h2><p><strong>RadarClientes PRO: R$ 97,00</strong>, pagamento único.</p><ul>
<li>Licença individual, sem expiração da versão adquirida; sem atualizações vitalícias.</li>
<li>Arquivo ZIP na área de membros da Kiwify; código de ativação emitido pela WR em até 1 dia útil após a confirmação do pagamento.</li>
<li>30 dias de suporte a partir da compra.</li>
<li>Desistência em até 7 dias, com reembolso.</li></ul>
<p><a href="https://wrgestao.com/termos#radar">Termos</a> · <a href="https://wrgestao.com/privacidade/">Privacidade</a></p></section>
<section><h2>Fornecedor</h2><p>${esc(razao)}<br>WR Gestão Tech · CNPJ 43.110.743/0001-27<br>${esc(endereco)}<br><a href="mailto:contato@wrgestao.com">contato@wrgestao.com</a></p></section>
<p><a class="cta" href="${CHECKOUT}">Ir para o pagamento na Kiwify</a></p>
<p><a href="https://wrgestao.com/radarclientes/">Voltar</a></p>`), { headers: HEAD });
  }
};
