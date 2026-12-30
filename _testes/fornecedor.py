# Insere a identificação do fornecedor acima do botão de compra. PUBLICA o endereço ao fazer push.
# Uso: python3 _testes/fornecedor.py /caminho/fora/do/repo/fornecedor.txt
#      linha 1 = razão social do cartão CNPJ; linha 2 = endereço cadastral completo
import html, pathlib, sys
f = pathlib.Path(sys.argv[1]).resolve(); raiz = pathlib.Path(__file__).resolve().parent.parent
if raiz in f.parents: sys.exit('o arquivo de dados deve ficar fora do repositório')
razao, endereco = [html.escape(x.strip()) for x in f.read_text(encoding='utf-8').splitlines() if x.strip()][:2]
p = raiz / 'index.html'; s = p.read_text(encoding='utf-8')
alvo = '<a class="button primary" id="checkout-cta"'
if 'id="fornecedor"' in s or s.count(alvo) != 1: sys.exit('bloco já existe ou botão não encontrado')
bloco = f'<p class="fine" id="fornecedor">Fornecedor: {razao}, CNPJ 43.110.743/0001-27. Endereço: {endereco}. Contato: contato@wrgestao.com.</p>\n  '
p.write_text(s.replace(alvo, bloco + alvo), encoding='utf-8'); print('bloco inserido')
