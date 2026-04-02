from flask import jsonify, request

from . import app, db
from .models import URLMap
from .error_handlers import InvalidAPIUsage
from .views import get_unique_short_id


@app.route('/api/id', methods=['POST'])
def add_short_link():
    data = request.get_json()
    if 'original' not in data:
        raise InvalidAPIUsage('Не добавлен оригинал ссылки!')
    if 'short' not in data:
        custom_id = get_unique_short_id()
    urlmap = URLMap()
    urlmap.original = data.get('original')
    urlmap.short = custom_id
    urlmap.from_dict(data)
    db.session.add(urlmap)
    db.session.commit()
    return jsonify({})


@app.route('/api/id/<string:custom_id>', methods=['GET'])
def get_original_link(custom_id):
    urlmap = URLMap.query.filter_by(short=custom_id).first()
    if not urlmap:
        return InvalidAPIUsage('Такой записи нет в базе.')
    return jsonify()