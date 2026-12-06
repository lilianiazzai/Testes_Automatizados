# Testes automatizados — Employee Management System (Entrega 2)

Automatiza os casos manuais da Entrega 1 sobre o sistema
[ReactJS-Spring-Boot-CRUD-Full-Stack-App](https://github.com/RameshMF/ReactJS-Spring-Boot-CRUD-Full-Stack-App)
(commit 394c537).

| Suíte | Ferramenta | Arquivo | Testes |
|---|---|---|---|
| UI | Playwright (Python) + pytest | `tests/ui/test_employees_ui.py` | 10 testes, 4 fluxos (cadastrar, editar, visualizar, excluir) + cancelar e erros |
| API | pytest + requests | `tests/api/test_employees_api.py` | 15 execuções, 5 operações CRUD + cenários de erro (404 e validação) |

Rastreabilidade (teste automatizado → caso da Entrega 1 ou requisito): [`docs/rastreabilidade.md`](docs/rastreabilidade.md).

## 1. Pré-requisitos (Windows 11)

- **Python 3.10 ou superior** (`python --version`)
- O **sistema sob teste rodando**, exatamente como na Entrega 1: MySQL 8, backend Spring Boot (Java + Maven) e frontend React (Node.js).
- Portas padrão que os testes assumem: **API em `http://localhost:8081/api/v1`** e **frontend em `http://localhost:3000`**.
  Se as suas forem outras, veja a seção 5.

## Sistema sob teste e ajustes de ambiente

O sistema não faz parte deste repositório. Clone o original no commit usado na Entrega 1:

```powershell
git clone https://github.com/RameshMF/ReactJS-Spring-Boot-CRUD-Full-Stack-App
cd ReactJS-Spring-Boot-CRUD-Full-Stack-App
git checkout 394c537
```

Ajustes de ambiente feitos na Entrega 1 (sem alterar regras de negócio, ver Seção 2.5 do relatório da Entrega 1):
backend na porta **8081** (a 8080 estava ocupada); a URL da API no frontend passou a aceitar a variável de ambiente
`REACT_APP_API_URL`; e a URL JDBC recebeu `allowPublicKeyRetrieval=true`, exigido pelo MySQL 8.

## 2. Instalação (PowerShell, na pasta deste projeto)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
```

Se o PowerShell bloquear a ativação do venv ("a execução de scripts foi desabilitada"), rode uma vez
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` e tente de novo.

## 3. Subir o sistema (em outros terminais, como na Entrega 1)

1. **MySQL** com o banco `employee_management_system` (o mesmo container Docker da Entrega 1). Ele pode ter dados: os testes só criam
   registros com nomes aleatórios e apagam ao final tudo que criaram.
2. **Backend** na porta 8081 (pasta `springboot-backend`).
3. **Frontend** na porta 3000 (pasta `react-frontend`), com a mesma variável `REACT_APP_API_URL` que vocês usaram na Entrega 1.

Confira antes de testar: abra `http://localhost:8081/api/v1/employees` (deve mostrar `[]` ou uma lista JSON) e `http://localhost:3000` (deve mostrar a tela *Employees List*).
Se um dos dois estiver fora do ar, os testes abortam na hora com uma mensagem clara (equivale aos critérios de entrada da Entrega 1).

## 4. Executar cada suíte

Suíte de **API**:

```powershell
pytest tests/api --html=reports/api/report.html --self-contained-html --junitxml=reports/api/junit.xml
```

Suíte de **UI** (abre um Chromium invisível; acrescente `--headed` para ver o navegador agindo e `--slowmo 500` para desacelerar):

```powershell
pytest tests/ui --browser chromium --screenshot on --video retain-on-failure --output reports/ui/artifacts --html=reports/ui/report.html --self-contained-html --junitxml=reports/ui/junit.xml
```

**As duas de uma vez:** `.\run_all.ps1`

### Como ler o resultado

Os bugs da Entrega 1 (BUG-01 a BUG-07) ainda existem no sistema. Os testes que os detectam afirmam o comportamento **correto**
e estão marcados como defeito conhecido (`xfail`):

- **passed**: o sistema se comporta como esperado.
- **xfailed**: o teste falhou, e era esperado (bug conhecido confirmado). É o "Reprovado – BUG-xx" da Entrega 1.
- **XPASS**: o bug foi corrigido e o teste passou. Sinal de que dá para remover a marca `xfail`.
- **failed**: falha **inesperada**, pode ser regressão, ambiente ou seletor. Investigue.

Para ver os bugs como falhas "vermelhas" no relatório (como no quadro de reprovados da Entrega 1):

```powershell
pytest tests/api --runxfail
```

Resultado esperado no sistema sem correções: **API** 9 passed + 6 xfailed; **UI** 5 passed + 5 xfailed.

## 5. Configuração

| O quê | Como mudar |
|---|---|
| URL da API (padrão `http://localhost:8081/api/v1`) | `$env:API_URL = "http://localhost:8080/api/v1"` |
| URL do frontend (padrão `http://localhost:3000`) | acrescente `--base-url http://localhost:3001` ao comando da UI |
| Outro navegador | `--browser firefox` (antes: `playwright install firefox`) |

## 6. Evidências de execução (geradas ao rodar)

| Arquivo | Conteúdo |
|---|---|
| `reports/api/report.html` e `reports/ui/report.html` | relatório com o resultado de cada teste (abrir no navegador) |
| `reports/api/junit.xml` e `reports/ui/junit.xml` | JUnit XML, inclui a propriedade `rastreabilidade` de cada teste |
| `reports/ui/artifacts/` | screenshot de cada teste da UI e vídeo dos que falharam |

Para a entrega, anexe os dois HTML e algumas capturas do terminal e da pasta de screenshots.

## 7. Problemas comuns

- **"Backend indisponível" / "Frontend indisponível"**: o sistema não está no ar ou está em outra porta (seção 5).
- **Teste de UI aborta com "frontend NÃO mostra os dados do backend"** (ou vários `failed` na UI): o React não está falando com o backend. Defina `REACT_APP_API_URL` **no mesmo terminal** em que roda `npm start` (variáveis só são lidas na inicialização; pare e suba de novo) e confira o Console do navegador (F12) em busca de `Network Error`, `ERR_CONNECTION_REFUSED` ou CORS.
- **`python` não encontrado**: instale pelo Microsoft Store ou python.org e marque *Add to PATH*.
- **Porta ocupada**: use outra porta e ajuste conforme a seção 5.

## Evidência de execução

Última execução completa contra o sistema real (backend 8081, frontend 3000, MySQL 8), sem correções nos bugs da Entrega 1:

| Suíte | Total | Passed | XFailed (bug conhecido) | Failed inesperado | Relatório |
|---|---|---|---|---|---|
| API | 15 | 9 | 6 | 0 | `reports/api/report.html`, `reports/api/junit.xml` |
| UI | 10 | 5 | 5 | 0 | `reports/ui/report.html`, `reports/ui/junit.xml`, `reports/ui/artifacts/` (screenshots) |

O resultado de cada teste está nos relatórios HTML. Os 11 `xfailed` correspondem aos casos "Reprovado" da Entrega 1
(BUG-01 a BUG-07); a correspondência está em [`docs/rastreabilidade.md`](docs/rastreabilidade.md).

## Extras

| Item extra | Onde está |
|---|---|
| Os 15 casos manuais da Entrega 1 estão todos automatizados (o mínimo pedido era 3 fluxos de UI e 5 operações de API) | `docs/rastreabilidade.md` (seção "Cobertura dos 15 casos manuais") |
| Defeitos conhecidos (BUG-01 a BUG-07) marcados com `xfail`, com modo `--runxfail` para vê-los como falhas | `tests/api/test_employees_api.py`, `tests/ui/test_employees_ui.py`; uso na seção 4 deste README |
| Rastreabilidade gravada dentro do JUnit XML (propriedade `rastreabilidade` de cada teste), além da tabela | `conftest.py`, `reports/*/junit.xml` |
| Verificação automática do ambiente antes de testar (backend no ar, frontend realmente conectado ao backend) | `conftest.py`, `tests/ui/conftest.py` |
| Limpeza automática dos dados criados por cada teste, deixando o banco como estava | `conftest.py` (fixture `limpar_registros_criados`) |
| Dados de teste aleatórios e únicos, sem depender de banco vazio ou de ordem de execução | `helpers.py` |
| Screenshot de todos os testes de UI e vídeo dos que falham | `reports/ui/artifacts/` |
| Script que executa as duas suítes e gera todos os relatórios | `run_all.ps1` |
| Testes de API cobrindo 404 em GET, PUT e DELETE e validação de limites (mínimo e máximo+1) | `tests/api/test_employees_api.py` |

## Estrutura

```
ems-tests/
├── README.md
├── requirements.txt
├── pytest.ini
├── conftest.py          # checagem do ambiente, limpeza de dados e rastreabilidade
├── helpers.py           # URLs, geração de dados únicos, chamadas auxiliares à API
├── run_all.ps1
├── .gitignore
├── docs/rastreabilidade.md
├── reports/             # evidência de execução (gerada pelos testes e versionada)
└── tests/
    ├── api/test_employees_api.py
    └── ui/ (conftest.py, test_employees_ui.py)
```
