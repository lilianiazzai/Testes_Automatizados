"""Testes de interface (Playwright + pytest) do Employee Management System.

Fluxos cobertos: cadastrar, editar, visualizar, cancelar, excluir e tratamento de erros.
Veja no topo de tests/api/test_employees_api.py o significado de trace/xfail.
"""
import re

import pytest
import requests
from playwright.sync_api import Page, expect

from helpers import EMPLOYEES, ID_INEXISTENTE, criar_via_api, dados_unicos, listar_via_api

T = 10
MSG_NAO_ENCONTRADO = re.compile(r"n[ãa]o encontrad|not found|not exist|inexistente", re.I)


def bug(codigo):
    return pytest.mark.xfail(reason=codigo, strict=False)


# --------------------------------------------------------------------------- ações reutilizáveis

def abrir_lista(page: Page):
    page.goto("/employees")
    expect(page.get_by_role("heading", name="Employees List")).to_be_visible()


def linha(page: Page, texto: str):
    """Linha da tabela que contém o texto (usamos o primeiro nome único de cada teste)."""
    return page.locator("tbody tr", has_text=texto)


def preencher_formulario(page: Page, dados: dict):
    page.get_by_placeholder("First Name").fill(dados["firstName"])
    page.get_by_placeholder("Last Name").fill(dados["lastName"])
    page.get_by_placeholder("Email Address").fill(dados["emailId"])


def abrir_formulario_de_cadastro(page: Page):
    abrir_lista(page)
    page.get_by_role("button", name="Add Employee").click()
    expect(page).to_have_url(re.compile(r"/add-employee/_add"))


# --------------------------------------------------------------------------- fluxo 1: cadastrar

@pytest.mark.trace("CT-PE-01", "RF01", "RF02")
def test_ui01_cadastrar_funcionario_valido(page: Page):
    dados = dados_unicos()
    abrir_formulario_de_cadastro(page)
    preencher_formulario(page, dados)
    page.get_by_role("button", name="Save").click()

    expect(page).to_have_url(re.compile(r"/employees/?$"))
    expect(linha(page, dados["firstName"])).to_have_count(1)
    expect(linha(page, dados["firstName"])).to_contain_text(dados["lastName"])
    expect(linha(page, dados["firstName"])).to_contain_text(dados["emailId"])
    # confere no backend que gravou de verdade
    assert any(e["emailId"] == dados["emailId"] for e in listar_via_api())


@pytest.mark.trace("CT-TE-01", "RF08")
def test_ui02_cancelar_cadastro_nao_grava(page: Page):
    dados = dados_unicos()
    total_antes = len(listar_via_api())
    abrir_formulario_de_cadastro(page)
    preencher_formulario(page, dados)
    page.get_by_role("button", name="Cancel").click()

    expect(page).to_have_url(re.compile(r"/employees/?$"))
    expect(linha(page, dados["firstName"])).to_have_count(0)
    assert len(listar_via_api()) == total_antes


# --------------------------------------------------------------------------- fluxo 2: editar

@pytest.mark.trace("CT-TE-02", "RF04")
def test_ui03_editar_funcionario(page: Page):
    criado = criar_via_api()
    total_antes = len(listar_via_api())
    abrir_lista(page)
    linha(page, criado["firstName"]).get_by_role("button", name="Update").click()

    # o formulário abre pré-preenchido com os dados atuais
    expect(page).to_have_url(re.compile(rf"/add-employee/{criado['id']}$"))
    expect(page.get_by_placeholder("First Name")).to_have_value(criado["firstName"])
    expect(page.get_by_placeholder("Last Name")).to_have_value(criado["lastName"])
    expect(page.get_by_placeholder("Email Address")).to_have_value(criado["emailId"])

    page.get_by_placeholder("Last Name").fill("SilvaSantos")
    page.get_by_placeholder("Email Address").fill("novo.email@email.com")
    page.get_by_role("button", name="Save").click()

    expect(page).to_have_url(re.compile(r"/employees/?$"))
    expect(linha(page, criado["firstName"])).to_have_count(1)  # não duplicou
    expect(linha(page, criado["firstName"])).to_contain_text("SilvaSantos")
    expect(linha(page, criado["firstName"])).to_contain_text("novo.email@email.com")
    assert len(listar_via_api()) == total_antes


# --------------------------------------------------------------------------- fluxo 3: visualizar

