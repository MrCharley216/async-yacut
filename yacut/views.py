import string
import random

from flask import render_template, flash

from . import app, db
from .models import URLMap
from .forms import URLForm, FileForm
from .yadisk import upload_files_to_yadisk


def get_unique_short_id(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))


@app.route('/', methods=['GET', 'POST'])
def index_view():
    form = URLForm()
    if form.validate_on_submit():
        original_link = form.original_link.data
        existing_url = URLMap.query.filter_by(original=original_link).first()
        # if existing_url is not None:
        #     flash(
        #         f'Ваша новая ссылка готова: '
        #         f'http://yacut.ru/{existing_url.short}'
        #     )
        if existing_url:
            flash(f'Имя {existing_url.short} уже занято для этой ссылки.')
            return render_template('link.html', form=form)
        short_id = get_unique_short_id()
        new_url = URLMap(
            original=form.original_link.data,
            short=short_id
        )
        db.session.add(new_url)
        db.session.commit()
        flash(f'Ваша новая ссылка готова: http://yacut.ru/{new_url.short}')
    return render_template('link.html', form=form)


uploaded_files = []


@app.route('/files', methods=['GET', 'POST'])
async def add_files_view():
    form = FileForm()
    if form.validate_on_submit():
        urls = await upload_files_to_yadisk(form.files.data)
        for file_data, url in zip(form.files.data, urls):
            filename = file_data.filename
            short_id = f'http://127.0.0.1:5000/{get_unique_short_id()}'
        uploaded_files.append({'filename': filename, 'short_id': short_id})

    return render_template('add_file.html', form=form, files=uploaded_files)
