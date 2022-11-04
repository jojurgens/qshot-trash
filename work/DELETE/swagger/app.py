"""
   Based on ``rest_api_demo`` by **Michal Karzynski**. MIT license.

   https://github.com/postrational/rest_api_demo ::

    mkdir C:\Python27\envs
    cd C:\Python27\envs
    git.exe clone --progress -v "https://github.com/postrational/rest_api_demo"
    conda create --name qshot_rest  python=2.7
    activate qshot_rest
    pip install -r C:\qvisten_pipeline\qshit-dev\examples\swagger\requirements.txt
    python C:\qvisten_pipeline\qshit-dev\examples\swagger\app.py

"""

import os, sys
import logging.config
from flask import Flask, Blueprint
import settings

root = sys.path.append(__file__.split('examples')[0])
if root not in sys.path:
    sys.path.append(root)
    # Qshot barfs if MySqlDb and PyQt are missing. Deal with later, and just
    # use default Python for now
    sys.path.append(r'C:\Python27\Lib\site-packages') # Windows only, I don't care
    os.environ['FLASK_HACK'] = 'True' # jadda jadda jadda

from api.endpoints.entities import ns as ns_entities
from api.endpoints.config import ns_config
from api.endpoints.qclock import ns_qclock
from api.restplus import api

app = Flask(__name__)
logging_conf_path = os.path.normpath(os.path.join(os.path.dirname(__file__), 'logging.conf'))
logging.config.fileConfig(logging_conf_path)
log = logging.getLogger(__name__)


def main():
    app.config['SERVER_NAME'] = settings.FLASK_SERVER_NAME
    app.config['SQLALCHEMY_DATABASE_URI'] = settings.SQLALCHEMY_DATABASE_URI
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = settings.SQLALCHEMY_TRACK_MODIFICATIONS
    app.config['SWAGGER_UI_DOC_EXPANSION'] = settings.RESTPLUS_SWAGGER_UI_DOC_EXPANSION
    app.config['RESTPLUS_VALIDATE'] = settings.RESTPLUS_VALIDATE
    app.config['RESTPLUS_MASK_SWAGGER'] = settings.RESTPLUS_MASK_SWAGGER
    app.config['ERROR_404_HELP'] = settings.RESTPLUS_ERROR_404_HELP

    blueprint = Blueprint('api', __name__, url_prefix='/api')
    api.init_app(blueprint)
    api.add_namespace(ns_entities)
    api.add_namespace(ns_config)
    api.add_namespace(ns_qclock)
    app.register_blueprint(blueprint)

    log.info('Starting development server at http://{}/api/'
             .format(app.config['SERVER_NAME']))
    app.run(debug=False) # debug must be set to False for Wing debuggin to work


if __name__ == "__main__":
    main()
