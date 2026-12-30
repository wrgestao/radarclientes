# Etapa de compra (Radar)
Publicar somente com validação da Ruby e autorização do Wagner, nesta ordem (no Mac, dentro de `_worker/`):
1. `npx wrangler deploy` (cria comprar.wrgestao.com; responde 503 sem os secrets)
2. `python3 extrair.py ~/Downloads/download.pdf --secrets | npx wrangler secret bulk`
3. Conferir a página; só então fazer merge das branches do site e do Radar.

Rollback: reverter o merge e `npx wrangler delete`. Teste: `node test.mjs` (dados fictícios).
