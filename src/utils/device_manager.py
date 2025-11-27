"""
设备管理器 - 检测和管理推理设备
"""

import platform
import sys


class DeviceManager:
    """设备管理器"""
    
    @staticmethod
    def detect_platform() -> str:
        """
        检测当前平台
        
        Returns:
            'darwin' (macOS), 'linux', 'windows'
        """
        return platform.system().lower()
    
    @staticmethod
    def is_apple_silicon() -> bool:
        """
        检测是否为 Apple Silicon (M1/M2/M3 等)
        
        Returns:
            True 如果是 Apple Silicon
        """
        if platform.system() != "Darwin":
            return False
        
        try:
            # 检查是否为 ARM64 架构
            return platform.machine() == "arm64"
        except Exception:
            return False
    
    @staticmethod
    def check_mps_available() -> bool:
        """
        检查 MPS (Metal Performance Shaders) 是否可用
        
        Returns:
            True 如果 MPS 可用
        """
        try:
            import torch
            return torch.backends.mps.is_available()
        except (ImportError, AttributeError):
            return False
    
    @staticmethod
    def check_cuda_available() -> bool:
        """
        检查 CUDA 是否可用
        
        Returns:
            True 如果 CUDA 可用
        """
        try:
            import torch
            return torch.cuda.is_available()
        except ImportError:
            return False
    
    @staticmethod
    def check_mlx_available() -> bool:
        """
        检查 MLX 是否可用
        
        Returns:
            True 如果 MLX 可用
        """
        try:
            import mlx
            import mlx_lm
            return True
        except ImportError:
            return False
    
    @staticmethod
    def get_recommended_backend() -> str:
        """
        获取推荐的推理后端
        
        Returns:
            'mlx' 或 'pytorch'
        """
        # 如果是 Apple Silicon 且有 MLX,优先使用 MLX
        if DeviceManager.is_apple_silicon() and DeviceManager.check_mlx_available():
            return "mlx"
        
        # 否则使用 PyTorch
        return "pytorch"
    
    @staticmethod
    def get_device_info() -> dict:
        """
        获取设备信息
        
        Returns:
            包含设备信息的字典
        """
        info = {
            "platform": DeviceManager.detect_platform(),
            "machine": platform.machine(),
            "is_apple_silicon": DeviceManager.is_apple_silicon(),
            "mps_available": DeviceManager.check_mps_available(),
            "cuda_available": DeviceManager.check_cuda_available(),
            "mlx_available": DeviceManager.check_mlx_available(),
            "recommended_backend": DeviceManager.get_recommended_backend(),
        }
        
        # 获取 CUDA 信息
        if info["cuda_available"]:
            try:
                import torch
                info["cuda_device_count"] = torch.cuda.device_count()
                info["cuda_device_name"] = torch.cuda.get_device_name(0)
            except Exception:
                pass
        
        return info
    
    @staticmethod
    def print_device_info():
        """打印设备信息"""
        info = DeviceManager.get_device_info()
        
        print("=" * 60)
        print("🖥️  设备信息")
        print("=" * 60)
        print(f"操作系统: {info['platform']}")
        print(f"架构: {info['machine']}")
        print(f"Apple Silicon: {'✅ 是' if info['is_apple_silicon'] else '❌ 否'}")
        print(f"MPS 可用: {'✅ 是' if info['mps_available'] else '❌ 否'}")
        print(f"CUDA 可用: {'✅ 是' if info['cuda_available'] else '❌ 否'}")
        
        if info['cuda_available']:
            print(f"  - GPU 数量: {info.get('cuda_device_count', 0)}")
            print(f"  - GPU 名称: {info.get('cuda_device_name', 'Unknown')}")
        
        print(f"MLX 可用: {'✅ 是' if info['mlx_available'] else '❌ 否'}")
        print(f"\n💡 推荐后端: {info['recommended_backend'].upper()}")
        print("=" * 60)


def main():
    """测试设备管理器"""
    DeviceManager.print_device_info()


if __name__ == "__main__":
    main()
