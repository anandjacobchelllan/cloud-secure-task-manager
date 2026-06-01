from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'secret123'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    user_id = db.Column(db.Integer)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(
            email=email
        ).first()

        if user and check_password_hash(user.password, password):

            session['user'] = user.name
            session['user_id'] = user.id

            return redirect('/dashboard')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        hashed_password = generate_password_hash(password)

        new_user = User(
            name=name,
            email=email,
            password=hashed_password,
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():

    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':

        task_content = request.form['content']

        new_task = Task(
    content=task_content,
    user_id=session['user_id']
)

        db.session.add(new_task)
        db.session.commit()

        return redirect('/dashboard')

    tasks = Task.query.filter_by(
    user_id=session['user_id']
).all()

    return render_template('dashboard.html', tasks=tasks)

@app.route('/delete/<int:id>')
def delete(id):

    task = Task.query.get_or_404(id)

    if task.user_id != session['user_id']:
        return redirect('/dashboard')

    db.session.delete(task)
    db.session.commit()

    return redirect('/dashboard')
@app.route('/complete/<int:id>')
def complete(id):

    task = Task.query.get_or_404(id)

    if task.user_id != session['user_id']:
        return redirect('/dashboard')

    task.completed = not task.completed

    db.session.commit()

    return redirect('/dashboard')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    task = Task.query.get_or_404(id)

    if request.method == 'POST':

        task.content = request.form['content']

        db.session.commit()

        return redirect('/dashboard')

    return render_template('edit.html', task=task)

@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/login')

if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    app.run(debug=True)