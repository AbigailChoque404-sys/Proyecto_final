from datetime import datetime
import uuid
from flask_login import UserMixin
from app import db

class Usuario(db.Model, UserMixin):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    registro_universitario = db.Column(db.String(20), unique=True, nullable=False)
    nombre_completo = db.Column(db.String(100), nullable=False)
    correo = db.Column(db.String(120), unique=True, nullable=False)
    contrasena = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.String(20), default='estudiante') # 'estudiante' o 'admin'
    
    inscripciones = db.relationship('Inscripcion', backref='estudiante', lazy=True)

class Evento(db.Model):
    __tablename__ = 'eventos'
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(150), nullable=False)
    tipo = db.Column(db.String(50), nullable=False) # 'Curso', 'Seminario', 'Taller'
    descripcion = db.Column(db.Text, nullable=True)
    fecha_evento = db.Column(db.DateTime, nullable=False)
    cupos_maximos = db.Column(db.Integer, nullable=False)
    cupos_disponibles = db.Column(db.Integer, nullable=False)
    costo = db.Column(db.Numeric(10, 2), default=0.00)
    activo = db.Column(db.Boolean, default=True)

class Inscripcion(db.Model):
    __tablename__ = 'inscripciones'
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    evento_id = db.Column(db.Integer, db.ForeignKey('eventos.id'), nullable=False)
    fecha_inscripcion = db.Column(db.DateTime, default=datetime.utcnow)
    
    codigo_recibo = db.Column(db.String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4())[:8].upper())
    estado_pago = db.Column(db.String(20), default='Pendiente') # 'Pendiente', 'Pagado'
    fecha_pago = db.Column(db.DateTime, nullable=True)
    
    evento = db.relationship('Evento')