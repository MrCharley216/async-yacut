from http import HTTPStatus

from sqlalchemy.exc import IntegrityError
from flask import jsonify, request
import re

from . import app, db
from .models import URLMap
from .error_handlers import InvalidAPIUsage
from .utils import get_unique_short_id


VALID_SHORT_PATTERN = re.compile(r'^[A-Za-z0-9]+$')
MAX_CUSTOM_ID_LENGTH = 16


@app.route('/api/id/', methods=['POST'])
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
    urlmap = URLMap()
    urlmap.original = data.get('url')
    urlmap.short = custom_id
    urlmap.from_dict(data)
    try:
        db.session.add(urlmap)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise InvalidAPIUsage(
            'Предложенный вариант короткой ссылки уже существует.', 400
        )
    return jsonify({'url': urlmap.original,
                    'short_link': f'http://localhost/{urlmap.short}'}), 201


@app.route('/api/id/<string:custom_id>/', methods=['GET'])
def get_original_link(custom_id):
    urlmap = URLMap.query.filter_by(short=custom_id).first()
    if not urlmap:
        raise InvalidAPIUsage('Указанный id не найден', 404)
    return jsonify({
        'url': urlmap.original,
    }), HTTPStatus.OK