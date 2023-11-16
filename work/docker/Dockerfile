# Use the official Python 3.11 image as the base image
FROM python:3.11

# Set the working directory inside the container to /app
WORKDIR /app

# Copy the contents of the local src directory into the container at /app
COPY ./src /app

# Install the Python dependencies from requirements.txt
RUN pip install -r /app/requirements.txt

# Install MariaDB client and server
RUN apt-get update && apt-get install -y mariadb-client mariadb-server

# Set the MariaDB root password
ENV MYSQL_ROOT_PASSWORD=rootcanal

# Copy the entrypoint script into the container at /app
COPY entrypoint.sh /app/entrypoint.sh

# Grant execute permission to the entrypoint script
RUN chmod +x /app/entrypoint.sh

# Your additional Dockerfile configuration goes here if needed

# Specify the command to run when the container starts
CMD ["/app/entrypoint.sh"]  # Changed the CMD to use "./" for specifying the script path
