import os
from markdown import Markdown

from django.conf import settings
from django.shortcuts import render

DOCS_DIR = os.path.join(settings.BASE_DIR, 'apidocs/docs')

markdown = Markdown(extensions=[
    'markdown.extensions.toc',
    'markdown.extensions.attr_list',
    'markdown.extensions.fenced_code',
])


def read_docs():
    docs_parts = []

    for filename in sorted(os.listdir(DOCS_DIR)):
        if not filename.endswith('.md'):
            continue
        with open(os.path.join(DOCS_DIR, filename)) as fp:
            docs_parts.append(fp.read().strip())

    return '\n\n'.join(docs_parts)


def render_docs(request):
    html = markdown.convert(read_docs())
    return render(request, 'apidocs/template.html', {
        'toc': markdown.toc,
        'html': html,
    })
