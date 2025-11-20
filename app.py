import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

# Configuração do Aplicativo
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'uma_chave_secreta_muito_segura')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///financeiro.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- Modelos de Dados ---

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    
    transactions = db.relationship('Transaction', backref='user', lazy=True)
    categories = db.relationship('Category', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    
    transactions = db.relationship('Transaction', backref='category', lazy=True)

    def __repr__(self):
        return f'<Category {self.name}>'

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(200), nullable=True)
    date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Coluna para diferenciar Receita e Despesa 
    type = db.Column(db.String(50))

    __mapper_args__ = {
        'polymorphic_identity': 'transaction',
        'polymorphic_on': type
    }

class Income(Transaction):
    __mapper_args__ = {
        'polymorphic_identity': 'income',
    }

class Expense(Transaction):
    __mapper_args__ = {
        'polymorphic_identity': 'expense',
    }

# --- Funções Auxiliares ---

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Você precisa fazer login para acessar esta página.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

# --- Rotas de Autenticação ---

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(email=email).first():
            flash('Este e-mail já está registrado.', 'danger')
            return redirect(url_for('register'))

        new_user = User(name=name, email=email)
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()
        
        # Cria categorias padrão para o novo usuário
        default_categories = [
            Category(user_id=new_user.id, name='Salário'),
            Category(user_id=new_user.id, name='Investimentos'),
            Category(user_id=new_user.id, name='Aluguel'),
            Category(user_id=new_user.id, name='Alimentação'),
            Category(user_id=new_user.id, name='Transporte'),
        ]
        db.session.add_all(default_categories)
        db.session.commit()

        flash('Registro realizado com sucesso! Faça login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            session['user_id'] = user.id
            flash(f'Bem-vindo, {user.name}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('E-mail ou senha inválidos.', 'danger')
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Você saiu da sua conta.', 'info')
    return redirect(url_for('login'))

# --- Rota Principal (Dashboard) ---

@app.route('/')
@login_required
def dashboard():
    user = get_current_user()
    
    # Determinar o mês e ano atual
    today = datetime.now()
    current_month = today.month
    current_year = today.year
    
    # Filtrar transações do mês atual
    start_of_month = datetime(current_year, current_month, 1)
    # O final do mês é o primeiro dia do próximo mês
    if current_month == 12:
        end_of_month = datetime(current_year + 1, 1, 1)
    else:
        end_of_month = datetime(current_year, current_month + 1, 1)

    # Consultas para o resumo mensal
    incomes = Income.query.filter(
        Income.user_id == user.id,
        Income.date >= start_of_month,
        Income.date < end_of_month
    ).all()
    
    expenses = Expense.query.filter(
        Expense.user_id == user.id,
        Expense.date >= start_of_month,
        Expense.date < end_of_month
    ).all()
    
    total_income = sum(i.amount for i in incomes)
    total_expense = sum(e.amount for e in expenses)
    monthly_balance = total_income - total_expense
    
    # Resumo de gastos por categoria (apenas despesas)
    expense_by_category = db.session.query(
        Category.name,
        db.func.sum(Expense.amount)
    ).join(Expense).filter(
        Expense.user_id == user.id,
        Expense.date >= start_of_month,
        Expense.date < end_of_month
    ).group_by(Category.name).order_by(db.func.sum(Expense.amount).desc()).all()

    # Formatar o nome do mês para exibição
    month_name = start_of_month.strftime('%B de %Y').capitalize()

    return render_template('dashboard.html', 
                           month_name=month_name,
                           total_income=total_income,
                           total_expense=total_expense,
                           monthly_balance=monthly_balance,
                           expense_by_category=expense_by_category)

# --- Rotas de Transações (Receita e Despesa) ---

@app.route('/add/<type>', methods=['GET', 'POST'])
@login_required
def add_transaction(type):
    if type not in ['income', 'expense']:
        flash('Tipo de transação inválido.', 'danger')
        return redirect(url_for('dashboard'))

    user = get_current_user()
    categories = Category.query.filter_by(user_id=user.id).all()
    
    # Filtrar categorias relevantes (simplificação: todas as categorias podem ser usadas)
    
    
    if request.method == 'POST':
        try:
            amount = float(request.form.get('amount'))
        except (ValueError, TypeError):
            flash('O valor deve ser um número válido.', 'danger')
            return redirect(url_for('add_transaction', type=type))
            
        description = request.form.get('description')
        category_id = request.form.get('category_id', type=int)
        
        if not amount or not category_id:
            flash('Preencha todos os campos obrigatórios.', 'danger')
            return redirect(url_for('add_transaction', type=type))

        if type == 'income':
            TransactionModel = Income
            flash_msg = 'Receita registrada com sucesso!'
        else:
            TransactionModel = Expense
            flash_msg = 'Despesa registrada com sucesso!'
            
        new_transaction = TransactionModel(
            user_id=user.id,
            category_id=category_id,
            amount=amount,
            description=description
        )
        
        db.session.add(new_transaction)
        db.session.commit()
        flash(flash_msg, 'success')
        return redirect(url_for('dashboard'))

    title = 'Nova Receita' if type == 'income' else 'Nova Despesa'
    return render_template('add_transaction.html', title=title, type=type, categories=categories)

# --- Rotas de Categorias ---

@app.route('/categories', methods=['GET', 'POST'])
@login_required
def manage_categories():
    user = get_current_user()
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add':
            name = request.form.get('name')
            if name:
                # Verifica se a categoria já existe para o usuário
                if Category.query.filter_by(user_id=user.id, name=name).first():
                    flash('Esta categoria já existe.', 'warning')
                else:
                    new_category = Category(user_id=user.id, name=name)
                    db.session.add(new_category)
                    db.session.commit()
                    flash('Categoria adicionada com sucesso!', 'success')
            else:
                flash('O nome da categoria não pode ser vazio.', 'danger')
        
        elif action == 'edit':
            category_id = request.form.get('category_id', type=int)
            new_name = request.form.get('new_name')
            category = Category.query.filter_by(id=category_id, user_id=user.id).first()
            
            if category and new_name:
                category.name = new_name
                db.session.commit()
                flash('Categoria atualizada com sucesso!', 'success')
            else:
                flash('Erro ao atualizar categoria.', 'danger')

        elif action == 'delete':
            category_id = request.form.get('category_id', type=int)
            category = Category.query.filter_by(id=category_id, user_id=user.id).first()
            
            if category:
                # Verificar se há transações associadas
                if Transaction.query.filter_by(category_id=category.id).first():
                    flash('Não é possível excluir a categoria, pois há transações associadas.', 'danger')
                else:
                    db.session.delete(category)
                    db.session.commit()
                    flash('Categoria excluída com sucesso!', 'success')
            else:
                flash('Categoria não encontrada.', 'danger')
                
        return redirect(url_for('manage_categories'))

    categories = Category.query.filter_by(user_id=user.id).order_by(Category.name).all()
    return render_template('manage_categories.html', categories=categories)

# --- Inicialização do Banco de Dados ---

@app.cli.command('init-db')
def init_db():
    """Cria as tabelas do banco de dados."""
    with app.app_context():
        db.create_all()
        print('Banco de dados inicializado com sucesso.')

# --- Execução do Aplicativo ---

if __name__ == '__main__':
    app.run(debug=True)
