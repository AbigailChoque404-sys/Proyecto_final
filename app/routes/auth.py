from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models import Usuario
from app.forms import FormularioRegistro, FormularioLogin

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('eventos.lista'))
    form = FormularioLogin()
    if form.validate_on_submit():
        usuario = Usuario.query.filter_by(registro_universitario=form.registro_universitario.data.strip()).first()
        if usuario and check_password_hash(usuario.contrasena, form.contrasena.data):
            login_user(usuario)
            flash(f'¡Bienvenido, {usuario.nombre_completo}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('eventos.lista'))
        else:
            flash('R.U. o contraseña incorrectos.', 'danger')
    return render_template('auth/login.html', form=form)

@auth_bp.route('/registro', methods=['GET', 'POST'])
def registro():
    if current_user.is_authenticated:
        return redirect(url_for('eventos.lista'))
    form = FormularioRegistro()
    if form.validate_on_submit():
        hash_pass = generate_password_hash(form.contrasena.data)
        nuevo_usuario = Usuario(
            registro_universitario=form.registro_universitario.data.strip(),
            nombre_completo=form.nombre_completo.data.strip(),
            correo=form.correo.data.strip(),
            contrasena=hash_pass,
            rol='estudiante'
        )
        db.session.add(nuevo_usuario)
        db.session.commit()
        flash('Registro exitoso. Ya puedes iniciar sesión.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('auth/registro.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Sesión cerrada.', 'info')
    return redirect(url_for('auth.login'))