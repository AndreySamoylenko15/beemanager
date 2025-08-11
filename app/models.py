from . import db
from datetime import datetime

class Hive(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    breed = db.Column(db.String(64))
    year_added = db.Column(db.Integer)
    queen = db.Column(db.String(128))
    status = db.Column(db.String(32), default='active')
    location = db.Column(db.String(128))
    notes = db.Column(db.Text)
    strength = db.Column(db.String(16), default='середня')  # сила сім'ї
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Finance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date)
    kind = db.Column(db.String(8))  # income / expense
    category = db.Column(db.String(64))
    amount = db.Column(db.Float)
    description = db.Column(db.Text)
    hive_id = db.Column(db.Integer, db.ForeignKey('hive.id'), nullable=True)



class Harvest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hive_id = db.Column(db.Integer, db.ForeignKey('hive.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    kg = db.Column(db.Float, nullable=False)
    honey_type = db.Column(db.String(64))
    notes = db.Column(db.Text)

    hive = db.relationship('Hive', backref=db.backref('harvests', lazy=True))

class Treatment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hive_id = db.Column(db.Integer, db.ForeignKey('hive.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    treatment_type = db.Column(db.String(128))  # наприклад: обробка від кліща
    medicine = db.Column(db.String(128))
    notes = db.Column(db.Text)

    hive = db.relationship('Hive', backref=db.backref('treatments', lazy=True))

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    title = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text)
    hive_id = db.Column(db.Integer, db.ForeignKey('hive.id'), nullable=True)  # nullable — задача для всіх/пасіки
    recurring = db.Column(db.Boolean, default=False)
    completed = db.Column(db.Boolean, default=False)

    hive = db.relationship('Hive', backref=db.backref('tasks', lazy=True))
