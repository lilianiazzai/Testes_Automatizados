"""Testes de API (pytest + requests) do Employee Management System.

Convenção:
- @pytest.mark.trace(...) liga o teste ao caso manual da Entrega 1 (CT-xx) ou ao requisito (RFxx).
- @pytest.mark.xfail(reason="BUG-xx") marca um defeito JÁ CONHECIDO da Entrega 1.
  O teste afirma o comportamento CORRETO; enquanto o bug existir ele aparece como
  'xfailed' (bug confirmado). Se alguém corrigir o bug, vira 'XPASS'.
  Rode com --runxfail para ver esses testes como FAILED (equivale a 'Reprovado').
"""
import pytest
import requests

from helpers import EMPLOYEES, ID_INEXISTENTE, criar_via_api, dados_unicos, listar_via_api

T = 10  # timeout das requisições, em segundos


def bug(codigo):
    return pytest.mark.xfail(reason=codigo, strict=False)


# --------------------------------------------------------------------------- operações felizes

@pytest.mark.trace("RF01")
def test_api01_listar_funcionarios():
    """GET /employees -> 200 e uma lista que contém o funcionário recém-criado."""
    criado = criar_via_api()
    r = requests.get(EMPLOYEES, timeout=T)
    assert r.status_code == 200
    corpo = r.json()
    assert isinstance(corpo, list)
    assert criado in corpo
    assert {"id", "firstName", "lastName", "emailId"} <= set(corpo[0].keys())


@pytest.mark.trace("CT-PE-01", "RF02")
def test_api02_criar_funcionario_valido():
    """POST /employees com dados válidos -> 200/201, corpo com id e os mesmos dados enviados."""
    dados = dados_unicos()
    r = requests.post(EMPLOYEES, json=dados, timeout=T)
    assert r.status_code in (200, 201)
    corpo = r.json()
    assert isinstance(corpo["id"], int)
    for campo, valor in dados.items():
        assert corpo[campo] == valor
    # persistiu de verdade?
    assert requests.get(f"{EMPLOYEES}/{corpo['id']}", timeout=T).json() == corpo


@pytest.mark.trace("CT-TE-03", "RF05")
def test_api03_buscar_funcionario_por_id():
    """GET /employees/{id} -> 200 e os dados corretos (o que a tela de visualização exibe)."""
    criado = criar_via_api()
    r = requests.get(f"{EMPLOYEES}/{criado['id']}", timeout=T)
    assert r.status_code == 200
    assert r.json() == criado


@pytest.mark.trace("CT-TE-02", "RF04")
def test_api04_atualizar_funcionario():
    """PUT /employees/{id} -> 200, dados alterados, sem duplicar registro."""
    criado = criar_via_api()
    total_antes = len(listar_via_api())
    novos = {"firstName": criado["firstName"], "lastName": "SilvaSantos", "emailId": "novo.email@email.com"}

    r = requests.put(f"{EMPLOYEES}/{criado['id']}", json=novos, timeout=T)
    assert r.status_code == 200
    assert r.json()["lastName"] == "SilvaSantos"
    assert r.json()["emailId"] == "novo.email@email.com"

    assert requests.get(f"{EMPLOYEES}/{criado['id']}", timeout=T).json()["lastName"] == "SilvaSantos"
    assert len(listar_via_api()) == total_antes


@pytest.mark.trace("CT-TE-04", "RF06")
def test_api05_excluir_funcionario():
    """DELETE /employees/{id} -> 200 com {"deleted": true}; depois o GET do mesmo id dá 404."""
    criado = criar_via_api()
    r = requests.delete(f"{EMPLOYEES}/{criado['id']}", timeout=T)
    assert r.status_code == 200
    assert r.json() == {"deleted": True}
    assert requests.get(f"{EMPLOYEES}/{criado['id']}", timeout=T).status_code == 404


@pytest.mark.trace("CT-VL-02", "CT-VL-04", "RF09")
def test_api06_limites_minimos_sao_aceitos():
    """1 caractere nos nomes e e-mail 'A@gmail.com' (limite mínimo) devem ser aceitos."""
    dados = {"firstName": "A", "lastName": "A", "emailId": "A@gmail.com"}
    r = requests.post(EMPLOYEES, json=dados, timeout=T)
    assert r.status_code in (200, 201)
    assert r.json()["firstName"] == "A"
    assert r.json()["emailId"] == "A@gmail.com"


