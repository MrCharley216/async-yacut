from flask import render_template, redirect

from . import app
from .error_handlers import InvalidAPIUsage
from .models import URLMap
from .forms import URLForm, FileForm
from .yadisk import upload_files_to_yadisk


@app.route('/', methods=('GET', 'POST'))
def index_view():
    form = URLForm()
    new_url = None
    if form.validate_on_submit():
        original_link = form.original_link.data
        short = form.custom_id.data
        try:
            new_url = URLMap.create(
                original=original_link,
                short=short,
                commit=True,
                original_validate=True
            )
        except ValueError as error:
            str_error = str(error)
            if 'короткой ссылки уже существует' in str_error:
                form.custom_id.errors.append(str_error)
            else:
                # Ошибки валидации original_link или пустой ссылки
                form.original_link.errors.append(str_error)
    return render_template('link.html', form=form, new_url=new_url)


@app.route('/files', methods=('GET', 'POST'))
async def add_files_view():
    form = FileForm()
    file_links = []
    if form.validate_on_submit():
        urls = await upload_files_to_yadisk(form.files.data)
        file_links = [{
            'filename': file.filename,
            'short_id': URLMap.create(
                original=original,
                commit=(commit_quantity == len(urls) - 1),
                original_validate=True
            ).get_short_url()
        } for commit_quantity, (file, original) in enumerate(
            zip(form.files.data, urls))]
    return render_template('add_file.html', form=form, files=file_links)


@app.route('/<string:short_id>')
def redirect_view(short_id):
    urlmap = URLMap.query.filter_by(short=short_id).first()
    if urlmap:
        return redirect(urlmap.original)
    raise InvalidAPIUsage('Короткая ссылка не найдена', 404)
