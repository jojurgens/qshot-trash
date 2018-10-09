import datetime as dt
import logging

from flask import request
from flask_restplus import Resource
from ..restplus import api
from .. import parsers
from .. import serializers

import qshot.config_tasks as config_tasks
log = logging.getLogger(__name__)

ns_config = api.namespace('config', description='Pipeline configs')
#ns_status = api.namespace('statuses', description='Task statuses')


@ns_config.route('/steps')
class StepCollection(Resource):
    """List pipeline steps for given entity type on project"""

    @api.expect(parsers.step_arguments)
    @api.marshal_with(serializers.step)
    def get(self):
        """
        Get steps.
        """
        args = parsers.step_arguments.parse_args(request)

        items = config_tasks.get_steps3(args['entity_type'], args['projectname'])
        data = [x.__dict__ for x in items]
        return data


@ns_config.route('/statuses')
class StatusCollection(Resource):

    @api.expect(parsers.step_arguments)
    @api.marshal_with(serializers.status)
    def get(self):
        """
        Get statuses.
        """
        args = parsers.step_arguments.parse_args(request)

        items = config_tasks.get_statuses(args['entity_type'], args['projectname'])
        data = [x.__dict__ for x in items
                if 'default_shot_status_' not in x.code]
        return data


@ns_config.route('/schema')
class StatusCollection(Resource):

    @api.expect(parsers.schema_arguments)
    def get(self):
        """
        Get database schema.
        """
        args = parsers.schema_arguments.parse_args(request)
        from qshot.sql.schema import SCHEMA
        data = SCHEMA[args['entity_type']]
        return data