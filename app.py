from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///skills.db'
app.config['SECRET_KEY'] = 'dev'
db = SQLAlchemy(app)

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    skills = db.relationship('EmployeeSkill', backref='employee', lazy=True)

class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    employee_skills = db.relationship('EmployeeSkill', backref='skill', lazy=True)

class EmployeeSkill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skill.id'), nullable=False)
    level = db.Column(db.Integer, default=0)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/employees', methods=['GET', 'POST'])
def employees():
    if request.method == 'POST':
        name = request.form.get('name')
        if name:
            new_employee = Employee(name=name)
            db.session.add(new_employee)
            db.session.commit()
            return redirect(url_for('employees'))
    
    employees = Employee.query.all()
    return render_template('employees.html', employees=employees)

@app.route('/skills', methods=['GET', 'POST'])
def skills():
    if request.method == 'POST':
        name = request.form.get('name')
        if name:
            # Check if skill exists
            existing = Skill.query.filter_by(name=name).first()
            if not existing:
                new_skill = Skill(name=name)
                db.session.add(new_skill)
                db.session.commit()
            return redirect(url_for('skills'))

    skills = Skill.query.all()
    return render_template('skills.html', skills=skills)

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        employee_id = request.form.get('employee_id')
        skill_ids = request.form.getlist('skill_id')
        
        if employee_id and skill_ids:
            for skill_id in skill_ids:
                # Check if already assigned
                existing = EmployeeSkill.query.filter_by(employee_id=employee_id, skill_id=skill_id).first()
                if not existing:
                    # Default level 0
                    new_assignment = EmployeeSkill(employee_id=employee_id, skill_id=skill_id, level=0)
                    db.session.add(new_assignment)
            db.session.commit()
            return redirect(url_for('admin', employee_id=employee_id))
            
    # Filter by selected employee to show their skills
    selected_employee_id = request.args.get('employee_id')
    selected_employee = None
    current_skills = []
    
    if selected_employee_id:
        selected_employee = db.session.get(Employee, selected_employee_id)
        if selected_employee:
            current_skills = EmployeeSkill.query.filter_by(employee_id=selected_employee_id).all()

    employees = Employee.query.all()
    all_skills = Skill.query.all()
    
    return render_template('admin.html', 
                           employees=employees, 
                           skills=all_skills, 
                           selected_employee=selected_employee,
                           current_skills=current_skills)

@app.route('/update_skill_level', methods=['POST'])
def update_skill_level():
    employee_skill_id = request.form.get('employee_skill_id')
    new_level = request.form.get('level')
    employee_id = request.form.get('employee_id')
    
    if employee_skill_id and new_level:
        emp_skill = db.session.get(EmployeeSkill, employee_skill_id)
        if emp_skill:
            emp_skill.level = int(new_level)
            db.session.commit()
            
    return redirect(url_for('admin', employee_id=employee_id))

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
