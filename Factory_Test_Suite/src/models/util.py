import sys
import configparser
import re
import time
import argparse
from os import path, getcwd
from datetime import datetime
# from typing import Callable, TypeVar


# T = TypeVar('T')

# def retry(func: Callable[[], T], max_times: int = 5, timeout: float = 5, interval: float = 0.1) -> T:
#     start_ts = time.time()
#     err_times = 0
#     last_err = None
#     while err_times < max_times and (time.time() - start_ts) < timeout:
#         try:
#             result = func()
#             return result
#         except BaseException as err:
#             err_times += 1
#             last_err = err
#             time.sleep(interval)
#             continue
#     raise last_err

def read_config(filename: str,section: str = 'DEFAULT'):
    print(f"Reading config file: {filename}")
    if not path.exists(filename):
        raise Exception(filename)
    config = configparser.ConfigParser()
    config.read(filename)
   
    config_dict = {}
    for key, value in config[section].items():
        config_dict[key] = value
    return config_dict

def parse_lux_command(result: str):
    split_result = re.split(r'(SUCCESS|FAIL):([^\r\n]*)', result)
    if len(split_result) > 1:
        return [text.strip() for text in split_result[1:3]]
    raise Exception('WRONG_OUTPUT_FORMAT')

def get_app_path():
    if getattr(sys, 'frozen', False):
        return path.dirname(sys.executable)
    return path.join(getcwd(), path.dirname(sys.argv[0]))

def get_app_name():
    basename = path.basename(sys.argv[0])
    return path.splitext(basename)[0]

def get_config_path(filename = 'config/test.ini'):
    app_path = get_app_path()
    return path.join(app_path, filename)

def get_log_path():
    app_name = get_app_name()
    app_path = get_app_path()
    postfix = datetime.strftime(datetime.now(), '%Y-%m-%d')
    return path.join(app_path, 'log', app_name + f'.log.{postfix}')

def get_device_log_path(device_id: str):
    app_name = get_app_name()
    app_path = get_app_path()
    timestamp = datetime.strftime(datetime.now(), '%Y%m%d%H%M%S')
    return path.join(app_path, 'log', f'{app_name}.{device_id}.{timestamp}.log')


def comma_separated_list(value):
    if value:
        return value.split(',')
    else:
        return []

def format_valid_mac(mac_address: str) -> str:
    pattern = r'^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$'

    formatted_mac = mac_address
    if len(mac_address) == 12:
        formatted_mac = ':'.join(mac_address[i:i+2] for i in range(0, 12, 2))
    elif re.match(pattern, mac_address):
        formatted_mac = re.sub(r'[:-]', ':', mac_address)
    else:
        raise Exception('INVALID_MAC_ADDR')

    if re.match(pattern, formatted_mac):
        return formatted_mac
    raise Exception('INVALID_MAC_ADDR')

def calculate_time_difference(start_time: float) -> str:
    end_time = time.time()
    execution_time = end_time - start_time
    return str(float(execution_time))
