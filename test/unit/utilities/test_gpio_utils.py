import sys

import pytest
from mock import patch, Mock, call
from werkzeug.exceptions import BadRequest

from svc.config.settings_state import Settings
from svc.constants.home_automation import Garage
from svc.utilities.gpio_utils import get_garage_coordinates, set_garage_door, is_garage_open, toggle_garage_door


def test_get_garage_coordinates__should_return_settings_coords():
    with patch.dict(Settings.get_instance().Coordinates._settings, {'latitude': 10.0, 'longitude': 20.0}):
        actual = get_garage_coordinates()

        assert actual.latitude == 10.0
        assert actual.longitude == 20.0


@patch('svc.utilities.gpio_utils.toggle_garage_door')
@patch('svc.utilities.gpio_utils.is_garage_open')
class TestSetGarageDoor:
    GARAGE_ID = '1'

    def test_set_garage_door__should_toggle_when_state_is_different_than_requested(self, mock_open, mock_toggle):
        mock_open.return_value = False

        actual = set_garage_door(self.GARAGE_ID, True)

        mock_toggle.assert_called_once_with(self.GARAGE_ID)
        assert actual is True

    def test_set_garage_door__should_not_toggle_when_state_is_same_as_requested(self, mock_open, mock_toggle):
        mock_open.return_value = True

        actual = set_garage_door(self.GARAGE_ID, True)

        mock_toggle.assert_not_called()
        assert actual is True


@patch('svc.utilities.gpio_utils.time')
class TestGpioHardware:

    def setup_method(self):
        self.mock_gpio = Mock()
        self.mock_rpi = Mock(GPIO=self.mock_gpio)
        self.modules = patch.dict(sys.modules, {'RPi': self.mock_rpi, 'RPi.GPIO': self.mock_gpio})
        self.modules.start()

    def teardown_method(self):
        self.modules.stop()

    def test_is_garage_open__should_return_bool_without_gpio_when_local(self, mock_time):
        with patch.dict(Settings.get_instance()._settings, {'Environment': 'local'}):
            actual = is_garage_open('1')

        assert isinstance(actual, bool)
        self.mock_gpio.input.assert_not_called()

    def test_is_garage_open__should_read_first_status_pin_for_door_one(self, mock_time):
        self.mock_gpio.input.return_value = 1
        with patch.dict(Settings.get_instance()._settings, {'Environment': 'prod'}):
            actual = is_garage_open('1')

        self.mock_gpio.input.assert_called_once_with(Garage.FIRST_STATUS_PIN)
        assert actual is True

    def test_is_garage_open__should_read_second_status_pin_for_door_two(self, mock_time):
        self.mock_gpio.input.return_value = 1
        with patch.dict(Settings.get_instance()._settings, {'Environment': 'prod'}):
            is_garage_open('2')

        self.mock_gpio.input.assert_called_once_with(Garage.SECOND_STATUS_PIN)

    def test_is_garage_open__should_return_false_when_pin_low(self, mock_time):
        self.mock_gpio.input.return_value = 0
        with patch.dict(Settings.get_instance()._settings, {'Environment': 'prod'}):
            actual = is_garage_open('1')

        assert actual is False

    def test_toggle_garage_door__should_not_touch_gpio_when_local(self, mock_time):
        with patch.dict(Settings.get_instance()._settings, {'Environment': 'local'}):
            toggle_garage_door('1')

        self.mock_gpio.output.assert_not_called()
        mock_time.sleep.assert_not_called()

    def test_toggle_garage_door__should_pulse_first_update_pin_high_then_low(self, mock_time):
        with patch.dict(Settings.get_instance()._settings, {'Environment': 'prod'}):
            toggle_garage_door('1')

        assert self.mock_gpio.output.call_args_list == [call(Garage.FIRST_UPDATE_PIN, self.mock_gpio.HIGH), call(Garage.FIRST_UPDATE_PIN, self.mock_gpio.LOW)]
        mock_time.sleep.assert_called_once_with(.5)

    def test_toggle_garage_door__should_pulse_second_update_pin_for_door_two(self, mock_time):
        with patch.dict(Settings.get_instance()._settings, {'Environment': 'prod'}):
            toggle_garage_door('2')

        assert self.mock_gpio.output.call_args_list == [call(Garage.SECOND_UPDATE_PIN, self.mock_gpio.HIGH), call(Garage.SECOND_UPDATE_PIN, self.mock_gpio.LOW)]

    def test_toggle_garage_door__should_raise_bad_request_for_unknown_door(self, mock_time):
        with patch.dict(Settings.get_instance()._settings, {'Environment': 'prod'}):
            with pytest.raises(BadRequest):
                toggle_garage_door('7')

        self.mock_gpio.output.assert_not_called()

    def test_toggle_garage_door__should_raise_bad_request_for_unknown_door_when_local(self, mock_time):
        with patch.dict(Settings.get_instance()._settings, {'Environment': 'local'}):
            with pytest.raises(BadRequest):
                toggle_garage_door('7')

    def test_is_garage_open__should_raise_bad_request_for_unknown_door(self, mock_time):
        with patch.dict(Settings.get_instance()._settings, {'Environment': 'prod'}):
            with pytest.raises(BadRequest):
                is_garage_open('7')

        self.mock_gpio.input.assert_not_called()

    def test_is_garage_open__should_raise_bad_request_for_unknown_door_when_local(self, mock_time):
        with patch.dict(Settings.get_instance()._settings, {'Environment': 'local'}):
            with pytest.raises(BadRequest):
                is_garage_open('7')
