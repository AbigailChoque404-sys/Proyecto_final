from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from app.models import Usuario

class FormularioRegistro(FlaskForm):
    registro_universitario = StringField('Registro Universitario (R.U.)', validators=[DataRequired(), Length(min=4, max=20)])
    nombre_completo = StringField('Nombre Completo', validators=[DataRequired(), Length(min=3, max=100)])
    correo = StringField('Correo Electrónico', validators=[DataRequired(), Email()])
    contrasena = PasswordField('Contraseña', validators=[DataRequired(), Length(min=6)])
    confirmar_contrasena = PasswordField('Confirmar Contraseña', validators=[DataRequired(), EqualTo('contrasena')])
    submit = SubmitField('Registrarse')

    def validate_registro_universitario(self, registro_universitario):
        usuario = Usuario.query.filter_by(registro_universitario=registro_universitario.data.strip()).first()
        if usuario:
            raise ValidationError('Este R.U. ya está registrado.')

    def validate_correo(self, correo):
        usuario = Usuario.query.filter_by(correo=correo.data.strip()).first()
        if usuario:
            raise ValidationError('Este correo electrónico ya está en uso.')

class FormularioLogin(FlaskForm):
    registro_universitario = StringField('Registro Universitario (R.U.)', validators=[DataRequired()])
    contrasena = PasswordField('Contraseña', validators=[DataRequired()])
    submit = SubmitField('Iniciar Sesión')