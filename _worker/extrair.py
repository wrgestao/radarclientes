# Lê o comprovante do CNPJ (PDF, fora do repo). Sem --secrets não mostra o endereço.
# Uso: python3 extrair.py ~/Downloads/download.pdf [--secrets | npx wrangler secret bulk]
import re,subprocess,sys,json
CNPJ='43.110.743/0001-27'
t=subprocess.run(['pdftotext','-layout',sys.argv[1],'-'],capture_output=True,text=True,check=True).stdout
L=[l.rstrip() for l in t.splitlines() if l.strip()]
def cols(*labels):
    i=next(i for i,l in enumerate(L) if all(x in l for x in labels))
    h,v=L[i],L[i+1]; pos=[h.index(x) for x in labels]
    out=['']*len(labels)
    for m in re.finditer(r'\S+(?: \S+)*',v):
        k=max([j for j,p in enumerate(pos) if p<=m.start()+4] or [0]); out[k]=(out[k]+' '+m.group()).strip()
    return out
assert CNPJ in t,'CNPJ diferente'
razao=re.split(r' {2,}',L[next(i for i,l in enumerate(L) if 'NOME EMPRESARIAL' in l)+1].strip())[0]
log,num,comp=cols('LOGRADOURO','NÚMERO','COMPLEMENTO')
cep,bairro,mun,uf=cols('CEP','BAIRRO','MUNIC','UF')
comp='' if set(comp)<=set('*') else comp
end=', '.join(x for x in [log,num,comp,bairro,mun+'/'+uf,'CEP '+cep] if x)
sit=cols('SITUAÇÃO CADASTRAL')[0].split()[0]
assert razao and log and num and bairro and mun and re.fullmatch(r'[A-Z]{2}',uf) and re.fullmatch(r'\d{2}\.\d{3}-\d{3}',cep),'campos incompletos'
if '--secrets' in sys.argv:
    if sys.stdout.isatty(): sys.exit('use com pipe: a saída contém o endereço')
    print(json.dumps({'FORNECEDOR_RAZAO':razao,'FORNECEDOR_ENDERECO':end}))
else:
    print('cnpj ok | campos de endereço ok |',uf,'| situação:',sit)
    print('razão social:',re.sub(r'\d{6,}','[dígitos ocultos]',razao))
