from flask import Blueprint, render_template, request, redirect, url_for
from . import db
from .models import Hive, Finance
from datetime import datetime
from .models import Hive, Finance, Harvest, Treatment, Task
from flask import render_template, Response
import csv
import io

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    hives_count = Hive.query.count()
    finances = Finance.query.all()
    balance = sum(f.amount if f.kind == 'income' else -f.amount for f in finances)
    return render_template('index.html', hives_count=hives_count, balance=balance)

@bp.route('/hives', methods=['GET', 'POST'])
def hives():
    if request.method == 'POST':
        name = request.form['name']
        breed = request.form.get('breed')
        year_added = request.form.get('year_added')
        queen = request.form.get('queen')
        strength = request.form.get('strength', 'середня')
        hive = Hive(name=name, breed=breed, year_added=year_added, queen=queen, strength=strength)
        db.session.add(hive)
        db.session.commit()
        return redirect(url_for('main.hives'))
    all_hives = Hive.query.all()
    return render_template('hives.html', hives=all_hives)

@bp.route('/finances', methods=['GET', 'POST'])
def finances():
    if request.method == 'POST':
        date = datetime.strptime(request.form['date'], "%Y-%m-%d").date()
        kind = request.form['kind']
        category = request.form['category']
        amount = float(request.form['amount'])
        description = request.form.get('description')
        finance = Finance(date=date, kind=kind, category=category, amount=amount, description=description)
        db.session.add(finance)
        db.session.commit()
        return redirect(url_for('main.finances'))
    all_finances = Finance.query.order_by(Finance.date.desc()).all()
    return render_template('finances.html', finances=all_finances)

@bp.route('/hives/edit/<int:hive_id>', methods=['GET', 'POST'])
def edit_hive(hive_id):
    hive = Hive.query.get_or_404(hive_id)
    hive.strength = request.form.get('strength', 'середня')

    if request.method == 'POST':
        hive.name = request.form['name']
        hive.breed = request.form.get('breed')
        hive.year_added = request.form.get('year_added')
        hive.queen = request.form.get('queen')
        hive.status = request.form.get('status')
        hive.location = request.form.get('location')
        hive.notes = request.form.get('notes')
        db.session.commit()
        return redirect(url_for('main.hives'))
    return render_template('edit_hive.html', hive=hive)

@bp.route('/hives/delete/<int:hive_id>', methods=['POST'])
def delete_hive(hive_id):
    hive = Hive.query.get_or_404(hive_id)
    db.session.delete(hive)
    db.session.commit()
    return redirect(url_for('main.hives'))

@bp.route('/harvests')
def harvests():
    all_harvests = Harvest.query.order_by(Harvest.date.desc()).all()
    return render_template('harvests.html', harvests=all_harvests)

@bp.route('/harvests/add', methods=['GET', 'POST'])
def add_harvest():
    if request.method == 'POST':
        hive_id = int(request.form['hive_id'])
        date_val = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
        kg = float(request.form['kg'])
        honey_type = request.form.get('honey_type')
        notes = request.form.get('notes')
        h = Harvest(hive_id=hive_id, date=date_val, kg=kg, honey_type=honey_type, notes=notes)
        db.session.add(h)
        db.session.commit()
        return redirect(url_for('main.harvests'))

    hives = Hive.query.all()
    return render_template('add_harvest.html', hives=hives)


@bp.route('/treatments')
def treatments():
    all_treatments = Treatment.query.order_by(Treatment.date.desc()).all()
    return render_template('treatments.html', treatments=all_treatments)

@bp.route('/treatments/add', methods=['GET','POST'])
def add_treatment():
    if request.method == 'POST':
        hive_id = int(request.form['hive_id'])
        date_val = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
        treatment_type = request.form.get('treatment_type')
        medicine = request.form.get('medicine')
        notes = request.form.get('notes')
        t = Treatment(hive_id=hive_id, date=date_val, treatment_type=treatment_type, medicine=medicine, notes=notes)
        db.session.add(t)
        db.session.commit()
        return redirect(url_for('main.treatments'))
    hives = Hive.query.all()
    return render_template('add_treatment.html', hives=hives)


@bp.route('/tasks')
def tasks():
    # опціонально: фільтр за датою/статусом
    all_tasks = Task.query.order_by(Task.date.asc()).all()
    return render_template('tasks.html', tasks=all_tasks)

@bp.route('/tasks/add', methods=['GET','POST'])
def add_task():
    if request.method == 'POST':
        date_val = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
        title = request.form['title']
        description = request.form.get('description')
        hive_id = request.form.get('hive_id')
        hive_id = int(hive_id) if hive_id else None
        recurring = bool(request.form.get('recurring'))
        t = Task(date=date_val, title=title, description=description, hive_id=hive_id, recurring=recurring)
        db.session.add(t)
        db.session.commit()
        return redirect(url_for('main.tasks'))
    hives = Hive.query.all()
    return render_template('add_task.html', hives=hives)

@bp.route('/tasks/complete/<int:task_id>', methods=['POST'])
def complete_task(task_id):
    t = Task.query.get_or_404(task_id)
    t.completed = not t.completed
    db.session.commit()
    return redirect(url_for('main.tasks'))

@bp.route('/tasks/delete/<int:task_id>', methods=['POST'])
def delete_task(task_id):
    t = Task.query.get_or_404(task_id)
    db.session.delete(t)
    db.session.commit()
    return redirect(url_for('main.tasks'))


@bp.route('/report')
def report():
    # Вибірка всіх вуликів для форми фільтрації
    hives = Hive.query.all()

    # Отримуємо параметри фільтрації з GET-запиту
    start_date_str = request.args.get('start_date')
    end_date_str = request.args.get('end_date')
    hive_id = request.args.get('hive_id')

    # Початковий запит по збору меду
    query = Harvest.query

    # Фільтруємо по датах, якщо вказані
    if start_date_str:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        query = query.filter(Harvest.date >= start_date)
    if end_date_str:
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        query = query.filter(Harvest.date <= end_date)

    # Фільтр по вулику
    if hive_id and hive_id.isdigit():
        query = query.filter(Harvest.hive_id == int(hive_id))

    harvests = query.order_by(Harvest.date.desc()).all()

    # Формуємо список словників для шаблону
    data = []
    total_honey = 0
    for h in harvests:
        honey_kg = h.kg if h.kg else 0
        total_honey += honey_kg
        data.append({
            'id': h.id,
            'name': h.hive.name if h.hive else 'Без назви',
            'мед_кг': honey_kg,
            'продаж_грн': 0  # тут можна пізніше додати ціну продажу, якщо є
        })

    average_honey = total_honey / len(harvests) if harvests else 0

    return render_template('report.html', data=data, hives=hives,
                           total_honey=total_honey, average_honey=average_honey)


@bp.route('/export_csv')
def export_csv():
    harvests = Harvest.query.order_by(Harvest.date.desc()).all()
    
    output = io.StringIO()
    fieldnames = ['id', 'hive_id', 'date', 'kg', 'honey_type', 'notes']
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    
    for h in harvests:
        writer.writerow({
            'id': h.id,
            'hive_id': h.hive_id,
            'date': h.date.strftime('%Y-%m-%d') if h.date else '',
            'kg': h.kg,
            'honey_type': h.honey_type or '',
            'notes': h.notes or ''
        })
    
    csv_data = output.getvalue()
    output.close()
    
    return Response(
        csv_data,
        mimetype='text/csv',
        headers={"Content-Disposition": "attachment;filename=harvests_report.csv"}
    )

  