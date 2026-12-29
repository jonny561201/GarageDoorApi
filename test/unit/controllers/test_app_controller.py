import pytest
from mock import patch
from werkzeug.exceptions import Conflict

from svc.controllers import app_controller


@patch('svc.controllers.app_controller.generate_api_key')
def test_confirm_registration__should_return_generated_key(mock_generate):
    mock_generate.return_value = 'generated_api_key'

    actual = app_controller.confirm_registration()

    assert actual == 'generated_api_key'


@patch('svc.controllers.app_controller.generate_api_key')
def test_confirm_registration__should_propagate_conflict(mock_generate):
    mock_generate.side_effect = Conflict()

    with pytest.raises(Conflict):
        app_controller.confirm_registration()
