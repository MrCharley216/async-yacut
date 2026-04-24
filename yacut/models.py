from datetime import datetime

from flask import request
from yacut import db

from .utils import get_unique_short_id


class URLMap(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(db.String(), unique=True, nullable=False)
    short = db.Column(db.String(), nullable=True, unique=True, )
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return dict(
            id=self.id,
            original=self.original,
            short=self.short
        )

    def from_dict(self, data):
        for field in ['original', 'short']:
            if field in data:
                setattr(self, field, data[field])

    @classmethod
    def create(cls, original, short=None, commit=True, original_validate=True):
        if not original:
            raise ValueError('Введите полную ссылку.')
        if original_validate:
            if not (
                original.startswith('http://') or
                original.startswith('https://')
            ):
                raise ValueError('Неправильный адрес')
        existing_url = cls.query.filter_by(original=original).first()
        if existing_url:
            return existing_url
        if not short:
            candidate = get_unique_short_id()
            if not cls.query.filter_by(short=candidate).first():
                short = candidate
        else:
            if cls.query.filter_by(short=short).first() or short == 'files':
                raise ValueError(
                    'Предложенный вариант короткой ссылки уже существует.'
                )
        urlmap = cls(original=original, short=short)
        if commit:
            db.session.add(urlmap)
            db.session.commit()
        else:
            db.session.add(urlmap)
        return urlmap

    def get_short_url(self):
        return self.short
