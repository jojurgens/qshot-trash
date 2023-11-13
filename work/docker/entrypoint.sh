#!/bin/bash

# Start MariaDB server as a background process
echo "Start MariaDB server as a background process"
mysqld_safe &
echo "MariaDB server started"

# Wait for MariaDB to be ready
until mysqladmin ping -hlocalhost -uroot -prootcanal &>/dev/null; do
  echo "MariaDB is not ready yet. Retrying..."
  sleep 1
done
echo "MariaDB is ready\n"

# On the first run, create the 'qshot4' database
if [[ ! -f /app/.db_initialized ]]; then
  echo "First run: Creating the database..."
  mysql -uroot -prootcanal -e "CREATE DATABASE qshot4;"
  touch /app/.db_initialized
  python manage.py -createdb -database "mysql://root:rootcanal@localhost:3306/qshot4"
  echo
fi

# Start your Python application
echo "Starting your Python application..."
exec python manage.py -hello -database "mysql://root:rootcanal@localhost:3306/qshot4"
