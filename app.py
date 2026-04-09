from flask import Flask
from flask_login import LoginManager
from models import db, Usuario
from routes.auth import auth_bp
from routes.clientes import clientes_bp

app = Flask(__name__)
app.config['SECRET_KEY'] = 'troque-esta-chave-em-producao'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///crm.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'connect_args': {'timeout': 20},
}

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Faça login para acessar esta página.'
login_manager.login_message_category = 'erro'


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(Usuario, int(user_id))


app.register_blueprint(auth_bp)
app.register_blueprint(clientes_bp)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
