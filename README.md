# Escolha de músicas

Site do grupo de música da igreja. Ele serve para montar as músicas de cada culto, ver as cifras, trocar o tom e abrir tudo em tela cheia no tablet. Só entra quem sabe o código do grupo.

Ele roda na Cloudflare, como um Worker com arquivos estáticos. Usa D1 para guardar as escolhas e as edições, e KV para guardar os PDFs enviados pelo site. Cada push na branch `main` publica o site de novo pelo Workers Builds.

## Onde fica cada coisa

| Caminho | O que é |
| --- | --- |
| `public/index.html` | O app inteiro |
| `public/cf.js` | Liga o app às rotas `/api` do Worker |
| `public/songs.json` | As 103 músicas de base |
| `public/history.json` | O histórico da planilha antiga |
| `public/pdfs/` | As cifras das músicas de base, uma página cada |
| `public/seed.json` | As escolhas trazidas do app antigo, gravadas no primeiro acesso |
| `src/worker.js` | A entrada com código, a API (`/api/col`, `/api/doc`, `/api/blob`) e os PDFs enviados (`/_blob/<id>`) |

## Código de entrada

O código fica no painel da Cloudflare:

1. Abra Workers & Pages › escolha-musicas › Settings › Variables and Secrets.
2. Crie um segredo do tipo Secret com o nome `CODIGO`.

Se você trocar o código, todo mundo precisa entrar de novo.

## Rodar no computador

```
npm install
echo CODIGO=teste > .dev.vars
npx wrangler dev
```
