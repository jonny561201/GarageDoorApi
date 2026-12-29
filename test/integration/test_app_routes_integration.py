from flask import json
from mock import patch
from werkzeug.exceptions import Conflict

from svc.manager import create_app


class TestAppRoutesIntegration:
    FAKE_API_KEY = 'FAKE_API_KEY'

    def setup_method(self):
        self.APP = create_app()
        self.TEST_CLIENT = self.APP.test_client()

    def test_get_health__should_return_success(self):
        actual = self.TEST_CLIENT.get('/health')

        assert actual.status_code == 200

    @patch('svc.endpoints.app_routes.app_controller.confirm_registration')
    def test_confirm_registration__should_return_success(self, mock_confirm):
        mock_confirm.return_value = self.FAKE_API_KEY

        actual = self.TEST_CLIENT.post('/register')

        assert actual.status_code == 200

    @patch('svc.endpoints.app_routes.app_controller.confirm_registration')
    def test_confirm_registration__should_return_api_key_in_json_response(self, mock_confirm):
        mock_confirm.return_value = self.FAKE_API_KEY

        actual = self.TEST_CLIENT.post('/register')

        result = json.loads(actual.data)
        assert result['api_key'] == self.FAKE_API_KEY

    @patch('svc.endpoints.app_routes.app_controller.confirm_registration')
    def test_confirm_registration__should_return_conflict_when_already_paired(self, mock_confirm):
        mock_confirm.side_effect = Conflict()

        actual = self.TEST_CLIENT.post('/register')

        assert actual.status_code == 409