@pytest.mark.trace("CT-TE-03", "RF05")
def test_ui04_visualizar_funcionario_mostra_dados(page: Page):
    criado = criar_via_api()
    abrir_lista(page)
    linha(page, criado["firstName"]).get_by_role("button", name="View").click()

    expect(page).to_have_url(re.compile(rf"/view-employee/{criado['id']}$"))
    expect(page.get_by_text("View Employee Details")).to_be_visible()
    expect(page.get_by_text(criado["firstName"], exact=True)).to_be_visible()
    expect(page.get_by_text(criado["lastName"], exact=True)).to_be_visible()
    expect(page.get_by_text(criado["emailId"], exact=True)).to_be_visible()


@pytest.mark.trace("CT-TE-03", "RF05")
@bug("BUG-04")
def test_ui05_visualizar_tem_opcao_de_voltar_para_a_lista(page: Page):
    criado = criar_via_api()
    page.goto(f"/view-employee/{criado['id']}")
    expect(page.get_by_text(criado["firstName"])).to_be_visible()

    voltar = (
        page.get_by_role("button", name=re.compile(r"voltar|back|list", re.I))
        .or_(page.get_by_role("link", name=re.compile(r"voltar|back|employees list", re.I)))
        .or_(page.locator('a[href="/employees"], a[href="/"]'))
    )
    expect(voltar.first).to_be_visible(timeout=3000)
    voltar.first.click()
    expect(page).to_have_url(re.compile(r"/employees/?$"))


# --------------------------------------------------------------------------- fluxo 4: excluir

@pytest.mark.trace("CT-TE-04", "RF06")
def test_ui06_excluir_funcionario(page: Page):
    criado = criar_via_api()
    abrir_lista(page)
    linha(page, criado["firstName"]).get_by_role("button", name="Delete").click()

    expect(linha(page, criado["firstName"])).to_have_count(0)
    assert requests.get(f"{EMPLOYEES}/{criado['id']}", timeout=T).status_code == 404


# --------------------------------------------------------------------------- erros e validações (bugs conhecidos)

@pytest.mark.trace("CT-TE-04", "RF07")
@bug("BUG-05")
def test_ui07_visualizar_funcionario_excluido_mostra_erro(page: Page):
    criado = criar_via_api()
    requests.delete(f"{EMPLOYEES}/{criado['id']}", timeout=T)

    page.goto(f"/view-employee/{criado['id']}")
    page.wait_for_timeout(2000)
    mostrou_erro = page.get_by_text(MSG_NAO_ENCONTRADO).count() > 0
    redirecionou = re.search(r"/employees/?$", page.url) is not None
    assert mostrou_erro or redirecionou, "tela de detalhes vazia, sem mensagem de erro"


@pytest.mark.trace("CT-TE-05", "RF07")
@bug("BUG-06")
def test_ui08_editar_funcionario_inexistente_mostra_erro(page: Page):
    page.goto(f"/add-employee/{ID_INEXISTENTE}")
    preencher_formulario(page, {"firstName": "Fantasma", "lastName": "Teste", "emailId": "fantasma@email.com"})
    page.get_by_role("button", name="Save").click()
    page.wait_for_timeout(2000)
    assert page.get_by_text(MSG_NAO_ENCONTRADO).count() > 0, "nenhuma mensagem de erro foi exibida"


@pytest.mark.trace("CT-PE-04", "CT-PE-02", "CT-VL-01", "RF03")
@bug("BUG-01")
def test_ui09_cadastro_com_campos_vazios_e_bloqueado(page: Page):
    total_antes = len(listar_via_api())
    abrir_formulario_de_cadastro(page)
    page.get_by_role("button", name="Save").click()
    page.wait_for_timeout(1500)
    assert len(listar_via_api()) == total_antes, "registro em branco foi gravado"


@pytest.mark.trace("CT-PE-03", "RF03")
@bug("BUG-02")
def test_ui10_cadastro_com_email_invalido_e_bloqueado(page: Page):
    dados = {"firstName": "Carlos", "lastName": "Pereira", "emailId": "carlos.pereira.email.com"}
    total_antes = len(listar_via_api())
    abrir_formulario_de_cadastro(page)
    preencher_formulario(page, dados)
    page.get_by_role("button", name="Save").click()
    page.wait_for_timeout(1500)
    assert len(listar_via_api()) == total_antes, "e-mail sem '@' foi aceito e gravado"
