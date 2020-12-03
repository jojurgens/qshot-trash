import os, sys
import socket
import traceback
import json
import datetime as dt
from PIL import Image
sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master')

from qshot import api, Path, wing
#wing()

import zmq
def notify_rtshoot(topic, simplified_dragon_data):
    assert simplified_dragon_data, "No data given"
    #d = {"exposure_name": None, "shot": None, "image_path": None, "seq": None, "frame": None, "take": None, "action": None, "exposure": None}
    d = {}
    d.update(simplified_dragon_data)
    message = json.dumps(d)
    #shoot_callback.send_zmq_message(js)
    ctx = zmq.Context.instance()
    sck = ctx.socket(zmq.PUSH)
    sck.connect("tcp://127.0.0.1:16001")
    sck.send_multipart([topic, message])
    sck.close()
    print("Sent message")

def report_error():
    sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master')
    sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master\external')
    import rollbar
    rollbar.init('effcf5ce96b94d7cab965b6a85da686b', 'shoot_callback') # test
    rollbar.report_exc_info()

def report_message(text,level='debug'):
    sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master')
    sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master\external')
    import rollbar
    rollbar.init('effcf5ce96b94d7cab965b6a85da686b', 'shoot_callback') # test
    rollbar.report_message(text, level)


EXPOSURES= []
def capture_complete(dragondata):
    dragondata['drtake'] = dragondata.pop('take') # layer+takenum
    dragondata['frame'] = int(dragondata['frame'])

    if dragondata['action'] in ['FC', "CC"]:
        takedir = ""
        image_path = ""
        if dragondata['image_path']:
            takedir = os.path.dirname(os.path.dirname(dragondata['image_path']))
            image_path = os.path.basename(dragondata['image_path'])
        d = {
            "action": dragondata["action"],
            "takedir": takedir,
            "frame": dragondata["frame"],
            "image_path": image_path
        }
        notify_rtshoot("/shoot_server/action/"+str(dragondata['action']), d)

    if dragondata['action']=='FC':
        # "G:/My Drive/Dragonframe/slate_1129.dgn/slate_1129_Take_beauty-t1/slate_1129_beauty-t1_X1/slate_1129_beauty-t1_X1_0001.cr3"
        #  G:/My Drive/Dragonframe/slate_1129.dgn/slate_1129_Take_beauty-t1/slate_1129_beauty-t1_X1/slate_1129_beauty-t1_X1_0026.jpg"

        takedir = ('G:/My Drive/Dragonframe/'
                   'slate_{shot}.dgn/slate_{shot}_Take_{drtake}/'
                   'slate_{shot}_{drtake}_X{exposure}').format(**dragondata)
        image = 'slate_{shot}_{drtake}_X{exposure}_{frame:04d}.cr3'.format(**dragondata)

        if os.path.exists(takedir):
            print('Found takedir: %s' % takedir)
        else:
            msg = ("Can't find %s. Probably shooting a test take" % takedir)
            #report_message(msg)
            print(msg)
            return
    else:
        takedir = os.path.dirname(os.path.dirname(dragondata['image_path']))
        image = os.path.basename(dragondata['image_path'])

    # -------------------------------------------------------------------------------------------------

    if os.path.exists(takedir + '/' + image):
        print('Found image: %s' % image)
    else:
        msg = ('Cannot find %s. Actual path is %s. Probably shooting a test take'
               % (takedir, dragondata['image_path']))
        report_message(msg)
        print(msg)
        return

    dragondata['image_path'] = takedir + '/' + image

    # Do Qshot stuff
    metadata = {}
    metafile = os.path.dirname(takedir)  + '/qshot.json'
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
    notify_rtshoot("/shoot_server/debug/", dragondata)


def handle_request(text):
    data = json.loads(text)
    data['shotname'] = '%s_%s' % (data['seq'].replace('-', '.'), data['shot'].replace('-', '.'))

    if data['action']=='POSITION':
        # Nothing to do here
        return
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

    if data['action'] in ('CC', 'FC'):
        capture_complete(data)
    else:
        if data['action']=='SHOOT':
            print
        print(message.format(**data))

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
                try:
                    handle_request(text)
                except Exception as err:
                    traceback.print_exc() # Print exception
                    try:
                        report_error()
                    except Exception as err:
                        print('The error reporter had an error')
                        traceback.print_exc()
            else:
                break

if __name__=='__main__':
    run()