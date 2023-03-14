# Python 3.10 base image with minimal Linux distro
FROM python:3.10

# Create some dirs if required
WORKDIR /code/lib

# Copy and install requirements.txt. Install location is /code/lib
WORKDIR /tmp
COPY ./requirements.txt requirements.txt
RUN pip install --target=/code/lib --no-cache-dir --upgrade -r requirements.txt

# Debug output QShot version
RUN echo $(python /code/lib/qshot-master/_qshot_bootstrap.py)

# Copy codebase
COPY . /code/qshot-master/
