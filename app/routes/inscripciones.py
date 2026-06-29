from flask import Blueprint, render_template, redirect, url_for, flash, request
from app.models import Evento, Inscripcion, Usuario
from datetime import datetime
from app import db
from flask_login import login_required, current_user

inscripciones_bp = Blueprint('inscripciones', __name__)

# --- RUTA DE INSCRIPCIÓN DEL ESTUDIANTE ---
@inscripciones_bp.route('/inscribir/<int:evento_id>', methods=['POST'])
@login_required
def inscribir(evento_id):
    evento = Evento.query.get_or_404(evento_id)
    existente = Inscripcion.query.filter_by(usuario_id=current_user.id, evento_id=evento.id).first()
    if existente:
        flash('Ya estás pre-inscrito en este curso.', 'warning')
        return redirect(url_for('eventos.lista'))
        
    if evento.cupos_disponibles <= 0:
        flash('Cupos agotados.', 'danger')
        return redirect(url_for('eventos.lista'))
        
    nueva = Inscripcion(usuario_id=current_user.id, evento_id=evento.id, estado_pago='Pendiente')
    evento.cupos_disponibles -= 1
    db.session.add(nueva)
    db.session.commit()
    
    flash('Pre-inscripción realizada. Pasa por el Centro de Estudiantes para pagar.', 'success')
    return redirect(url_for('inscripciones.ver_recibo', inscripcion_id=nueva.id))

@inscripciones_bp.route('/recibo/<int:inscripcion_id>')
@login_required
def ver_recibo(inscripcion_id):
    inscripcion = Inscripcion.query.get_or_404(inscripcion_id)
    if inscripcion.usuario_id != current_user.id and current_user.rol != 'admin':
        flash('Permiso denegado.', 'danger')
        return redirect(url_for('eventos.lista'))
    return render_template('inscripciones/recibo.html', inscripcion=inscripcion)


# --- NUEVA VENTANILLA DE CAJA MEJORADA (Muestra la lista global) ---
@inscripciones_bp.route('/admin/verificar-recibo', methods=['GET', 'POST'])
@login_required
def verificar_recibo():
    if current_user.rol != 'admin':
        flash('Acceso denegado.', 'danger')
        return redirect(url_for('eventos.lista'))
    
    inscripcion_buscada = None
    if request.method == 'POST':
        codigo = request.form.get('codigo_recibo').strip().upper()
        inscripcion_buscada = Inscripcion.query.filter_by(codigo_recibo=codigo).first()
        if not inscripcion_buscada:
            flash('El código ingresado no existe.', 'danger')
            
    # Traer TODAS las inscripciones del sistema para listarlas en la tabla inferior
    # Ordenamos para que los 'Pendiente' salgan primero
    todas_las_inscripciones = Inscripcion.query.order_by(Inscripcion.estado_pago.desc(), Inscripcion.fecha_inscripcion.desc()).all()
    
    return render_template('admin/verificar.html', 
                           inscripcion=inscripcion_buscada, 
                           todas_las_inscripciones=todas_las_inscripciones)


# --- NUEVA RUTA: HISTORIAL DE INSCRITOS POR CURSO Y REPORTE PDF ---
@inscripciones_bp.route('/admin/curso/<int:evento_id>/historial')
@login_required
def historial_curso(evento_id):
    if current_user.rol != 'admin':
        flash('Acceso denegado.', 'danger')
        return redirect(url_for('eventos.lista'))
        
    curso = Evento.query.get_or_404(evento_id)
    # Filtrar inscripciones asociadas a este curso específico
    inscritos_curso = Inscripcion.query.filter_by(evento_id=curso.id).all()
    
    # Si añaden el parámetro ?export=pdf en la URL, renderiza la vista limpia de impresión
    export_pdf = request.args.get('export') == 'pdf'
    if export_pdf:
        return render_template('admin/reporte_pdf.html', curso=curso, inscritos=inscritos_curso)
        
    return render_template('admin/historial_curso.html', curso=curso, inscritos=inscritos_curso)


@inscripciones_bp.route('/admin/confirmar-pago/<int:inscripcion_id>', methods=['POST'])
@login_required
def confirmar_pago(inscripcion_id):
    if current_user.rol != 'admin':
        flash('Acceso denegado.', 'danger')
        return redirect(url_for('eventos.lista'))
    inscripcion = Inscripcion.query.get_or_404(inscripcion_id)
    inscripcion.estado_pago = 'Pagado'
    inscripcion.fecha_pago = datetime.utcnow()
    db.session.commit()
    flash('Pago confirmado y cupo asegurado.', 'success')
    return redirect(url_for('inscripciones.verificar_recibo'))