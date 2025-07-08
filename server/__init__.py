import os
import sys
import importlib
from typing import Generator, override
from uci.core.logger import get_logger
from uci.server import LYBaseServer, setup, run
from .config import LYServerConfig


# 加载app的深度，默认加载2层，即加载server/app_xxx/__init__.py 或 server/xxx/app_xxx/__init__.py
DEFAULT_LOAD_APP_DEPTH = 2


def get_app_path_list(
    dir: str, depth: int = DEFAULT_LOAD_APP_DEPTH
) -> Generator[str, None, None]:
    if depth <= 0:
        return
    for folder in os.listdir(dir):
        path = os.path.join(dir, folder)
        if not os.path.isdir(path):
            continue
        file = os.path.join(path, "__init__.py")
        if os.path.exists(file):
            yield path
            continue
        file = os.path.join(path, "__init__.pyc")
        if os.path.exists(file):
            yield path
            continue
        for path in get_app_path_list(path, depth - 1):
            yield path


def load_apps():
    # 扫描当前目录的文件夹，自动注册app
    dir = os.path.dirname(__file__)
    for path in get_app_path_list(dir):
        path = os.path.relpath(path, dir)
        path = path.replace(os.path.sep, ".")
        try:
            importlib.import_module(f".{path}", __package__)
            get_logger().info(f"Load app {path} successfully")
        except Exception as e:
            get_logger().error(f"Failed to load app {path}: {e}")


def install_app_requirements():
    dir = os.path.dirname(__file__)
    for path in get_app_path_list(dir):
        try:
            file = os.path.join(path, "requirements.txt")
            if not os.path.exists(file):
                continue
            print(f"Installing requirements for app {path}...")
            os.system(f"pip install -r {file}")
        except Exception as e:
            print(
                f"Failed to install requirements for app {path}: {e}", file=sys.stderr
            )


class LYServer(LYBaseServer[LYServerConfig]):
    @override
    def _get_config_cls(self) -> type[LYServerConfig]:
        return LYServerConfig


if len(sys.argv) == 2 and sys.argv[1] == "--install-requirements":
    install_app_requirements()
    # 需要强制退出
    os._exit(0)  # type: ignore

# 先加载app，再初始化server，因为初始化server中会执行app的setup
load_apps()
setup(LYServer())
