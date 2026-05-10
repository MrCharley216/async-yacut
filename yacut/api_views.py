from http import HTTPStatus

from sqlalchemy.exc import IntegrityError
from flask import jsonify, request, url_for

from . import app, db
from .yadisk import VALID_SHORT_PATTERN, MAX_CUSTOM_ID_LENGTH
from .models import URLMap
from .error_handlers import InvalidAPIUsage
from .short_id_generator import get_unique_short_id


@app.route('/api/id/', methods=('POST',))
def add_short_link():
    data = request.get_json(silent=True)
    if data is None:
        raise InvalidAPIUsage('Отсутствует тело запроса', 400)
    if 'url' not in data:
        raise InvalidAPIUsage('"url" является обязательным полем!')
    custom_id = data.get('custom_id') or get_unique_short_id()
    if (len(custom_id) > MAX_CUSTOM_ID_LENGTH or
            not VALID_SHORT_PATTERN.match(custom_id)):
        raise InvalidAPIUsage(
            'Указано недопустимое имя для короткой ссылки',
            400
        )
    original_link = data['url']
    short = custom_id
    try:
        new_url = URLMap.create(
            original=original_link,
            short=short,
            commit=True,
            original_validate=True
        )
    except ValueError:
        db.session.rollback()
        raise InvalidAPIUsage(
            'Предложенный вариант короткой ссылки уже существует.', 400
        )
    return jsonify({'url': new_url.original,
                    'short_link': url_for(
                        'redirect_view',
                        short_id=new_url.short,
                        _external=True
                    )}), 201


@app.route('/api/id/<string:custom_id>/', methods=('GET',))
def get_original_link(custom_id):
    urlmap = URLMap.query.filter_by(short=custom_id).first()
    if not urlmap:
        raise InvalidAPIUsage('Указанный id не найден', 404)
    return jsonify({
        'url': urlmap.original,
    }), HTTPStatus.OK