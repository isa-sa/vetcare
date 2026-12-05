# VetCare — Sistema de Gestão para Clínicas Veterinárias

Sistema web desenvolvido em **Python** e **Django** para gerenciamento operacional, clínico, de estoque e financeiro de clínicas veterinárias. O projeto adota o estilo arquitetural **Monólito Modular** com isolamento de regras de negócio em camada de serviços e controle de acesso baseado em papéis.

**Status Atual:** **80% dos Requisitos Funcionais implementados (16 de 20 RFs)** — Sprint 2 concluída.

---

## Escopo Funcional Implementado (80%)

O sistema está organizado em **6 domínios (Django Apps)** integrados:

### 1. Identidade, Acesso e Painel (`contas`)
* **RF01 — Autenticação Completa:** Login com redirecionamento automático na raiz (`/`), logout, cadastro de novos operadores com seleção de perfil e fluxo completo de recuperação de senha.
* **RF02 — Controle de Acesso por Perfil (RBAC):** Segregação de permissões entre **Recepção** (`Recepcao`), **Veterinário** (`Veterinario`) e **Administrador** (`is_superuser`) utilizando `@permission_required` e `perms`, com provisionamento automático dos grupos via `post_migrate`, além de proteção de sessão e invalidação de cache pós-logout.
* **RF16 — Painel Operacional:** Indicadores em tempo real de tutores cadastrados, pacientes, consultas ativas, itens em estoque crítico, faturamento recebido e valores a receber.

### 2. Tutores e Pacientes (`clientes`)
* **RF03 — Gestão de Tutores (CRUD):** Cadastro, listagem, edição e exclusão protegida de responsáveis (validação de CPF único e bloqueio de exclusão caso existam pets vinculados).
* **RF04 — Gestão de Pets (CRUD):** Cadastro, listagem, edição e exclusão protegida de animais vinculados ao tutor (espécie, raça, peso e alergias).

### 3. Agenda Clínica (`agendamentos`)
* **RF05 — Agendamento com Validação de Conflito:** Marcação de consultas vinculando Pet, Veterinário e horário, com bloqueio automático de choque de agenda para o mesmo profissional.
* **RF06 — Calendário Diário e Ciclo de Vida:** Grade horária diária (08h às 18h) com navegação entre datas, marcação rápida por faixa horária e controle de status (*Agendada → Em Atendimento → Concluída / Cancelada*).

### 4. Atendimento Clínico e Vacinação (`prontuario`)
* **RF07 — Registro de Atendimento Clínico:** Registro de anamnese, exame físico e diagnóstico vinculado à consulta ou avulso, concluindo o agendamento automaticamente.
* **RF08 — Histórico Clínico do Paciente:** Linha do tempo unificada por pet contendo atendimentos, diagnósticos, prescrições e vacinas.
* **RF09 — Prescrição Médica:** Emissão de receituário integrado ao catálogo de medicamentos da clínica ou medicamentos externos.
* **RF10 — Carteirinha de Vacinação:** Registro de vacinas aplicadas, lote do fabricante e data prevista para reforço.

### 5. Farmácia e Controle de Insumos (`estoque`)
* **RF11 — Gestão de Insumos e Medicamentos:** Cadastro e edição de produtos veterinários com controle de unidade, saldo atual, estoque mínimo e preço unitário.
* **RF12 — Movimentação e Baixa Automática:** Reposição manual de entrada e dedução automática de saldo ao prescrever um item do estoque em atendimento clínico.
* **RF13 — Alerta de Estoque Crítico:** Destaque visual e contagem automática de produtos com saldo igual ou inferior ao mínimo configurado.

### 6. Faturamento e Caixa (`financeiro`)
* **RF14 — Geração de Fatura Clínica:** Criação automática de cobrança ao finalizar um atendimento (somando valor da consulta e insumos dispensados) ou geração de fatura avulsa.
* **RF15 — Baixa e Controle de Pagamentos:** Registro de quitação (*Pix, Cartão de Crédito, Cartão de Débito e Dinheiro*) e cancelamento de faturas pendentes.


## Arquitetura e Decisões Técnicas

