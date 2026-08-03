"""共享 CARLA 工具函数。"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

CARLA_ROOT = Path(r"D:\CARLA")
CARLA_PYTHON_ROOT = CARLA_ROOT / "PythonAPI" / "carla"
sys.path.insert(0, str(CARLA_PYTHON_ROOT))

import carla


def connect(host: str = "127.0.0.1", port: int = 2000, timeout: float = 20.0) -> carla.Client:
    """连接 CARLA 服务器并等待世界加载。"""
    client = carla.Client(host, port)
    client.set_timeout(timeout)
    world = client.get_world()
    world.wait_for_tick()
    return client


def spawn_vehicle(
    world: carla.World,
    blueprint_name: str = "vehicle.tesla.model3",
    spawn_index: int = 0,
) -> carla.Vehicle:
    """生成一辆车。"""
    bp = world.get_blueprint_library().filter(blueprint_name)[0]
    spawn_points = world.get_map().get_spawn_points()
    point = spawn_points[spawn_index % len(spawn_points)]
    return world.spawn_actor(bp, point)


def set_weather(world: carla.World, weather_name: str) -> None:
    """设置天气。支持: clear, rain, fog, night, sunset。"""
    presets = {
        "clear": carla.WeatherParameters.ClearNoon,
        "rain": carla.WeatherParameters(
            cloudiness=90, precipitation=70, precipitation_deposits=80,
            wind_intensity=30, sun_azimuth_angle=0, sun_altitude_angle=40,
            wetness=95, fog_density=30, fog_distance=50, fog_falloff=0.5,
        ),
        "fog": carla.WeatherParameters(
            cloudiness=60, precipitation=0, precipitation_deposits=0,
            wind_intensity=10, sun_azimuth_angle=0, sun_altitude_angle=30,
            wetness=0, fog_density=85, fog_distance=10, fog_falloff=2.0,
        ),
        "night": carla.WeatherParameters(
            cloudiness=10, precipitation=0, precipitation_deposits=0,
            wind_intensity=5, sun_azimuth_angle=0, sun_altitude_angle=-30,
            wetness=0, fog_density=5, fog_distance=1000,
        ),
        "sunset": carla.WeatherParameters(
            cloudiness=20, precipitation=0, precipitation_deposits=0,
            wind_intensity=5, sun_azimuth_angle=0, sun_altitude_angle=10,
            wetness=0, fog_density=5, fog_distance=1000,
        ),
    }
    if weather_name in presets:
        world.set_weather(presets[weather_name])


def get_spectator_transform(vehicle: carla.Vehicle, mode: str = "follow") -> carla.Transform:
    """获取观察者位置。mode: follow, front, side, cockpit。"""
    transform = vehicle.get_transform()
    if mode == "follow":
        offset = transform.get_forward_vector() * -8
        offset.z = 5
    elif mode == "front":
        offset = transform.get_forward_vector() * 15
        offset.z = 4
    elif mode == "side":
        offset = transform.get_right_vector() * 10
        offset.z = 4
    elif mode == "cockpit":
        offset = transform.get_forward_vector() * 1.5
        offset.z = 1.4
    else:
        offset = carla.Vector3D(0, 0, 0)
    loc = transform.location + offset
    rot = transform.rotation
    return carla.Transform(loc, rot)


def cleanup_actors(world: carla.World) -> None:
    """清理所有 actor。"""
    for actor in world.get_actors():
        if actor.type_id.startswith("vehicle.") or actor.type_id.startswith("sensor."):
            actor.destroy()
