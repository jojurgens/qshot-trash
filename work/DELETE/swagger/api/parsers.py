from flask_restplus import reqparse

entities_arguments = reqparse.RequestParser()
entities_arguments.add_argument('type', type=str, required=True,
                                  default='Asset', help='Type of entity to get (Project, Asset, Shot, etc)')
entities_arguments.add_argument('project', type=str, required=False, default='heltsuper', help='Project name or id')
entities_arguments.add_argument('entity', type=str, required=False, default='hedvig', help='Entity code or id')


step_arguments = reqparse.RequestParser()
step_arguments.add_argument('type', type=str, required=True,
                            default='Asset', help='Type of entity to get (Project, Asset, Shot, etc)')
step_arguments.add_argument('project', type=str, required=True, default='heltsuper')

schema_arguments = reqparse.RequestParser()
schema_arguments.add_argument('type', type=str, required=True,
                              default='Asset', help='Type of entity to get (Project, Asset, Shot, etc)')

qclock_arguments = reqparse.RequestParser()
qclock_arguments.add_argument('year',  type=int, required=True, default=2022)
qclock_arguments.add_argument('month', type=int, required=True, default=3)
qclock_arguments.add_argument('day',   type=int, required=True, default=30)
qclock_arguments.add_argument('user',  type=int, required=True, default=375, help='Qore id (FileMaker Id column in Qshot users page)')
