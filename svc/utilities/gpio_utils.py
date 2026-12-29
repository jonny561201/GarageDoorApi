import time
import random

from werkzeug.exceptions import BadRequest

from svc.config.settings_state import Settings
from svc.constants.home_automation import Garage


# assumes connection to output pin and ground with GPIO.PUD_UP
def is_garage_open(garage_id):
    __validate_door(garage_id)
    if Settings.get_instance().environment == 'local':
        return bool(random.getrandbits(1))
    status_pin = Garage.FIRST_STATUS_PIN if garage_id == '1' else Garage.SECOND_STATUS_PIN
    return __gpio().input(status_pin) == 1


def toggle_garage_door(garage_id):
    __validate_door(garage_id)
    if Settings.get_instance().environment == 'local':
        return
    state_pin = Garage.FIRST_UPDATE_PIN if garage_id == '1' else Garage.SECOND_UPDATE_PIN
    gpio = __gpio()
    gpio.output(state_pin, gpio.HIGH)
    time.sleep(.5)
    gpio.output(state_pin, gpio.LOW)


def set_garage_door(garage_id, should_open):
    status = is_garage_open(garage_id)
    if should_open != status:
        toggle_garage_door(garage_id)
        return not status
    return status


def get_garage_coordinates():
    settings = Settings.get_instance()
    return settings.Coordinates


def __validate_door(garage_id):
    if garage_id not in Garage.DOOR_IDS:
        raise BadRequest()


def __gpio():
    import RPi.GPIO as GPIO
    return GPIO
