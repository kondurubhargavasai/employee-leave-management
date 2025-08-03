from flask import Blueprint, render_template, render_template_string, make_response, redirect, url_for, flash, request, send_file, abort
from weasyprint import HTML
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from .models import User, LeaveRequest, db
from .forms import LoginForm, LeaveForm
from . import db, login_manager
from datetime import datetime, timedelta
import pandas as pd
import io
from io import BytesIO

main = Blueprint('main', __name__)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@main.route('/')
def index():
    return redirect(url_for('main.login'))

@main.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash('Login successful.', 'success')
            if user.role == 'Admin':
                return redirect(url_for('main.admin_dashboard'))
            elif user.role == 'Manager':
                return redirect(url_for('main.manager_dashboard'))
            else:
                return redirect(url_for('main.employee_dashboard'))
        flash('Invalid credentials', 'danger')
    return render_template('login.html', form=form)

@main.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.login'))

@main.route('/employee', methods=['GET', 'POST'])
@login_required
def employee_dashboard():
    if current_user.role != 'Employee':
        return redirect(url_for('main.login'))
    form = LeaveForm()
    if form.validate_on_submit():
        leave = LeaveRequest(
            employee_id=current_user.id,
            start_date=form.start_date.data,
            end_date=form.end_date.data,
            reason=form.reason.data
        )
        db.session.add(leave)
        db.session.commit()
        flash('Leave request submitted.', 'success')
        return redirect(url_for('main.employee_dashboard'))

    leaves = LeaveRequest.query.filter_by(employee_id=current_user.id).all()
    return render_template('employee_dashboard.html', form=form, leaves=leaves)

@main.route('/manager')
@login_required
def manager_dashboard():
    if current_user.role != 'Manager':
        return redirect(url_for('main.login'))
    leaves = LeaveRequest.query.order_by(LeaveRequest.submitted_at.desc()).all()
    return render_template('manager_dashboard.html', leaves=leaves)

@main.route('/manager/approve/<int:leave_id>')
@login_required
def approve_leave(leave_id):
    if current_user.role != 'Manager':
        return redirect(url_for('main.login'))
    leave = LeaveRequest.query.get_or_404(leave_id)
    leave.status = 'Approved'
    db.session.commit()
    flash('Leave approved.', 'success')
    return redirect(url_for('main.manager_dashboard'))

@main.route('/manager/reject/<int:leave_id>')
@login_required
def reject_leave(leave_id):
    if current_user.role != 'Manager':
        return redirect(url_for('main.login'))
    leave = LeaveRequest.query.get_or_404(leave_id)
    leave.status = 'Rejected'
    db.session.commit()
    flash('Leave rejected.', 'warning')
    return redirect(url_for('main.manager_dashboard'))

@main.route('/manager/download/pdf')
@login_required
def download_manager_pdf():
    if current_user.role != 'Manager':
        abort(403)
    leaves = LeaveRequest.query.order_by(LeaveRequest.submitted_at.desc()).all()
    html_string = render_template('pdf_template.html', leaves=leaves)
    pdf_file = io.BytesIO()
    HTML(string=html_string).write_pdf(pdf_file)
    pdf_file.seek(0)
    return send_file(pdf_file, mimetype='application/pdf', as_attachment=True, download_name='leave_report_manager.pdf')

@main.route('/admin')
@login_required
def admin_dashboard():
    if current_user.role != 'Admin':
        return redirect(url_for('main.login'))
    users = User.query.all()
    leaves = LeaveRequest.query.all()
    return render_template('admin_dashboard.html', users=users, leaves=leaves)

@main.route('/admin/download/csv')
@login_required
def download_csv():
    if current_user.role != 'Admin':
        abort(403)
    data = LeaveRequest.query.all()
    df = pd.DataFrame([{
        'Employee': leave.employee.username,
        'Start Date': leave.start_date,
        'End Date': leave.end_date,
        'Reason': leave.reason,
        'Status': leave.status,
        'Submitted At': leave.submitted_at
    } for leave in data])
    csv_io = io.StringIO()
    df.to_csv(csv_io, index=False)
    csv_io.seek(0)
    return send_file(io.BytesIO(csv_io.getvalue().encode()), mimetype='text/csv', as_attachment=True, download_name='leave_report.csv')

@main.route('/admin/download/pdf')
@login_required
def download_pdf():
    if current_user.role != 'Admin':
        abort(403)
    data = LeaveRequest.query.all()
    html_string = render_template('pdf_template.html', leaves=data)
    pdf_file = io.BytesIO()
    HTML(string=html_string).write_pdf(pdf_file)
    pdf_file.seek(0)
    return send_file(pdf_file, mimetype='application/pdf', as_attachment=True, download_name='leave_report.pdf')

@main.route('/manager/download/pdf/last-week')
@login_required
def download_pdf_last_week():
    if current_user.role != 'Manager':
        abort(403)
    one_week_ago = datetime.utcnow() - timedelta(days=7)
    leaves = LeaveRequest.query.filter(LeaveRequest.submitted_at >= one_week_ago).all()
    html_string = render_template('pdf_template.html', leaves=leaves)
    pdf = HTML(string=html_string).write_pdf()
    return send_file(io.BytesIO(pdf), mimetype='application/pdf', as_attachment=True, download_name='last_week_leave_report.pdf')

@main.route('/manager/download/pdf/last-month')
@login_required
def download_pdf_last_month():
    if current_user.role != 'Manager':
        abort(403)
    one_month_ago = datetime.utcnow() - timedelta(days=30)
    leaves = LeaveRequest.query.filter(LeaveRequest.submitted_at >= one_month_ago).all()
    html_string = render_template('pdf_template.html', leaves=leaves)
    pdf = HTML(string=html_string).write_pdf()
    return send_file(io.BytesIO(pdf), mimetype='application/pdf', as_attachment=True, download_name='last_month_leave_report.pdf')

@main.route('/register', methods=['GET', 'POST'])
@login_required
def register():
    if current_user.role != 'Admin':
        flash('Only Admins can register users.', 'danger')
        return redirect(url_for('main.index'))
    from .forms import RegisterForm
    form = RegisterForm()
    if form.validate_on_submit():
        hashed_password = generate_password_hash(form.password.data)
        new_user = User(username=form.username.data, password=hashed_password, role=form.role.data)
        db.session.add(new_user)
        db.session.commit()
        flash('User registered successfully.', 'success')
        return redirect(url_for('main.admin_dashboard'))
    return render_template('register.html', form=form)

@main.route("/test-pdf")
def test_pdf():
    html_template = """
    <!DOCTYPE html>
    <html>
    <head><title>Test PDF</title></head>
    <body>
        <h1>This is a test PDF</h1>
        <p>If you can read this in a PDF, WeasyPrint is working!</p>
    </body>
    </html>
    """
    html = HTML(string=html_template)
    pdf = html.write_pdf()
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=test.pdf'
    return response
