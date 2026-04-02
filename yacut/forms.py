from flask_wtf import FlaskForm
from wtforms import URLField, MultipleFileField, SubmitField
from wtforms.validators import DataRequired, Optional, Length


class URLForm(FlaskForm):
    original_link = URLField(
        'Длинная ссылка',
        validators=[
            DataRequired(message='Обязательное поле')
        ]
    )
    custom_id = URLField(
        'Ваш вариант короткой ссылки',
        validators=[Optional(), Length(1, 16)]
    )
    submit = SubmitField('Создать')


class FileForm(FlaskForm):
    files = MultipleFileField(
        'Выберите нужные файлы',
        validators=[DataRequired('Обязательное поле')]
    )
    submit = SubmitField('Загрузить')
