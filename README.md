# 📚 Biblioteca API

API REST para gerenciamento de livros e empréstimos de uma biblioteca, desenvolvida com **Python** e **Django**, sem interface gráfica e sem templates. Toda a interação acontece via requisições HTTP com JSON.

## 🛠️ Tecnologias

- Python 3.12
- Django
- SQLite
- Django ORM e Migrations

## 🚀 Como executar

**1. Clone o repositório**
```bash
git clone https://github.com/thiagoerik55/biblioteca-api.git
cd biblioteca-api
```

**2. Crie e ative o ambiente virtual**
```bash
python -m venv venv
```
- Windows (PowerShell): `venv\Scripts\Activate.ps1`
- Linux/macOS: `source venv/bin/activate`

**3. Instale as dependências**
```bash
pip install django
```

**4. Aplique as migrations**
```bash
python manage.py migrate
```

**5. Inicie o servidor**
```bash
python manage.py runserver
```

A API estará disponível em `http://127.0.0.1:8000`.

## 📁 Estrutura

```
biblioteca-api/
├── manage.py
├── biblioteca/        # configurações do projeto
│   ├── settings.py
│   └── urls.py
└── library/           # app principal
    ├── models.py      # Book e Loan
    ├── views.py       # lógica dos endpoints
    └── urls.py        # rotas da API
```

## 🗃️ Models

### Book
| Campo | Tipo | Descrição |
|---|---|---|
| id | inteiro | Identificador único |
| title | texto | Título do livro |
| author | texto | Autor |
| year | inteiro | Ano de publicação |
| available | booleano | Disponível para empréstimo |
| created_at | data/hora | Data de cadastro |

### Loan
| Campo | Tipo | Descrição |
|---|---|---|
| id | inteiro | Identificador único |
| book | FK → Book | Livro emprestado |
| person_name | texto | Nome de quem pegou o livro |
| loan_date | data | Data do empréstimo |
| return_date | data (nullable) | Data de devolução |

## 🔗 Endpoints

### Livros

| Método | Rota | Descrição |
|---|---|---|
| GET | `/books` | Lista todos os livros |
| GET | `/books/{id}` | Retorna um livro |
| GET | `/books/available` | Lista apenas livros disponíveis |
| POST | `/books` | Cadastra um livro |
| PUT | `/books/{id}` | Atualiza um livro |
| DELETE | `/books/{id}` | Remove um livro |

**Exemplo — POST /books**
```json
{
    "title": "Clean Code",
    "author": "Robert C. Martin",
    "year": 2008,
    "available": true
}
```

**Resposta — 201 Created**
```json
{
    "id": 1,
    "title": "Clean Code",
    "author": "Robert C. Martin",
    "year": 2008,
    "available": true,
    "created_at": "2026-12-02T18:43:50.027354+00:00"
}
```

### Empréstimos

| Método | Rota | Descrição |
|---|---|---|
| GET | `/loans` | Lista todos os empréstimos |
| GET | `/loans/{id}` | Retorna um empréstimo |
| POST | `/loans` | Registra um empréstimo |
| PUT | `/loans/{id}` | Atualiza um empréstimo / registra devolução |
| DELETE | `/loans/{id}` | Remove um empréstimo |

**Exemplo — POST /loans**
```json
{
    "book_id": 1,
    "person_name": "João da Silva",
    "loan_date": "2026-10-07"
}
```

**Exemplo — PUT /loans/1 (devolução)**
```json
{
    "book_id": 1,
    "person_name": "João da Silva",
    "loan_date": "2026-10-07",
    "return_date": "2026-10-15"
}
```

## 📏 Regras de negócio

- Não é permitido emprestar um livro com `available = false`.
- Não é permitido emprestar um livro inexistente.
- Ao registrar um empréstimo, o livro fica automaticamente indisponível.
- Ao registrar a devolução (`return_date`), o livro volta a ficar disponível.
- `return_date` pode ser `null` enquanto o livro não for devolvido.
- Ao remover um empréstimo em aberto, o livro volta a ficar disponível.
- Datas devem estar no formato `AAAA-MM-DD`.

## 📡 Códigos de status

| Código | Significado |
|---|---|
| 200 | Operação realizada com sucesso |
| 201 | Recurso criado |
| 204 | Recurso removido |
| 400 | Dados inválidos |
| 404 | Recurso não encontrado |
| 405 | Método não permitido |

## 🧪 Testes

Os endpoints podem ser testados com **Postman**, **Insomnia** ou similares, enviando o corpo das requisições como `raw → JSON`.