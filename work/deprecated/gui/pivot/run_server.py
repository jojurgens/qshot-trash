##import time
import bottle
from bottle import response, route, run
from bottle import get, static_file
import json
##import maintenance_biddays as bid
##
##
##from bottle import route, run, template, response
bottle.response.headers['Access-Control-Allow-Origin'] = '*'
bottle.response.headers['Access-Control-Allow-Methods'] = 'PUT, GET, POST, DELETE, OPTIONS'
bottle.response.headers['Access-Control-Allow-Headers'] = 'Origin, Accept, Content-Type, X-Requested-With, X-CSRF-Token'
##
##@route('/')
##def index():
##	tm = time.time()
##	#tits = bid.TaskPivot()
##	#tits.update_bid()
##	#text = tits.export_csv()
##	print 'Total time', round(time.time()-tm, 3)
##	return bottle.static_file('task_status.csv', root=r'c:\qvisten_pipeline\qshot-dev\qshot\sql\_maintenance')
##	return text
##
##print 'Use this URL: http://localhost:64123/csv'
##run(host='localhost', port=64123)

@bottle.route('/')
def index():
    with open('index.html','r') as f:
        text = f.read()
    return text

import os
@get("/flexmonster/<filepath:re:.*\.(js|css|png|csv|gif)>")
def send_static(filepath):
    root = 'c:/qvisten_pipeline/qshot-dev/qshot/apps/taskstatus/pivot/flexmonster/'
    fullpath = (root + filepath).replace('/','\\')
    return static_file(filepath, root=root)
    #print ' -- ',filepath, os.path.exists(filepath)
    #with open(filepath, 'r') as f:
    #    return f.read()

##@get("/flexmonster/toolbar/<filepath:re:.*\.js>")
##def toolbar():
##    print 'TOOLBAR',filepath
##    with open('flexmonster/lib/'+filepath, 'r') as f:
##        return f.read()
##
##@get("/flexmonster/<filepath:re:.*\.js>")
##def flexmonster(filepath):
##    print 'FUCKMONSTER',filepath
##    with open('flexmonster/'+filepath, 'r') as f:
##        return f.read()
##
##@bottle.route('/json')
##def returnarray():
##    rv = [{ "id": 1, "name": "Test Item 1" }, { "id": 2, "name": "Test Item 2" }]
##    bottle.response.content_type = 'application/json'
##    return json.dumps(rv)


bottle.run(host='localhost', port=64123)