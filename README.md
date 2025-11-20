# Aplicativo de Controle Financeiro Pessoal

Este é um aplicativo web simples para controle financeiro pessoal, desenvolvido em Python utilizando o micro framework Flask e SQLite como banco de dados.

## 1. Requisitos

Para executar este projeto, você precisará ter instalado:

*   **Python 3.x**
*   **pip** (gerenciador de pacotes do Python)

## 2. Configuração do Ambiente

Siga os passos abaixo para configurar e rodar o aplicativo.

### 2.1. Clonar o Repositório (Simulação)

Assumindo que você está no diretório principal (`/home/ubuntu`), entre na pasta do projeto:

```bash
cd financeiro_pessoal
```

### 2.2. Criar e Ativar o Ambiente Virtual

É altamente recomendável usar um ambiente virtual para isolar as dependências do projeto.

```bash
# Cria o ambiente virtual
python3 -m venv venv

# Ativa o ambiente virtual (Linux/macOS)
source venv/bin/activate

# Ativa o ambiente virtual (Windows - PowerShell)
# .\venv\Scripts\Activate
```

### 2.3. Instalar as Dependências

Com o ambiente virtual ativado, instale as bibliotecas necessárias listadas no `requirements.txt`:

```bash
pip install -r requirements.txt
```

As dependências instaladas são: `Flask`, `Flask-SQLAlchemy` e `Werkzeug`.

## 3. Execução do Aplicativo

### 3.1. Inicializar o Banco de Dados

O Flask-SQLAlchemy utiliza o comando `init-db` que foi criado no `app.py` para gerar o arquivo SQLite (`financeiro.db`) e as tabelas necessárias.

```bash
# Define a variável de ambiente para o Flask
export FLASK_APP=app.py

# Inicializa o banco de dados
flask init-db
```

### 3.2. Rodar o Servidor Web

Com o banco de dados inicializado, você pode iniciar o servidor de desenvolvimento do Flask.

```bash
flask run
```

O aplicativo estará acessível em `http://127.0.0.1:5000/`.

## 4. Funcionalidades

O sistema oferece as seguintes funcionalidades essenciais:

| Funcionalidade | Descrição | Rota |
| :--- | :--- | :--- |
| **Registro de Usuário** | Criação de uma nova conta de usuário. | `/register` |
| **Login/Logout** | Autenticação de usuário. | `/login`, `/logout` |
| **Dashboard (Resumo Mensal)** | Tela principal com resumo de receitas, despesas e saldo do mês atual. | `/` |
| **Registro de Receita** | Formulário para adicionar novas receitas. | `/add/income` |
| **Registro de Despesa** | Formulário para adicionar novas despesas. | `/add/expense` |
| **Gerenciar Categorias** | Criação, edição e exclusão de categorias de transação. | `/categories` |

**Observação:** Ao registrar um novo usuário, categorias padrão são criadas automaticamente para facilitar o uso imediato.
