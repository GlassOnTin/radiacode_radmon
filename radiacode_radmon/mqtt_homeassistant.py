#!/usr/bin/env python3
"""MQTT Home Assistant integration for RadiaCode data"""
import asyncio
import json
import logging
import time
from typing import Optional, Dict, Any
from datetime import datetime
import aiomqtt

logger = logging.getLogger(__name__)


class MQTTHomeAssistant:
    """Publishes RadiaCode data to Home Assistant via MQTT with auto-discovery"""
    
    def __init__(self, broker: str, port: int = 1883, username: Optional[str] = None, 
                 password: Optional[str] = None, device_name: str = 'RadiaCode'):
        self.broker = broker
        self.port = port
        self.username = username
        self.password = password
        self.device_name = device_name
        self.device_id = device_name.lower().replace(' ', '_')
        self.discovery_prefix = 'homeassistant'
        self.state_topic = f'radiacode/{self.device_id}/state'
        self.availability_topic = f'radiacode/{self.device_id}/availability'
        self.client: Optional[aiomqtt.Client] = None
        self._connected = False
        self._reconnect_interval = 5  # seconds
        self._last_reconnect_attempt = 0
        
    async def connect(self) -> bool:
        """Connect to MQTT broker"""
        try:
            self.client = aiomqtt.Client(
                hostname=self.broker,
                port=self.port,
                username=self.username,
                password=self.password,
                identifier=f'radiacode_{self.device_id}'
            )
            await self.client.__aenter__()
            self._connected = True
            logger.info(f'Connected to MQTT broker at {self.broker}:{self.port}')
            
            # Publish online status
            await self.client.publish(self.availability_topic, 'online', retain=True)
            
            # Configure Home Assistant Discovery
            await self._configure_discovery()
            
            return True
        except Exception as e:
            logger.error(f'Failed to connect to MQTT broker: {e}')
            self._connected = False
            return False
    
    async def disconnect(self):
        """Disconnect from MQTT broker"""
        if self.client and self._connected:
            try:
                # Publish offline status
                await self.client.publish(self.availability_topic, 'offline', retain=True)
                await self.client.__aexit__(None, None, None)
                logger.info('Disconnected from MQTT broker')
            except Exception as e:
                logger.error(f'Error disconnecting from MQTT: {e}')
            finally:
                self._connected = False
                self.client = None
    
    async def _configure_discovery(self):
        """Configure Home Assistant MQTT Discovery"""
        if not self._connected or not self.client:
            return
            
        # Device info for all sensors
        device_info = {
            'identifiers': [self.device_id],
            'name': self.device_name,
            'model': 'RadiaCode-101/102/103',
            'manufacturer': 'RadiaCode',
            'sw_version': '1.0.0'
        }
        
        # Define sensors with their configurations
        sensors = [
            {
                'name': 'Radiation CPM',
                'unique_id': f'{self.device_id}_cpm',
                'discovery_topic': f'{self.discovery_prefix}/sensor/{self.device_id}_cpm/config',
                'config': {
                    'name': f'{self.device_name} CPM',
                    'unique_id': f'{self.device_id}_cpm',
                    'state_topic': self.state_topic,
                    'availability_topic': self.availability_topic,
                    'value_template': '{{ value_json.cpm }}',
                    'unit_of_measurement': 'CPM',
                    'icon': 'mdi:radioactive',
                    'device': device_info,
                    'state_class': 'measurement'
                }
            },
            {
                'name': 'Radiation Dose Rate',
                'unique_id': f'{self.device_id}_dose_rate',
                'discovery_topic': f'{self.discovery_prefix}/sensor/{self.device_id}_dose_rate/config',
                'config': {
                    'name': f'{self.device_name} Dose Rate',
                    'unique_id': f'{self.device_id}_dose_rate',
                    'state_topic': self.state_topic,
                    'availability_topic': self.availability_topic,
                    'value_template': '{{ value_json.dose_rate }}',
                    'unit_of_measurement': 'µSv/h',
                    'icon': 'mdi:radioactive',
                    'device': device_info,
                    'state_class': 'measurement',
                    'device_class': 'irradiance'
                }
            },
            {
                'name': 'Radiation Count Rate',
                'unique_id': f'{self.device_id}_count_rate',
                'discovery_topic': f'{self.discovery_prefix}/sensor/{self.device_id}_count_rate/config',
                'config': {
                    'name': f'{self.device_name} Count Rate',
                    'unique_id': f'{self.device_id}_count_rate',
                    'state_topic': self.state_topic,
                    'availability_topic': self.availability_topic,
                    'value_template': '{{ value_json.count_rate }}',
                    'unit_of_measurement': 'CPS',
                    'icon': 'mdi:radioactive-circle',
                    'device': device_info,
                    'state_class': 'measurement'
                }
            },
            {
                'name': 'Total Counts',
                'unique_id': f'{self.device_id}_total_counts',
                'discovery_topic': f'{self.discovery_prefix}/sensor/{self.device_id}_total_counts/config',
                'config': {
                    'name': f'{self.device_name} Total Counts',
                    'unique_id': f'{self.device_id}_total_counts',
                    'state_topic': self.state_topic,
                    'availability_topic': self.availability_topic,
                    'value_template': '{{ value_json.total_counts }}',
                    'icon': 'mdi:counter',
                    'device': device_info,
                    'state_class': 'total_increasing'
                }
            },
            {
                'name': 'Duration',
                'unique_id': f'{self.device_id}_duration',
                'discovery_topic': f'{self.discovery_prefix}/sensor/{self.device_id}_duration/config',
                'config': {
                    'name': f'{self.device_name} Measurement Duration',
                    'unique_id': f'{self.device_id}_duration',
                    'state_topic': self.state_topic,
                    'availability_topic': self.availability_topic,
                    'value_template': '{{ value_json.duration }}',
                    'unit_of_measurement': 's',
                    'icon': 'mdi:timer',
                    'device': device_info,
                    'state_class': 'measurement'
                }
            },
            {
                'name': 'Last Update',
                'unique_id': f'{self.device_id}_last_update',
                'discovery_topic': f'{self.discovery_prefix}/sensor/{self.device_id}_last_update/config',
                'config': {
                    'name': f'{self.device_name} Last Update',
                    'unique_id': f'{self.device_id}_last_update',
                    'state_topic': self.state_topic,
                    'availability_topic': self.availability_topic,
                    'value_template': '{{ value_json.timestamp }}',
                    'device_class': 'timestamp',
                    'icon': 'mdi:clock-outline',
                    'device': device_info
                }
            }
        ]
        
        # Publish discovery configurations
        for sensor in sensors:
            try:
                config_json = json.dumps(sensor['config'])
                await self.client.publish(
                    sensor['discovery_topic'],
                    config_json,
                    retain=True
                )
                logger.info(f"Published discovery config for {sensor['name']}")
            except Exception as e:
                logger.error(f"Failed to publish discovery for {sensor['name']}: {e}")
    
    async def ensure_connected(self) -> bool:
        """Ensure MQTT client is connected, attempting reconnection if needed"""
        if self._connected and self.client:
            # Test if connection is still alive
            try:
                # Try a simple publish to test connection
                await self.client.publish(f'radiacode/{self.device_id}/ping', 'ping', retain=False)
                return True
            except Exception:
                self._connected = False
                logger.warning('MQTT connection lost, will attempt reconnection')
        
        # Check if enough time has passed since last reconnect attempt
        current_time = time.time()
        if current_time - self._last_reconnect_attempt < self._reconnect_interval:
            return False
        
        self._last_reconnect_attempt = current_time
        
        # Attempt reconnection
        logger.info('Attempting to reconnect to MQTT broker...')
        
        # First disconnect cleanly if client exists
        if self.client:
            try:
                await self.client.__aexit__(None, None, None)
            except Exception:
                pass
            self.client = None
        
        # Try to reconnect
        return await self.connect()
    
    async def publish_data(self, data: Dict[str, Any]):
        """Publish RadiaCode data to MQTT"""
        # Ensure we're connected (will attempt reconnection if needed)
        if not await self.ensure_connected():
            logger.debug('MQTT client not connected, skipping publish')
            return False
            
        try:
            # Prepare the payload
            payload = {
                'cpm': data.get('cpm', 0),
                'dose_rate': data.get('dose_rate', 0),
                'count_rate': data.get('count_rate', 0),
                'total_counts': data.get('total_counts', 0),
                'duration': data.get('duration', 0),
                'timestamp': data.get('timestamp', datetime.now().isoformat())
            }
            
            # Publish to state topic
            payload_json = json.dumps(payload)
            await self.client.publish(self.state_topic, payload_json)
            logger.debug(f'Published data to MQTT: {payload}')
            return True
            
        except Exception as e:
            logger.error(f'Failed to publish data to MQTT: {e}')
            self._connected = False  # Mark as disconnected so we'll reconnect next time
            return False
    
    async def remove_discovery(self):
        """Remove Home Assistant discovery configuration"""
        if not self._connected or not self.client:
            return
            
        sensors = ['cpm', 'dose_rate', 'count_rate', 'total_counts', 'duration', 'last_update']
        
        for sensor in sensors:
            try:
                discovery_topic = f'{self.discovery_prefix}/sensor/{self.device_id}_{sensor}/config'
                await self.client.publish(discovery_topic, '', retain=True)
                logger.info(f'Removed discovery config for {sensor}')
            except Exception as e:
                logger.error(f'Failed to remove discovery for {sensor}: {e}')