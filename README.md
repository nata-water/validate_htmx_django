* 趣味でhtmxを試す。

![イメージ](_image/img.png)


* Djangoプロジェクトを作成する

```shell
mkdir validate_htmx_django
cd validate_htmx_django
uvx --from django django-admin.exe startproject conf .
```

* uvでパッケージ管理を行うための設定
  * `--bare`オプションで、pyproject.tomlのみを作成
  * その後、pinでPython 3.13を指定
  * 今回の記事ではDB永続化までいかないかもしれないが
    * DjangoとPostgreSQL用のDB接続ライブラリをインストール

```shell
uv init --bare ; uv python pin 3.13
uv add django psycopg[binary]
uv add --group dev ruff
```


* 適当にdocker compose用の`compose.yaml`を作成する
  * まだDBは触らないけど……

```yaml
services:
  db:
    image: postgres:18
    ports:
      - "5432:5432"
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_DB=postgres
      - POSTGRES_PASSWORD=postgres
    volumes:
      - db_volume:/var/lib/postgresql

volumes:
  db_volume:
```

* `settings.py`の開発用(`local.py`)を作成する

```python
import os
from conf.settings import *


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": os.environ.get("DB_HOST", "localhost"),
        "NAME": os.environ.get("DB_NAME", "postgres"),
        "USER": os.environ.get("DB_USER", "postgres"),
        "PASSWORD": os.environ.get("DB_PASSWORD", "postgres"),
    }
}


```

* Djangoアプリを作成する

```shell
# 名前に特に意味はない
python manage.py startapp dqw
```

* `settings.py`にアプリを追加する

```python
INSTALLED_APPS = [
    'dqw.apps.AppConfig'
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]
```


* 適当なモデルを追加 `dqw/models.py`

```python
from django.db import models


class Task(models.Model):
    id = models.UUIDField(primary_key=True)
    name = models.CharField(max_length=500, null=False, blank=True)
    contents = models.TextField(null=True, blank=True)

    class Meta:
        verbose_name = verbose_name_plural = "タスク"

    def __str__(self):
        return f"{self.id} {self.name} {self.contents[:50]}"

```

* マイグレーションを実行

```bash
uv run python manage.py makemigrations dqw -n "init" --settings conf.local

# 確認
# uv run python manage.py sqlmigrate dqw 0001 --settings conf.local

uv run python manage.py migrate dqw --settings conf.local
```

* htmx.jsのダウンロードと配置 
  * `PROJECT_ROOT/dqw/static/dqw/js/htmx.js`
* CSSフレームワーク`bulma`のダウンロードと配置
  * `PROJECT_ROOT/dqw/static/dqw/css/bulma.min.css`

* なんでnpmでインストールしないの？
  * Dockerコンテナをビルドして、`nginx`と`Python`コンテナ(gunicorn)で動かすことになる気がしている
  * コンテナでnpmインストールするには、nodejsコンテナが一番手っ取り早い。
    * でもnodejsコンテナイメージをpullし、htmx用のJavaScriptを取得した上で、`node_modules/htmx.org/dist/htmx.min.js`をコピーし、nginxコンテナにコピーしなきゃいけなさそう。
    * 最初からダウンロードして、Djangoの静的ファイルと同様にcollectstaticでまとめた方が良いかなーって。


* 適当にDjango Templateを作成
  * staticタグでhtmx.jsとCSSフレームワーク指定


* dqw/templates/dqw/base.html
  * 数年ぶりに使ったDjango Templateのお作法

```html
{% load static %}
<html lang="ja">
<head>
    <title>{% block title %}dqw base{% endblock %}</title>
    <link rel="stylesheet" href={% static 'dqw/css/bulma.min.css'  %} />
</head>
<body>
    {% block body %}
    {% endblock %}
    <script src={% static 'dqw/js/htmx.js' %}></script>
</body>
</html>
```

* Django Templateを継承して利用
  * dqw/templates/dqw/index.html

```html
{% extends 'dqw/base.html' %}

{% block title %}インデックス{% endblock %}

{% block body %}
    <button hx-get="/dqw/hello" hx-target="#result" class="button is-primary">Djangoのhelloビューを呼ぶよ</button>
    <h4>実行結果：</h4>
    <p id="result"></p>

{% endblock %}

```

* Django Templateを継承して、contents表示用のhtmlを作成
  * dqw/templates/dqw/hello.html

```html
{% extends 'dqw/base.html' %}

{% block body %}
{{ contents }}
{% endblock %}

```


* 適当にview.pyを作成

```python
from django.shortcuts import render


def index(request):
    return render(request, "dqw/index.html")


# いったんシンプルに関数ビュー
def hello(request):
    return render(request, "dqw/hello.html", {"contents": "こんにちわん"})

```

* アプリ用のurls.py (`dqw/urls.py`)を適当に作成

```python
from django.urls import path

from dqw import views


app_name = "dqw"
urlpatterns = [
    path("", views.index, name="index"),
    path("hello", views.hello, name="hello"),
]

```

* プロジェクト用のurls.pyに追記

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("dqw/", include("dqw.urls")),
]

```

* runserver起動

```shell
uv run python manage.py runserver --settings conf.local
```

* `localhost:8000/dqw`にアクセス

* requirements.txtとして出力

```shell
uv pip compile pyproject.toml -o requirements.txt
uv pip compile --group dev pyproject.toml -o requirements_ci.txt
```


* コンテナで起動(nginx -> gunicorn)

```shell
docker compose up -d --build
docker compose exec django python manage.py migrate
docker compose exec django python manage.py collectstatic
```

* nginx経由での動作確認 `http://localhost/dqw`

