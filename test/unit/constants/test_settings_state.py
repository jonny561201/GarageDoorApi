import os

from mock import patch

from svc.config.settings_state import Settings, Queue, Coordinates


@patch.dict(os.environ, {'PYTHON_ENVIRONMENT': 'development'})
class TestSettingsLoading:

    def test_settings__should_load_environment_from_settings_file(self):
        assert Settings._decorated().environment == 'dev'

    def test_settings__should_load_garage_file_from_settings_file(self):
        assert Settings._decorated().garage_file == 'temperatureFile.json'

    def test_settings__should_load_queue_settings_from_settings_file(self):
        assert Settings._decorated().Queue.vhost == 'home-automation-dev'


class TestSettingsState:
    VALUES = {'GarageFile': 'other_file.json', 'Environment': 'test', 'ApiKeyFile': 'test.json'}

    def test_environment__should_return(self):
        with patch.object(Settings.get_instance(), '_settings', self.VALUES):
            assert Settings.get_instance().environment == self.VALUES['Environment']

    def test_environment__should_default_to_local(self):
        with patch.object(Settings.get_instance(), '_settings', {}):
            assert Settings.get_instance().environment == 'local'

    def test_garage_file__should_return(self):
        with patch.object(Settings.get_instance(), '_settings', self.VALUES):
            assert Settings.get_instance().garage_file == self.VALUES['GarageFile']

    def test_garage_file__should_provide_default(self):
        with patch.object(Settings.get_instance(), '_settings', {}):
            assert Settings.get_instance().garage_file == 'garageStatus.json'

    def test_api_key_file__should_return(self):
        with patch.object(Settings.get_instance(), '_settings', self.VALUES):
            assert Settings.get_instance().api_key_file == self.VALUES['ApiKeyFile']


class TestCoordinates:
    COORDINATES = {'Coordinates': {'latitude': 40.123, 'longitude': -93.123}}

    def test_coordinates__should_return(self):
        coordinates = Coordinates(self.COORDINATES)

        assert coordinates.latitude == 40.123
        assert coordinates.longitude == -93.123

    def test_coordinates__should_default_when_settings_not_provided(self):
        coordinates = Coordinates({})

        assert coordinates.latitude == 41.621191
        assert coordinates.longitude == -93.831609


class TestQueueSettings:
    SETTINGS = {'Queue': {'User': 'file_user', 'Password': 'file_password', 'Host': 'test_host', 'Port': 1234, 'VHost': 'test_vhost', 'Exchange': 'test_exchange'}}

    def test_queue_host__should_return(self):
        assert Queue(self.SETTINGS).host == 'test_host'

    def test_queue_vhost__should_return(self):
        assert Queue(self.SETTINGS).vhost == 'test_vhost'

    def test_queue_port__should_return(self):
        assert Queue(self.SETTINGS).port == 1234

    def test_queue_exchange__should_return(self):
        assert Queue(self.SETTINGS).exchange == 'test_exchange'

    @patch.dict(os.environ, {'QUEUE_USER_NAME': 'env_user'})
    def test_user_name__should_use_env_var_when_present(self):
        assert Queue(self.SETTINGS).user_name == 'env_user'

    @patch.dict(os.environ, {}, clear=True)
    def test_user_name__should_use_settings_file_when_env_var_missing(self):
        assert Queue(self.SETTINGS).user_name == 'file_user'

    @patch.dict(os.environ, {'QUEUE_PASSWORD': 'env_password'})
    def test_password__should_use_env_var_when_present(self):
        assert Queue(self.SETTINGS).password == 'env_password'

    @patch.dict(os.environ, {}, clear=True)
    def test_password__should_use_settings_file_when_env_var_missing(self):
        assert Queue(self.SETTINGS).password == 'file_password'
