import socket
import os, sys
import json
sys.path.append(r'c:\qvisten_pipeline\qshot_deploy-dev\qshot-dev')
from qshot import api, Path


def capture_complete(arg):
    dragondata = eval(arg.split('#')[1])
    dragondata.pop('take') # layer+takenum

    takedir = os.path.dirname(os.path.dirname(dragondata['image']))
    metafile = takedir + '/qshot.json'
    if not os.path.exists(metafile):
        print('ERROR: qshot.json metadata file not found')
    else:
        with open(metafile, 'r') as f:
            metadata = json.load(f)
    #take_paths.resolve_takedata_from_path(image_path)

    print("""------------------------------------------------
DO MAGIC STUFF...
    project:    {project[code]} (qshot id: {project[id]})
    shot:       {shot[code]} (qshot id: {shot[id]})
    take:       {take[code]} (qshot id: {take[id]})
    layer:      {layer}
    takenum:    {takenum}
    exposure:   {dragondata[exposure]}
    frame:      {dragondata[frame]}
    lens:       {lens}
    camera:     {camera}
    aperture:   {aperture}
    takedir:    {takedir}
    image date: {image_date}
    full path:  {dragondata[image]}
------------------------------------------------
""".format(dragondata=dragondata,
           takedir=takedir,
           image_date = Path(dragondata['image']).created().str,
           **metadata))



def run():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_address = ('localhost', 10000)
    sock.bind(server_address)
    sock.listen(1)
    print('Listening on port 10000')

    while True:
        connection, client_address = sock.accept()

        while True:
            data = connection.recv(1024)
            if data:
                if 'Capture Complete' in data:
                    capture_complete(data)
                else:
                    if 'Shooting' in data:
                        print
                    print(data.split('#')[-1]) # temp demo hack
            else:
                break

if __name__=='__main__':
    run()