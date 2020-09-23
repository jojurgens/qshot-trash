import socket
import sys

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_address = ('localhost', 10000)
sock.bind(server_address)
sock.listen(1)
print 'Listening on port 10000'

while True:
    connection, client_address = sock.accept()

    while True:
        data = connection.recv(1024)
        if data:
            if 'Shooting' in data:
                print
            print data
        else:
            break