# --------------------------------------------------------------------------- cenários de erro (404)

@pytest.mark.trace("CT-TE-04", "RF07")
def test_api07_buscar_id_inexistente_retorna_404():
    r = requests.get(f"{EMPLOYEES}/{ID_INEXISTENTE}", timeout=T)
    assert r.status_code == 404
    assert "firstName" not in r.text  # não pode devolver um funcionário


@pytest.mark.trace("CT-TE-05", "RF07")
def test_api08_atualizar_id_inexistente_retorna_404():
    dados = {"firstName": "Fantasma", "lastName": "Teste", "emailId": "fantasma@email.com"}
    r = requests.put(f"{EMPLOYEES}/{ID_INEXISTENTE}", json=dados, timeout=T)
    assert r.status_code == 404
    # e não pode ter criado o registro por baixo dos panos
    assert requests.get(f"{EMPLOYEES}/{ID_INEXISTENTE}", timeout=T).status_code == 404


@pytest.mark.trace("RF07")  # caso novo: não existe equivalente manual na Entrega 1
def test_api09_excluir_id_inexistente_retorna_404():
    r = requests.delete(f"{EMPLOYEES}/{ID_INEXISTENTE}", timeout=T)
    assert r.status_code == 404


# --------------------------------------------------------------------------- validação de dados (bugs conhecidos)

CASOS_INVALIDOS = [
    pytest.param(
        {"firstName": "", "lastName": "Souza", "emailId": "maria.souza@email.com"},
        id="CT-PE-02_CT-VL-01_first-name-vazio",
        marks=[pytest.mark.trace("CT-PE-02", "CT-VL-01", "RF03"), bug("BUG-01")],
    ),
    pytest.param(
        {"firstName": "Carlos", "lastName": "Pereira", "emailId": "carlos.pereira.email.com"},
        id="CT-PE-03_email-sem-arroba",
        marks=[pytest.mark.trace("CT-PE-03", "RF03"), bug("BUG-02")],
    ),
    pytest.param(
        {"firstName": "", "lastName": "", "emailId": ""},
        id="CT-PE-04_todos-vazios",
        marks=[pytest.mark.trace("CT-PE-04", "RF03"), bug("BUG-01")],
    ),
    pytest.param(
        {"firstName": "12345@#", "lastName": "Lima", "emailId": "ana.lima@email.com"},
        id="CT-PE-05_nome-com-simbolos",
        marks=[pytest.mark.trace("CT-PE-05", "RF03"), bug("BUG-03")],
    ),
    pytest.param(
        {"firstName": "N" * 150, "lastName": "S" * 150, "emailId": "longo@email.com"},
        id="CT-VL-05_campos-acima-do-maximo",
        marks=[pytest.mark.trace("CT-VL-05", "RF09"), bug("BUG-07")],
    ),
]


@pytest.mark.parametrize("dados", CASOS_INVALIDOS)
def test_api10_rejeita_dados_invalidos(dados):
    """POST com dados inválidos deve ser recusado com status 4xx (ex.: 400) e sem gravar."""
    total_antes = len(listar_via_api())
    r = requests.post(EMPLOYEES, json=dados, timeout=T)
    assert 400 <= r.status_code < 500, f"esperado 4xx, veio {r.status_code}: registro foi aceito"
    assert len(listar_via_api()) == total_antes


@pytest.mark.trace("CT-VL-03", "RF09")
@bug("BUG-07")
def test_api11_sobrenome_com_51_caracteres_e_rejeitado_ou_truncado():
    """Limite assumido de 50 caracteres: 51 deve ser recusado (4xx) ou truncado em 50."""
    dados = {"firstName": "Marcos", "lastName": "S" * 51, "emailId": "marcos@email.com"}
    r = requests.post(EMPLOYEES, json=dados, timeout=T)
    if 200 <= r.status_code < 300:
        assert len(r.json()["lastName"]) <= 50, "sobrenome de 51 caracteres foi gravado inteiro"
    else:
        assert 400 <= r.status_code < 500
