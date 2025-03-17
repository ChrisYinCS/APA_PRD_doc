import os
import sys
import importlib
from typing import override
from uci.core.logger import get_logger
from uci.server import LYBaseServer, setup, run
from .config import LYServerConfig


def get_app_folders(dir: str):
    for folder in os.listdir(dir):
        path = os.path.join(dir, folder)
        if not os.path.isdir(path):
            continue
        file = os.path.join(path, "__init__.py")
        if not os.path.exists(file):
            continue
        yield folder


def load_apps():
    # 扫描当前目录的文件夹，自动注册app
    dir = os.path.dirname(__file__)
    for folder in get_app_folders(dir):
        try:
            importlib.import_module(f".{folder}", __package__)
            get_logger().info(f"Registered app {folder} successfully")
        except Exception as e:
            get_logger().error(f"Failed to load app {folder}: {e}")


def install_app_requirements():
    dir = os.path.dirname(__file__)
    for folder in get_app_folders(dir):
        try:
            file = os.path.join(dir, folder, "requirements.txt")
            if not os.path.exists(file):
                continue
            print(f"Installing requirements for app {folder}...")
            os.system(f"pip install -r {file}")
        except Exception as e:
            print(
                f"Failed to install requirements for app {folder}: {e}", file=sys.stderr
            )


class LYServer(LYBaseServer[LYServerConfig]):
    @override
    def _get_config_cls(self) -> type[LYServerConfig]:
        return LYServerConfig


if len(sys.argv) == 2 and sys.argv[1] == "--install-requirements":
    install_app_requirements()
    os._exit(0)

# 先加载app，再初始化server，因为初始化server中会执行app的setup
load_apps()
setup(LYServer())
