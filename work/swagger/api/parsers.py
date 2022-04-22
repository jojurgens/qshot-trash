from flask_restplus import reqparse

pagination_arguments = reqparse.RequestParser()
pagination_arguments.add_argument('entity_type', type=str, required=True,
                                  default='Asset', help='Type of entity to get (Project, Asset, Shot, etc)')
pagination_arguments.add_argument('project_id', type=int, required=False, default=1000, help='Project name')

pagination_arguments.add_argument('page', type=int, required=False, default=1, help='Page number')
pagination_arguments.add_argument('bool', type=bool, required=False, default=1, help='Page number')
pagination_arguments.add_argument('per_page', type=int, required=False, choices=[2, 10, 20, 30, 40, 50],
                                  default=10, help='Results per page {error_msg}')





step_arguments = reqparse.RequestParser()
step_arguments.add_argument('entity_type', type=str, required=True,
                            default='Asset', help='Type of entity to get (Project, Asset, Shot, etc)')
step_arguments.add_argument('projectname', type=str, required=True, default='sabeltann')

schema_arguments = reqparse.RequestParser()
schema_arguments.add_argument('entity_type', type=str, required=True,
                              default='Asset', help='Type of entity to get (Project, Asset, Shot, etc)')
