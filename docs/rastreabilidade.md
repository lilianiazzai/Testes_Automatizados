# Matriz de rastreabilidade — testes automatizados × Entrega 1

Cada teste automatizado implementa um caso de teste manual da Entrega 1 (CT-xx) ou, quando é um caso novo,
um requisito (RFxx, Tabela 2 da Entrega 1). A mesma ligação está gravada em cada teste (`@pytest.mark.trace`)
e vai para o JUnit XML (propriedade `rastreabilidade`).

"Resultado esperado hoje" considera o sistema **sem correções** (commit 394c537): `PASSA` = o teste passa;
`xfail BUG-xx` = o teste afirma o comportamento correto, e o defeito conhecido da Entrega 1 faz ele falhar (aparece
como *xfailed*; com `--runxfail` aparece como *FAILED*, equivalente ao "Reprovado" da Entrega 1).

## Suíte de API (`tests/api/test_employees_api.py`)

| Teste automatizado | Operação | Caso manual (Entrega 1) | Requisito | Resultado esperado hoje |
|---|---|---|---|---|
| `test_api01_listar_funcionarios` | GET /employees | **Novo** (a lista na UI é exercitada no CT-PE-01) | RF01 | PASSA |
| `test_api02_criar_funcionario_valido` | POST /employees | CT-PE-01 (camada API) | RF02 | PASSA |
| `test_api03_buscar_funcionario_por_id` | GET /employees/{id} | CT-TE-03 (dados exibidos) | RF05 | PASSA |
| `test_api04_atualizar_funcionario` | PUT /employees/{id} | CT-TE-02 | RF04 | PASSA |
| `test_api05_excluir_funcionario` | DELETE /employees/{id} | CT-TE-04 (passos 1–2) | RF06 | PASSA |
| `test_api06_limites_minimos_sao_aceitos` | POST /employees | CT-VL-02, CT-VL-04 | RF09 | PASSA |
| `test_api07_buscar_id_inexistente_retorna_404` | GET /employees/{id} (erro) | CT-TE-04 (passo 3, camada API) | RF07 | PASSA |
| `test_api08_atualizar_id_inexistente_retorna_404` | PUT /employees/{id} (erro) | CT-TE-05 (camada API) | RF07 | PASSA |
| `test_api09_excluir_id_inexistente_retorna_404` | DELETE /employees/{id} (erro) | **Novo** | RF07 | PASSA |
| `test_api10_rejeita_dados_invalidos[CT-PE-02_CT-VL-01_first-name-vazio]` | POST (erro de validação) | CT-PE-02, CT-VL-01 | RF03 | xfail BUG-01 |
| `test_api10_rejeita_dados_invalidos[CT-PE-03_email-sem-arroba]` | POST (erro de validação) | CT-PE-03 | RF03 | xfail BUG-02 |
| `test_api10_rejeita_dados_invalidos[CT-PE-04_todos-vazios]` | POST (erro de validação) | CT-PE-04 | RF03 | xfail BUG-01 |
| `test_api10_rejeita_dados_invalidos[CT-PE-05_nome-com-simbolos]` | POST (erro de validação) | CT-PE-05 | RF03 | xfail BUG-03 |
| `test_api10_rejeita_dados_invalidos[CT-VL-05_campos-acima-do-maximo]` | POST (erro de validação) | CT-VL-05 | RF09 | xfail BUG-07 |
| `test_api11_sobrenome_com_51_caracteres_e_rejeitado_ou_truncado` | POST (limite) | CT-VL-03 | RF09 | xfail BUG-07 |

## Suíte de UI (`tests/ui/test_employees_ui.py`)

| Teste automatizado | Fluxo | Caso manual (Entrega 1) | Requisito | Resultado esperado hoje |
|---|---|---|---|---|
| `test_ui01_cadastrar_funcionario_valido` | Cadastrar | CT-PE-01 | RF01, RF02 | PASSA |
| `test_ui02_cancelar_cadastro_nao_grava` | Cancelar cadastro | CT-TE-01 | RF08 | PASSA |
| `test_ui03_editar_funcionario` | Editar | CT-TE-02 | RF04 | PASSA |
| `test_ui04_visualizar_funcionario_mostra_dados` | Visualizar | CT-TE-03 (parte 1: dados corretos) | RF05 | PASSA |
| `test_ui05_visualizar_tem_opcao_de_voltar_para_a_lista` | Visualizar → Lista | CT-TE-03 (parte 2: voltar) | RF05 | xfail BUG-04 |
| `test_ui06_excluir_funcionario` | Excluir | CT-TE-04 (passos 1–2) | RF06 | PASSA |
| `test_ui07_visualizar_funcionario_excluido_mostra_erro` | Acessar excluído | CT-TE-04 (passo 3) | RF07 | xfail BUG-05 |
| `test_ui08_editar_funcionario_inexistente_mostra_erro` | Editar inexistente | CT-TE-05 | RF07 | xfail BUG-06 |
| `test_ui09_cadastro_com_campos_vazios_e_bloqueado` | Cadastro inválido | CT-PE-04 (também CT-PE-02, CT-VL-01) | RF03 | xfail BUG-01 |
| `test_ui10_cadastro_com_email_invalido_e_bloqueado` | Cadastro inválido | CT-PE-03 | RF03 | xfail BUG-02 |

## Cobertura dos 15 casos manuais

| Caso | Automatizado em | | Caso | Automatizado em |
|---|---|---|---|---|
| CT-PE-01 | API-02, UI-01 | | CT-VL-03 | API-11 |
| CT-PE-02 | API-10, UI-09 | | CT-VL-04 | API-06 |
| CT-PE-03 | API-10, UI-10 | | CT-VL-05 | API-10 |
| CT-PE-04 | API-10, UI-09 | | CT-TE-01 | UI-02 |
| CT-PE-05 | API-10 | | CT-TE-02 | API-04, UI-03 |
| CT-VL-01 | API-10, UI-09 | | CT-TE-03 | API-03, UI-04, UI-05 |
| CT-VL-02 | API-06 | | CT-TE-04 | API-05, API-07, UI-06, UI-07 |
| | | | CT-TE-05 | API-08, UI-08 |

Casos novos (sem equivalente manual): `test_api01` e `test_api09`, ligados aos requisitos RF01 e RF07.
