from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, DateField, SubmitField
from wtforms.validators import DataRequired, Length, Optional, NumberRange

class DonationForm(FlaskForm):
    date_of_payment = DateField('Date of Payment', validators=[DataRequired(message='Date required')])
    payee_name = StringField('Payee Name', validators=[DataRequired(), Length(max=120)])
    address = StringField('Address', validators=[Optional(), Length(max=255)])
    offered_amount = FloatField('Offered Amount', validators=[DataRequired(), NumberRange(min=0)])
    installment1 = FloatField('Installment 1', validators=[Optional(), NumberRange(min=0)])
    installment2 = FloatField('Installment 2', validators=[Optional(), NumberRange(min=0)])
    installment4 = FloatField('Installment 4', validators=[Optional(), NumberRange(min=0)])
    total_amount = FloatField('Total Amount (auto)', validators=[Optional()], render_kw={'readonly': True})
    submit = SubmitField('Save')
