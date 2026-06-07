# API de Gestão de Ordens de Serviço — Assistência Técnica

API REST para uma empresa de assistência técnica gerenciar todo o fluxo
operacional: clientes, ordens de serviço, técnicos, peças/estoque e
relatórios. Construída com autenticação JWT, perfis de acesso, integração
com o ViaCEP e arquitetura em camadas.

---

## Tecnologias utilizadas

| Tecnologia | Para quê |
|---|---|
| **FastAPI** | framework web da API (rotas, validação, Swagger automático) |
| **SQLAlchemy 2.0** | ORM — mapeia classes Python para tabelas do banco |
| **Alembic** | migrations — versiona a estrutura do banco |
| **SQLite** | banco de dados (arquivo único, sem instalação) |
| **Pydantic** | validação de entrada e saída de dados |
| **python-jose** | criação e validação de tokens JWT |
| **passlib + bcrypt** | hash seguro de senhas |
| **httpx** | cliente HTTP para consumir o ViaCEP |
| **Uvicorn** | servidor que roda a aplicação |

---

## Arquitetura do projeto

O projeto é organizado **por módulo** (funcionalidade), e cada módulo segue
uma **arquitetura em camadas** com responsabilidades bem separadas. Uma
requisição percorre as camadas nesta ordem:

```
Cliente HTTP
    -> Router        (define a rota, o método HTTP e exige autenticação)
    -> Schema        (Pydantic valida e tipa os dados de entrada/saída)
    -> Controller    (recebe o pedido, monta dependências e delega)
    -> Service       (REGRAS DE NEGÓCIO — o cérebro do sistema)
    -> Repository    (acesso ao banco via SQLAlchemy)
    -> Banco de dados
```

A resposta volta pelo caminho inverso. Cada camada tem uma única
responsabilidade — isso é o princípio da responsabilidade única (SOLID) e
torna o código testável, organizado e fácil de manter.

### Estrutura de pastas

```
app/
├── core/                 # infraestrutura central
│   ├── config.py         # configurações (chave JWT, URL do banco)
│   ├── database.py       # engine, sessão e get_db (injeção de dependência)
│   ├── security.py       # hash de senha e funções de JWT
│   └── deps.py           # autenticação e autorização por perfil
├── shared/               # código reutilizável entre módulos
│   ├── enums.py          # perfis, status e prioridades
│   ├── models.py         # importa todos os models num lugar só
│   └── viacep.py         # integração externa (ViaCEP)
├── modules/              # uma pasta por funcionalidade
│   ├── auth/             # autenticação e usuários
│   ├── clientes/         # gestão de clientes
│   ├── pecas/            # peças e controle de estoque
│   ├── ordens/           # ordens de serviço (núcleo das regras)
│   └── relatorios/       # consultas agregadas
│       (cada módulo tem: model, schema, repository, service,
│        controller e router)
├── main.py               # ponto de entrada; registra os routers
└── seeds.py              # popula o banco com dados iniciais
alembic/                  # migrations
```

---

## Instalação

Requer **Python 3.10+**.

```bash
# 1. Clonar o repositório
git clone <url-do-seu-repo>
cd assistencia_api

# 2. Criar e ativar um ambiente virtual
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. (Opcional) configurar variáveis de ambiente
cp .env.example .env   # e edite a SECRET_KEY se quiser
```

---

## Execução

```bash
# 1. Criar a estrutura do banco (migrations)
alembic upgrade head

# 2. Popular com dados iniciais (seeds)
python -m app.seeds

# 3. Rodar a API
uvicorn app.main:app --reload
```

A API sobe em `http://127.0.0.1:8000`.

- **Documentação Swagger (interativa):** http://127.0.0.1:8000/docs
- **Documentação ReDoc:** http://127.0.0.1:8000/redoc

### Usuários criados pelos seeds

| Perfil | E-mail | Senha |
|---|---|---|
| Administrador | admin@assistencia.com | admin123 |
| Técnico | carlos@assistencia.com | tecnico123 |
| Técnico | ana@assistencia.com | tecnico123 |
| Atendente | julia@assistencia.com | atende123 |

---

## Instruções de uso da API

### 1. Autenticar

Faça login para obter o token (o login usa os campos `username` e `password`;
o `username` é o e-mail):

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -d "username=admin@assistencia.com&password=admin123"
```

Resposta:
```json
{ "access_token": "eyJhbGci...", "token_type": "bearer" }
```

### 2. Usar o token

Em todas as rotas protegidas, envie o cabeçalho:

```
Authorization: Bearer <access_token>
```

No Swagger, clique em **Authorize** e cole o token.

### Principais endpoints

| Método | Rota | Descrição |
|---|---|---|
| POST | `/auth/login` | login, retorna o token |
| POST | `/auth/logout` | logout |
| POST | `/auth/registrar` | cadastra usuário (admin) |
| GET | `/clientes?busca=` | lista/busca clientes |
| POST | `/clientes` | cadastra cliente (preenche endereço via CEP) |
| PUT | `/clientes/{id}` | edita cliente |
| GET/POST | `/pecas` | lista/cadastra peças |
| POST | `/pecas/{id}/movimentar` | entrada/saída de estoque |
| POST | `/ordens` | abre ordem de serviço |
| PATCH | `/ordens/{id}/tecnico` | atribui técnico |
| PATCH | `/ordens/{id}/status` | muda status (registra histórico) |
| POST | `/ordens/{id}/pecas` | adiciona peça à OS (consome estoque) |
| GET | `/relatorios/...` | 5 relatórios agregados |

A coleção completa de requests está em **`colecao_insomnia.json`**
(importável no Insomnia ou Postman).

---

## Regras de negócio implementadas

Estas regras vivem na camada **service** de cada módulo:

**Ordens de serviço**
- Uma OS não pode ser concluída sem técnico responsável.
- Ordens concluídas não podem ser editadas.
- Toda mudança de status gera registro no histórico.
- Cada técnico pode ter no máximo **5 ordens em andamento** ao mesmo tempo.
- Controle de prioridade: baixa, média, alta, urgente.
- O tempo de atendimento é calculado automaticamente (abertura → conclusão).
- Ordens canceladas exigem obrigatoriamente um motivo.

**Peças e estoque**
- O estoque nunca pode ficar negativo.
- Toda movimentação gera histórico.
- Peça sem estoque suficiente bloqueia a utilização em uma OS.

**Segurança**
- Autenticação via JWT, com proteção de rotas.
- Controle de acesso por perfil (admin / técnico / atendente).
- Senhas armazenadas com hash bcrypt.
- Validação de entrada com Pydantic e tratamento de erros padronizado.

---

## Integração externa

Ao cadastrar um cliente informando o **CEP**, o endereço (logradouro, bairro,
cidade, estado) é preenchido automaticamente consultando a API pública
**ViaCEP** (`https://viacep.com.br`). Se a consulta falhar, o cadastro não é
interrompido — o cliente é salvo apenas com o CEP informado.

---

## Banco de dados

- **Migrations** versionadas com Alembic (`alembic/versions/`).
- **Relacionamentos:** cliente 1—N ordens; técnico 1—N ordens;
  ordem 1—N histórico de status; ordem N—N peças (via `ordem_pecas`);
  peça 1—N movimentações de estoque.
- **Seeds** com usuários, clientes, peças e ordens de exemplo.
