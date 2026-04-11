# CRM Clientes

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0.3-black?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-banco%20de%20dados-003B57?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/Licença-MIT-green)
![Status](https://img.shields.io/badge/Status-Em%20desenvolvimento-yellow)

Aplicação web simples de CRM (Customer Relationship Management) para gerenciamento de clientes e anotações de vendas.

## Funcionalidades

- Cadastro e login de vendedores
- Cada vendedor vê apenas seus próprios clientes
- Cadastro, edição e exclusão de clientes
- Anotações por cliente com data personalizada
- Exclusão de anotações individuais

## Ferramentas Usadas

- Python 3
- Flask
- Flask-SQLAlchemy (SQLite)
- Flask-Login
- Jinja2

## Instalação

**1. Clone o repositório:**
```bash
git clone https://github.com/PeterMTPS/crm-clientes.git
cd crm-clientes
```

**2. Crie e ative o ambiente virtual (se precisar):**
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

**3. Instale as dependências:**
```bash
pip install -r requirements.txt
```

**4. Inicie a aplicação:**
```bash
python3 app.py
```

Acesse em: http://localhost:5000

## Banco de Dados

O SQLite é gerado automaticamente em `instance/crm.db` na primeira execução.

| Tabela     | Campos                                                                                   |
|------------|------------------------------------------------------------------------------------------|
| usuarios   | id, nome, email, senha (hash)                                                            |
| clientes   | id, nome, cnpj, telefone, email, rua, numero, bairro, cidade, estado, cep, usuario_id    |
| vendas     | id, data, cliente_id                                                                     |