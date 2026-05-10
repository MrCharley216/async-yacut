from flask_wtf import FlaskForm
from wtforms import URLField, MultipleFileField, SubmitField, ValidationError
from wtforms.validators import DataRequired, Optional, Length, Regexp

from .yadisk import VALID_SHORT_PATTERN, MAX_CUSTOM_ID_LENGTH

FORBIDDEN_SHORTS = {'files', 'api', 'static'}


class URLForm(FlaskForm):
    original_link = URLField(
        'Длинная ссылка',
        validators=[
            DataRequired(message='Обязательное поле')
        ]
    )
    custom_id = URLField(
        'Ваш вариант короткой ссылки',
        validators=[
            Optional(),
            Length(1, MAX_CUSTOM_ID_LENGTH),
            Regexp(
                VALID_SHORT_PATTERN,
                message='Указано недопустимое имя для короткой ссылки'
            )
        ]
    )
    submit = SubmitField('Создать')

    def validate_custom_id(self, field):
        if field.data and field.data.lower() in FORBIDDEN_SHORTS:
            raise ValidationError(
                'Предложенный вариант короткой ссылки уже существует.'
            )


class FileForm(FlaskForm):
    files = MultipleFileField(
        'Выберите нужные файлы',
        validators=[DataRequired('Обязательное поле')]
    )
    submit = SubmitField('Загрузить')
