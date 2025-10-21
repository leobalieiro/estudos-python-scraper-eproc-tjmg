# Scraper EPROC TJMG

Este projeto realiza a consulta pública de processos no portal do **TJMG** e gera arquivos JSON com informações de usuários e processos.

Os resultados são salvos em:

* `usuarios.json` → informações das partes pesquisadas
* `processos.json` → detalhes completos dos processos

---

## Pré-requisitos

* Docker
* Docker Compose

---

## Como rodar

1. Clone este repositório:

```bash
git clone <URL_DO_REPOSITORIO>
cd <NOME_DO_REPOSITORIO>
```

2. Construa a imagem Docker:

```bash
docker-compose build
```

3. Execute o scraper:

```bash
docker-compose up
```

> O scraper fará as consultas e gerará os arquivos `usuarios.json` e `processos.json` na raiz do projeto.

---

## Observações

* O scraper utiliza `requests` e `BeautifulSoup` para buscar os dados.
* É recomendado **não consultar muitos nomes em sequência** para evitar bloqueio do servidor.
* Você pode alterar os nomes a serem pesquisados no arquivo `scraper.py` na lista `NAMES_TO_SEARCH`.

---

## Saída esperada

Após a execução, você terá algo como:

```json
# usuarios.json
[
  {
    "name": "ADILSON DA SILVA",
    "link": "https://eproc-consulta-publica-1g.tjmg.jus.br/eproc/...",
    "documento": "123456"
  }
]
```

```json
# processos.json
[
  {
    "numero_do_processo": "0000000-00.0000.0.00.0000",
    "data_de_autuacao": "21/10/2025",
    "situacao": "Em andamento",
    "orgao_julgador": "JFA 1ªUJC 1ºJD",
    "magistrado": "Juiz X",
    "classe_de_acao": "Processo Cível",
    "assuntos": [ ... ],
    "partes_e_representantes": [ ... ],
    "informacoes_adicionais": [ ... ],
    "eventos": [ ... ]
  }
]
```

---

## Contato

Em caso de dúvidas, abra uma issue no repositório ou entre em contato com o responsável pelo projeto.
