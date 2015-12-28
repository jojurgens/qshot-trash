import socket
if socket.gethostname().lower() in ('stasjon70','knut'):
    from qshot.projectpaths.projectpaths_new import *
else:
    from qshot.projectpaths.projectpaths_old import *
