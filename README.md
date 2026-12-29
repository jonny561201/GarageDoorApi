# Project Purpose #
- Raspberry Pi service that operates two garage doors for the home automation hub
- Pairs with the hub once over mDNS: `POST /register` returns an API key only while the device is unpaired, then returns 409
- Receives door commands (toggle, open/close, scheduled close) from the hub over RabbitMQ
- Exposes API key protected door status (`/garageDoor/status`) and a server-sent events stream (`/garageDoor/events`) to the hub

# Development #
1. After cloning repo:
    * create virtual environment: `virtualenv venv`
    * activate virtual environment: `source ./venv/bin/activate`
    * install production dependencies: `pip install -Ur requirements.txt`
    * install test dependencies: `pip install -Ur requirements_test.txt`
2. Provide any corresponding test coverage in directories `/test/unit` and `/test/integration`
3. Prior to committing code execute `./run_all_tests.sh`
4. Run locally with `python local_app.py`
    * `PYTHON_ENVIRONMENT` defaults to `local`, which returns fake door states instead of reading GPIO
    * delete the local `apiKey.json` to re-pair with a hub whose database was reset

# Factory Reset #
To re-pair a device with a hub that no longer has its key, on the Pi:
1. delete the file named by `ApiKeyFile` in `settings.production.json` (`/home/pi/apiKey.json`)
2. `sudo systemctl restart garageDoor.service`
