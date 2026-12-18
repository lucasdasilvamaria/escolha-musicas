# Hinário Novo Cântico → PDFs de uma página

1. Em `hnc.pdf`, separe as duas colunas de cada página com `pdftotext -layout` (veja o começo do `parse.py`) e grave o resultado em `all.txt`.
2. Rode `python3 parse.py`. Ele acha o cabeçalho de cada hino (número, título, tom e compasso) e grava tudo em `hy.json`.
3. Rode `python3 gen.py`. Ele gera um PDF por hino em `out/` e grava `meta.json`. As cifras saem em vermelho e "D-" vira "Dm". O tamanho da fonte se ajusta para caber numa página, em uma ou duas colunas.
