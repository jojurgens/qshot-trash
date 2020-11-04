import socket
import os, sys
import json
import datetime as dt
from PIL import Image
sys.path.append(r'c:\qvisten_pipeline\qshot_deploy-dev\qshot-dev')
from qshot import api, Path


EXPOSURES= []
def capture_complete(dragondata):
    global EXPOSURES
    dragondata.pop('take') # layer+takenum

    if dragondata['action']=='FC':
        dragondata['image_path']=EXPOSURES[-1]
    else:
        EXPOSURES.append(dragondata['image_path'])

    takedir = os.path.dirname(os.path.dirname(dragondata['image_path']))
    metafile = takedir + '/qshot.json'
    if not os.path.exists(metafile):
        print('ERROR: qshot.json metadata file not found (%s)' % metafile)
    else:
        with open(metafile, 'r') as f:
            metadata = json.load(f)

    # FixMe: Handle missing/incomplete metadata
    for k in ('project', 'shot', 'take'):
        if not metadata.get(k):
            metadata[k] = {'code': 'UNKNOWN', 'id': 'UNKNOWN'}

    if os.path.exists(dragondata['image_path']):
        EXPOSURES.append(dragondata['image_path'])
        #try:
        #    exif_date = Image.open(dragondata['image_path'])._getexif()[36867]
        #except Exception as err:
        #    exif_date = 'ERROR: '+repr(err)
        #
        file_created = os.path.getctime(dragondata['image_path'])
        file_created = dt.datetime.fromtimestamp(file_created).strftime('%Y-%m-%d %H.%M.%S')
    else:
        file_created = exif_date = 'FILE MISSING'

    if dragondata['action']=='CC':
        print('Capture complete: %s' % dragondata['image_path'])
    else:
        print("""Frame Complete:
    project:    {project[code]} (id: {project[id]})
    shots:      {shotstring}
    take:       {take[code]} (id: {take[id]})
    layer:      {layer}
    takenum:    {takenum}
    exposure:   {dragondata[exposure]}
    frame:      {dragondata[frame]}
    lens:       {lens}
    camera:     {camera}
    aperture:   {aperture}
    takedir:    {takedir}
    file date:  {file_created}
    full path:  {dragondata[image_path]}
------------------------------------------------
Waiting for message from Dragonframe. Do not close this window...
""".format(dragondata=dragondata,
           takedir=takedir,
           exposures = len(EXPOSURES),
           shotstring = ', '.join(['{code} (id: {id}'.format(**shot) for shot in metadata['shots']]),
           file_created=file_created,
           **metadata)) # exif_date=exif_date,




def run():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_address = ('localhost', 10000)
    sock.bind(server_address)
    sock.listen(1)
    print('Listening on port 10000')
    print('\nWaiting for message from Dragonframe. Do not close this window...\n')

    while True:
        connection, client_address = sock.accept()
        while True:
            text = connection.recv(1024)
            if text:
                data = json.loads(text)
                data['shotname'] = '%s_%s' % (data['seq'].replace('-', '.'), data['shot'].replace('-', '.'))

                if data['action']=='POSITION':
                    # Nothing to do here
                    continue
                elif data['action']=='SHOOT':
                    message = 'Shooting          {shotname} {take} - frame {frame}, exposure {exposure} {image_path}'
                elif data['action']=='CC':
                    message = 'Capture Complete: {shotname} {take} - frame {frame}, exposure {exposure}\n\t{image_path}'
                elif data['action']=='FC':
                    message = 'Frame Complete:   {shotname} {take} - frame {frame}, exposure {exposure} {image_path}'
                elif data['action']=='SAVE':
                    message = 'Saved take {image_path}'
                elif data['action']=='EDIT':
                    message = 'Edited take {shotname} {take} - frame {frame}, exposure {exposure} {image_path}'
                else:
                    message = data['action']

                if data['action']!='POSITION':                     
                    if data['action'] in ('CC', 'FC'):
                        capture_complete(data)
                    else:
                        if data['action']=='SHOOT':
                            print
                        print(message.format(**data))
            else:
                break

if __name__=='__main__':
    run()