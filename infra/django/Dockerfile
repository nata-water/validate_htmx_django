FROM python:3.13

WORKDIR /usr/local/app
COPY ./ /usr/local/app

RUN pip install -r requirements.txt

WORKDIR /usr/local/app/
CMD ["gunicorn", "--workers=2", "--bind=0.0.0.0:8000", "conf.wsgi:application"]
