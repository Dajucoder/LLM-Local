.PHONY: help install install-mlx install-cuda install-cpu run clean test format lint docs

# 默认目标
help:
	@echo "LLM-Local 项目命令"
	@echo "=================="
	@echo ""
	@echo "安装相关:"
	@echo "  make install        - 自动检测平台并安装依赖"
	@echo "  make install-mlx    - 安装 MLX 依赖 (Apple Silicon)"
	@echo "  make install-cuda   - 安装 CUDA 依赖 (NVIDIA GPU)"
	@echo "  make install-cpu    - 安装 CPU 依赖"
	@echo ""
	@echo "运行相关:"
	@echo "  make run            - 启动应用"
	@echo "  make run-mlx        - 使用 MLX 后端启动"
	@echo "  make run-pytorch    - 使用 PyTorch 后端启动"
	@echo "  make info           - 显示设备信息"
	@echo ""
	@echo "开发相关:"
	@echo "  make test           - 运行测试"
	@echo "  make format         - 格式化代码"
	@echo "  make lint           - 代码检查"
	@echo "  make clean          - 清理临时文件"
	@echo ""
	@echo "示例:"
	@echo "  make example-chat   - 运行基础对话示例"
	@echo "  make example-code   - 运行代码助手示例"
	@echo ""

# 安装依赖
install:
	@./run.sh --info

install-mlx:
	@echo "安装 MLX 依赖..."
	pip install -r requirements-mlx.txt

install-cuda:
	@echo "安装 CUDA 依赖..."
	pip install torch --index-url https://download.pytorch.org/whl/cu118
	pip install -r requirements-cuda.txt

install-cpu:
	@echo "安装 CPU 依赖..."
	pip install -r requirements.txt

# 运行应用
run:
	python main.py

run-mlx:
	python main.py --backend mlx

run-pytorch:
	python main.py --backend pytorch

info:
	python main.py --info

# 测试
test:
	@echo "运行测试..."
	python tests/test_device_manager.py
	python tests/test_config_manager.py

# 代码质量
format:
	@echo "格式化代码..."
	black src/ examples/ tests/
	isort src/ examples/ tests/

lint:
	@echo "代码检查..."
	flake8 src/ examples/ tests/ --max-line-length=100

# 示例
example-chat:
	python examples/basic_chat.py

example-code:
	python examples/code_assistant.py

example-batch:
	python examples/batch_processing.py

# 清理
clean:
	@echo "清理临时文件..."
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	@echo "清理完成!"

# 开发环境设置
dev-install:
	pip install -e ".[dev]"
	pre-commit install

# 文档
docs:
	@echo "文档位置:"
	@echo "  README.md          - 项目主文档"
	@echo "  QUICKSTART.md      - 快速开始"
	@echo "  docs/installation.md - 安装指南"
	@echo "  docs/model_guide.md  - 模型指南"
	@echo "  docs/usage.md        - 使用示例"
