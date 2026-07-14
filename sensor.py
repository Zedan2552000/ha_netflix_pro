import logging
from datetime import timedelta
import voluptuous as vol

from homeassistant.components.sensor import SensorEntity
from homeassistant.const import CONF_FILE_PATH
import homeassistant.helpers.config_validation as cv
from homeassistant.util import Throttle

from .api import NetflixAPI
from .const import DOMAIN, SENSOR_PREFIX

_LOGGER = logging.getLogger(__name__)

MIN_TIME_BETWEEN_UPDATES = timedelta(minutes=15) # Don't hit Netflix too often

PLATFORM_SCHEMA = cv.PLATFORM_SCHEMA.extend({
    vol.Required(CONF_FILE_PATH): cv.string,
})

def setup_platform(hass, config, add_entities, discovery_info=None):
    cookie_path = config.get(CONF_FILE_PATH)
    api = NetflixAPI(cookie_path)
    
    data = NetflixData(api)
    data.update()

    sensors = []
    # Master Sensor
    sensors.append(NetflixMasterSensor(data))
    
    # Profile Sensors
    for prof_name in data.data.get('profiles', {}).keys():
        sensors.append(NetflixProfileSensor(data, prof_name))
        
    add_entities(sensors, True)

class NetflixData:
    def __init__(self, api):
        self.api = api
        self.data = {}

    @Throttle(MIN_TIME_BETWEEN_UPDATES)
    def update(self):
        self.data = self.api.fetch_data()

class NetflixMasterSensor(SensorEntity):
    def __init__(self, netflix_data):
        self.netflix_data = netflix_data
        self._attr_name = f"{SENSOR_PREFIX} Master"
        self._attr_icon = "mdi:netflix"
        self._attr_unique_id = "netflix_pro_master_sensor"

    @property
    def state(self):
        return "Connected" if self.netflix_data.data else "Disconnected"

    @property
    def extra_state_attributes(self):
        return {
            "active_profile": self.netflix_data.data.get('account_info', {}).get('active_profile'),
            "raw_falcor_keys": self.netflix_data.data.get('raw_falcor_keys', []),
            "raw_falcor_dump": self.netflix_data.data.get('raw_falcor_dump', {})
        }

    def update(self):
        self.netflix_data.update()

class NetflixProfileSensor(SensorEntity):
    def __init__(self, netflix_data, profile_name):
        self.netflix_data = netflix_data
        self._profile_name = profile_name
        self._attr_name = f"{SENSOR_PREFIX} {profile_name}"
        self._attr_icon = "mdi:account-box"
        self._attr_unique_id = f"netflix_pro_profile_{profile_name.lower().replace(' ', '_')}"

    @property
    def state(self):
        prof_data = self.netflix_data.data.get('profiles', {}).get(self._profile_name, {})
        return "Active" if prof_data.get('is_active') else "Inactive"

    @property
    def extra_state_attributes(self):
        return self.netflix_data.data.get('profiles', {}).get(self._profile_name, {})

    def update(self):
        self.netflix_data.update()
