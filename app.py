from flask import Flask, render_template, flash, url_for, redirect
from flask_login import LoginManager, UserMixin, login_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, PasswordField, IntegerField
from wtforms.validators import DataRequired, Length, Email, EqualTo

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///sqlite3.db'

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return data.query.get(int(user_id))

class data(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True, nullable=False, unique=True)
    username = db.Column(db.String, nullable=False)
    email = db.Column(db.String, nullable=False, unique=True)
    password = db.Column(db.String, nullable=False)

class User_registerForm(FlaskForm):
    id = IntegerField('ID', validators=[DataRequired()])
    username = StringField('Username', validators=[DataRequired(), Length(5, 10)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm_password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Sign Up')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

@app.route('/home')
@login_required
def home():
    return render_template('home.html', form=current_user)

@app.route('/')
@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = User_registerForm()
    if form.validate_on_submit():
        existing_user = data.query.filter_by(username=form.username.data).first()
        existing_email = data.query.filter_by(email=form.email.data).first()
        if existing_user or existing_email:
            flash("use another username and email, it already exists")
            return redirect(url_for('register'))

        new_user = data(
            id=form.id.data,
            username=form.username.data,
            email=form.email.data,
            password=form.password.data
        )
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        flash("your account is created")
        return redirect(url_for('home'))

    return render_template('registration.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        email2 = data.query.filter_by(email=form.email.data).first()
        if email2 and email2.password == form.password.data:
            login_user(email2)
            flash("thanks for coming again")
            return redirect(url_for('home'))
        flash("you don't have an account or wrong password, please create one to login")
        return redirect(url_for('register'))

    return render_template('login.html', form=form)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)