* **Monólito Modular (Django MVT + Serviços):** Cada domínio possui modelos, formulários, rotas e regras isoladas. Operações críticas utilizam uma camada explícita de serviços (`services.py`), mantendo as `views.py` responsáveis apenas pelo fluxo HTTP.
* **Integridade de Dados (ACID):**
  * Orquestração síncrona entre `ProntuarioService`, `EstoqueService` e `FinanceiroService` protegida por `@transaction.atomic` e bloqueio de linha (`select_for_update()`): em caso de saldo insuficiente no estoque, toda a operação sofre *rollback*.
  * Restrição condicional em nível de banco (`UniqueConstraint`) impedindo agendamentos simultâneos para o mesmo veterinário.
  * Relacionamentos protegidos com `on_delete=models.PROTECT` e tratamento explícito de `ProtectedError`.
* **Segurança e Controle de Acesso:**
  * Rotas protegidas por `@login_required` e `@permission_required(..., login_url='painel')`.
  * Provisionamento automático dos grupos `Recepcao` e `Veterinario` e de suas respectivas permissões de modelo via sinal `post_migrate` (`ContasConfig`).
  * Mutações restritas a requisições `POST` com validação CSRF e credenciais isoladas em arquivo `.env`.

---

## Estrutura de Diretórios

```text
vetcare/
├── manage.py
├── .env                         # Variáveis de ambiente (SECRET_KEY, DEBUG)
├── webapp/                      # Configurações globais (settings.py, urls.py)
├── contas/                      # Autenticação e Painel
├── clientes/                    # CRUD de Tutores e Pets com ProtectedError
├── agendamentos/                # Calendário Diário e AgendamentoService
├── prontuario/                  # Atendimento Clínico, Prescrições e Vacinas
├── estoque/                     # Controle de Medicamentos, Insumos e EstoqueService
├── financeiro/                  # Faturamento, Pagamentos e FinanceiroService
└── templates/                   # Interface padronizada em Bootstrap 5
    ├── base.html
    ├── clientes/
    ├── agendamentos/
    ├── prontuario/
    ├── estoque/
    └── financeiro/
```

---

## Como Executar Localmente

### 1. Pré-requisitos
* Python 3.11 ou superior
* Git

### 2. Clonar o repositório e configurar o ambiente virtual

```bash
git clone (https://github.com/isa-sa/vetcare.git)
cd vetcare

# Criar e ativar o ambiente virtual (Windows)
python -m venv venv
venv\Scripts\activate

# Linux / macOS:
# source venv/bin/activate
```

### 3. Instalar as dependências

```bash
pip install django python-dotenv
```

### 4. Configurar variáveis de ambiente (`.env`)

Crie um arquivo `.env` na raiz do projeto (ao lado do `manage.py`) com o seguinte conteúdo:

```env
SECRET_KEY=sua-chave-secreta-django-aqui
DEBUG=True
```

### 5. Executar as migrações do banco de dados

```bash
python manage.py makemigrations contas clientes agendamentos estoque financeiro prontuario
python manage.py migrate
```

### 6. Criar administrador e iniciar o servidor

```bash
python manage.py createsuperuser
python manage.py runserver
```

Acesse **`http://127.0.0.1:8000/`** no navegador.

---

## Perfis de Acesso (RBAC)

* **Administrador (`superuser`):** Acesso irrestrito a todos os módulos e ao painel administrativo (`/admin/`).
* **Recepção (`Recepcao`):** Acesso ao Painel, Tutores e Pets (CRUD completo), Agenda Diária (marcação e cancelamento de consultas) e Financeiro (faturas e recebimentos).
* **Veterinário (`Veterinario`):** Acesso ao Painel, Tutores e Pets (consulta e edição), Agenda Diária, Prontuário Eletrônico, Vacinação e Controle de Estoque.

Para atribuir um operador cadastrado a um perfil, acesse **`/admin/` → Usuários**, selecione o usuário e mova `Recepcao` ou `Veterinario` para **Grupos escolhidos**.

---

## Tecnologias Utilizadas

* **Backend:** Python 3, Django 5
* **Banco de Dados:** SQLite (ambiente de desenvolvimento) com ORM nativo e transações TCL
* **Frontend:** HTML5, Django Templates, Bootstrap 5.3
