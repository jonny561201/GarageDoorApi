import json

from flask import Response, Blueprint, stream_with_context
from flask import request

from svc.constants.home_automation import Mime
from svc.controllers import garage_door_controller


GARAGE_BLUEPRINT = Blueprint('garage_blueprint', __name__, url_prefix='/garageDoor')


@GARAGE_BLUEPRINT.route('/status', methods=['GET'])
def get_all_garage_door_statuses():
    api_key = request.headers.get('X-API-Key')
    statuses = garage_door_controller.get_all_statuses(api_key)
    return Response(statuses.to_json(), status=200, mimetype=Mime.JSON)


@GARAGE_BLUEPRINT.route('/events', methods=['GET'])
def stream_garage_door_statuses():
    api_key = request.headers.get('X-API-Key')
    stream = garage_door_controller.stream_statuses(api_key)
    headers = {'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'}
    return Response(stream_with_context(stream), status=200, mimetype=Mime.EVENT_STREAM, headers=headers)


@GARAGE_BLUEPRINT.route('/<garage_id>/schedule', methods=['DELETE'])
def cancel_garage_schedule(garage_id):
    api_key = request.headers.get('X-API-Key')
    result = garage_door_controller.cancel_schedule(api_key, garage_id)
    return Response(json.dumps(result), status=200, mimetype=Mime.JSON)
