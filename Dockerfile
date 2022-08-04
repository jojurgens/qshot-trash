# Stage 1: Install QShot dependencies and copy source code
# FROM alpine:latest as staging
FROM python:3.10 as staging
WORKDIR /code/lib
WORKDIR /tmp

COPY ./requirements.txt requirements.txt
# RUN apk add py3-pip
RUN pip install --target=/code/lib --no-cache-dir --upgrade -r requirements.txt
COPY . /code/lib/qshot-master/

# Stage 2: Collect our install and expose as a minimal image
FROM scratch
COPY --from=staging /code/lib/ /code/lib/
