import requests
import json
import time
from bs4 import BeautifulSoup

BASE_URL = "https://eproc-consulta-publica-1g.tjmg.jus.br/eproc/"
CONSULTA_URL = BASE_URL + "externo_controlador.php?acao=processo_consulta_publica"

NAMES_TO_SEARCH = [
    "ADILSON DA SILVA",
    "JOÂO DA SILVA MORAES",
    "RICARDO DE JESUS",
    "SERGIO FIRMINO DA SILVA",
    "HELENA FARIAS DE LIMA",
    "PAULO SALIM MALUF",
    "PEDRO DE SÁ",
]

session = requests.Session()
session.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})

usuarios = []
processos = []

for name in NAMES_TO_SEARCH:
    print(f"Consultando: {name}")

    resp = session.post(CONSULTA_URL, data={
        "hdnInfraTipoPagina": "1",
        "txtNumProcesso": "",
        "txtNumChave": "",
        "txtNumChaveDocumento": "",
        "txtStrParte": name,
        "chkFonetica": "S",
        "txtStrOAB": "",
        "rdoTipo": "CPF",
        "txtCpfCnpj": "",
        "hdnInfraSelecoes": "Infra"
    })
    soup = BeautifulSoup(resp.text, "html.parser")

    table = soup.find("table", {"class": "infraTable"})
    if not table:
        print(f"Nenhum resultado para {name}")
        continue

    tbody = table.find("tbody") or table
    for tr in tbody.find_all("tr"):
        tds = tr.find_all("td")
        if not tds:
            continue

        a_tag = tds[0].find("a")
        if a_tag:
            usuario_nome = a_tag.text.strip()
            usuario_href = BASE_URL + a_tag.get("href")
        else:
            usuario_nome = tds[0].text.strip()
            usuario_href = None

        if usuario_nome != name:
            continue

        documento = tds[1].text.strip() if len(tds) > 1 else None

        usuario = {
            "name": usuario_nome,
            "link": usuario_href,
            "documento": documento
        }
        usuarios.append(usuario)

        if not usuario_href:
            continue

        parte_resp = session.get(usuario_href)
        parte_soup = BeautifulSoup(parte_resp.text, "html.parser")

        # Processos da parte
        proc_table = parte_soup.find("table")
        if not proc_table:
            continue

        proc_tbody = proc_table.find("tbody") or proc_table
        for proc_tr in proc_tbody.find_all("tr"):
            proc_tds = proc_tr.find_all("td")
            if not proc_tds:
                continue

            proc_a = proc_tds[0].find("a")
            if not proc_a:
                continue

            proc_numero_processo = proc_a.text.strip()
            proc_link = BASE_URL + proc_a.get("href")
            proc_autor = proc_tds[1].text.strip() if len(proc_tds) > 1 else ""
            proc_reu = proc_tds[2].text.strip() if len(proc_tds) > 2 else ""
            proc_assunto = proc_tds[3].text.strip() if len(proc_tds) > 3 else ""
            proc_ultimo_evento = proc_tds[4].text.strip() if len(proc_tds) > 4 else ""

            proc_resp = session.get(proc_link)
            proc_soup = BeautifulSoup(proc_resp.text, "html.parser")

            # Assuntos
            assuntos = []
            fieldset_assuntos = proc_soup.find("fieldset", id="fldAssuntos")
            if fieldset_assuntos:
                table_assuntos = fieldset_assuntos.find("table")
                if table_assuntos:
                    tbody_assuntos = table_assuntos.find("tbody") or table_assuntos
                    for tr_a in tbody_assuntos.find_all("tr"):
                        th = tr_a.find("th").text.strip() if tr_a.find("th") else ""
                        td = tr_a.find("td").text.strip() if tr_a.find("td") else ""
                        if th:
                            assuntos.append({th: td})

            # Partes e representantes
            partes_e_representantes = []
            fieldset_partes = proc_soup.find("fieldset", id="fldPartes")
            if fieldset_partes:
                table_partes = fieldset_partes.find("table")
                if table_partes:
                    tbody_partes = table_partes.find("tbody") or table_partes
                    for tr_p in tbody_partes.find_all("tr"):
                        th = tr_p.find("th").text.strip() if tr_p.find("th") else ""
                        td = tr_p.find("td").text.strip() if tr_p.find("td") else ""
                        if th:
                            partes_e_representantes.append({th: td})

            # Informações adicionais
            informacoes_adicionais = []
            fieldset_info = proc_soup.find("fieldset", id="fldInformacoesAdicionais")
            if fieldset_info:
                table_info = fieldset_info.find("table")
                if table_info:
                    for tr_i in table_info.find_all("tr"):
                        tds_i = tr_i.find_all("td")
                        for i in range(0, len(tds_i), 2):
                            label_td = tds_i[i]
                            value_td = tds_i[i+1] if i+1 < len(tds_i) else None
                            label = label_td.find("label").text.strip() if label_td.find("label") else ""
                            value = value_td.find("label").text.strip() if value_td and value_td.find("label") else ""
                            if label:
                                informacoes_adicionais.append({label: value})

            # Eventos
            eventos = []
            table_eventos = proc_soup.select_one("#divInfraAreaProcesso > table")
            if table_eventos:
                tbody_eventos = table_eventos.find("tbody") or table_eventos

                # pega cabeçalhos
                headers = [th.text.strip() for th in tbody_eventos.find("tr").find_all("th")]

                # percorre as linhas de dados (pulando o cabeçalho)
                for tr_e in tbody_eventos.find_all("tr")[1:]:
                    tds = tr_e.find_all("td")
                    if not tds:
                        continue
                    
                    row = {}
                    for idx, td in enumerate(tds):
                        value = td.text.strip()
                        a_tag = td.find("a")
                        if a_tag and a_tag.get("href"):
                            value = {"text": a_tag.text.strip(), "link": BASE_URL + a_tag.get("href")}
                        
                        # garante que não extrapolamos a quantidade de cabeçalhos
                        if idx < len(headers):
                            row[headers[idx]] = value
                        else:
                            row[f"col_{idx}"] = value
                    
                    eventos.append(row)


            processos.append({
                "usuario": usuario,
                "proc_numero_processo": proc_numero_processo,
                "proc_link": proc_link,
                "proc_autor": proc_autor,
                "proc_reu": proc_reu,
                "proc_assunto": proc_assunto,
                "proc_ultimo_evento": proc_ultimo_evento,
                "numero_do_processo": proc_soup.find("span", {"id": "txtNumProcesso"}).text.strip(),
                "data_de_autuacao": proc_soup.find("span", {"id": "txtAutuacao"}).text.strip(),
                "situacao": proc_soup.find("span", {"id": "txtSituacao"}).text.strip(),
                "orgao_julgador": proc_soup.find("span", {"id": "txtOrgaoJulgador"}).text.strip(),
                "magistrado": proc_soup.find("span", {"id": "txtMagistrado"}).text.strip(),
                "classe_de_acao": proc_soup.find("span", {"id": "txtClasse"}).text.strip(),
                "assuntos": assuntos,
                "partes_e_representantes": partes_e_representantes,
                "informacoes_adicionais": informacoes_adicionais,
                "eventos": eventos
            })

            # time.sleep(1)
    # time.sleep(2)

# Salvar arquivos JSON
with open("usuarios.json", "w", encoding="utf-8") as f:
    json.dump(usuarios, f, ensure_ascii=False, indent=2)

with open("processos.json", "w", encoding="utf-8") as f:
    json.dump(processos, f, ensure_ascii=False, indent=2)
