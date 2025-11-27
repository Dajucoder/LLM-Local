"""
设备管理器测试
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.device_manager import DeviceManager


def test_detect_platform():
    """测试平台检测"""
    platform = DeviceManager.detect_platform()
    assert platform in ["darwin", "linux", "windows"]
    print(f"✅ 平台检测: {platform}")


def test_get_device_info():
    """测试获取设备信息"""
    info = DeviceManager.get_device_info()
    assert "platform" in info
    assert "recommended_backend" in info
    print(f"✅ 设备信息获取成功")
    print(f"  推荐后端: {info['recommended_backend']}")


def test_print_device_info():
    """测试打印设备信息"""
    DeviceManager.print_device_info()
    print("✅ 设备信息打印成功")


if __name__ == "__main__":
    print("运行设备管理器测试...\n")
    test_detect_platform()
    test_get_device_info()
    print()
    test_print_device_info()
    print("\n✅ 所有测试通过!")
