from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Evento, Inscripcion
from datetime import datetime

eventos_bp = Blueprint('eventos', __name__)

@eventos_bp.route('/cursos')
@login_required
def lista():
    eventos = Evento.query.order_by(Evento.fecha_evento.asc()).all()
    inscripciones = Inscripcion.query.filter_by(usuario_id=current_user.id).all()
    ids_inscritos = [i.evento_id for i in inscripciones]
    return render_template('eventos/lista.html', eventos=eventos, inscritos=ids_inscritos)

@eventos_bp.route('/admin/crear-curso', methods=['GET', 'POST'])
@login_required
def crear():
    if current_user.rol != 'admin':
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('eventos.lista'))
        
    if request.method == 'POST':
        fecha_objeto = datetime.strptime(request.form.get('fecha_evento'), '%Y-%m-%dT%H:%M')
        cupos = int(request.form.get('cupos_maximos'))
        
        nuevo = Evento(
            titulo=request.form.get('titulo').strip(),
            descripcion=request.form.get('descripcion').strip(),
            costo=float(request.form.get('costo')),
            cupos_maximos=cupos,
            cupos_disponibles=cupos,
            tipo=request.form.get('tipo'),
            fecha_evento=fecha_objeto
        )
        db.session.add(nuevo)
        db.session.commit()
        flash('Curso publicado exitosamente.', 'success')
        return redirect(url_for('eventos.lista'))
    return render_template('admin/crear_curso.html')