import os
import importlib
from typing import override
from uci.core.logger import get_logger
from uci.server import LYBaseServer, setup, run
from .config import LYServerConfig


def load_apps():
    # 扫描当前目录的文件夹，自动注册app
    dir = os.path.dirname(__file__)
    for folder in os.listdir(dir):
        path = os.path.join(dir, folder)
        if not os.path.isdir(path):
            continue
        file = os.path.join(path, "__init__.py")
        if not os.path.exists(file):
            continue
        try:
            importlib.import_module(f".{folder}", __package__)
            get_logger().info(f"Registered app config {folder} successfully")
        except Exception as e:
            get_logger().error(f"Failed to load app config {folder}: {e}")


class LYServer(LYBaseServer[LYServerConfig]):
    @override
    def _get_config_cls(self) -> type[LYServerConfig]:
        return LYServerConfig

# 先加载app，再初始化server，因为初始化server中会执行app的setup
load_apps()
setup(LYServer())