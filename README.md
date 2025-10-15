# Sistema de Autenticação de Usuários

Sistema de autenticação simplificado com área administrativa completa, desenvolvido em Django com Tailwind CSS.

## Funcionalidades

### **Para Usuários**
-  Login e registro
-  Dashboard personalizado
-  Edição de perfil
-  Sistema de permissões

### **Para Super Usuários (Admin)**
-  Painel administrativo completo
-  Gerenciamento de usuários
-  Sistema de permissões fictícias
-  Logs de acesso em tempo real
-  Estatísticas do sistema

## 🛠️ Tecnologias

- **Django 4.2.7** - Framework web
- **Tailwind CSS** - Framework CSS
- **MySQL** - Banco de dados
- **PyMySQL** - Driver MySQL

## 📦 Instalação

### 1. **Instalar Dependências**
```bash
pip install -r requirements.txt
```

### 2. **Configurar Banco de Dados**
Edite o arquivo `.env` com suas configurações:
```env
SECRET_KEY=sua-chave-secreta-aqui
DEBUG=True
DB_NAME=auth_system_db
DB_USER=root
DB_PASSWORD=sua-senha
DB_HOST=localhost
DB_PORT=3306
```

### 3. **Executar Migrações**
```bash
python manage.py migrate
```

### 4. **Criar Super Usuário**
```bash
python manage.py createsuperuser
```

### 5. **Executar o Servidor**
```bash
python manage.py runserver
```

## 🔧 Configuração

### **Banco de Dados**
Execute o script SQL em `database/01_create_database.sql` para criar o banco:
```sql
CREATE DATABASE IF NOT EXISTS auth_system_db;
```

### **Variáveis de Ambiente**
Crie um arquivo `.env` na raiz do projeto com suas configurações.

