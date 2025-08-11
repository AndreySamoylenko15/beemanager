from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'change-this'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///beemanager.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    from . import routes
    app.register_blueprint(routes.bp)

    with app.app_context():
        if not os.path.exists('beemanager.db'):
            db.create_all()

    return app
