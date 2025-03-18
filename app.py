from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from datetime import date
db=SQLAlchemy()

app=None

def create_app():
    app=Flask(__name__)
    app.debug=True
    app.config["SQLALCHEMY_DATABASE_URI"]="sqlite:///dataset.sqlite3"
    db.init_app(app)
    app.app_context().push()
    return app

app=create_app()
from application.controllers import *

if __name__=="__main__":
    app.run()

