"""基础使用示例"""

import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_devflow import DevFlow, Config


def main():
    """基础使用示例"""

    # 方式 1: 使用默认配置（需要设置环境变量）
    # flow = DevFlow()

    # 方式 2: 指定配置文件
    flow = DevFlow(config_path="config.yaml")

    try:
        # 示例 1: 生成一个 FastAPI 项目
        print("=" * 60)
        print("示例 1: 生成 FastAPI 用户管理系统")
        print("=" * 60)

        result = flow.generate(
            requirement="创建一个用户管理系统，包含注册、登录、个人信息修改功能",
            tech_stack="fastapi + sqlalchemy + postgresql",
            output_dir="./output/user_system",
        )

        if result.success:
            print(f"\n✅ 项目生成成功!")
            print(f"   输出目录: {result.project_path}")
            print(f"   文件数量: {len(result.files)}")
            print(f"   Token 消耗: {result.token_usage.get('total_tokens', 0)}")
        else:
            print(f"\n❌ 生成失败: {result.errors}")

        # 示例 2: 代码审查
        print("\n" + "=" * 60)
        print("示例 2: 代码审查")
        print("=" * 60)

        sample_code = """
def divide(a, b):
    return a / b
"""

        review_result = flow.review_code(
            code=sample_code,
            file_path="math_utils.py",
        )

        print(f"\n审查结果:")
        print(review_result.test_content[:500])

    finally:
        # 打印 Token 统计
        stats = flow.get_token_stats()
        print("\n" + "=" * 60)
        print("Token 使用统计")
        print("=" * 60)
        print(f"  总 Token 数: {stats.get('total_tokens', 0)}")
        print(f"  请求次数: {stats.get('requests_count', 0)}")

        flow.close()


if __name__ == "__main__":
    main()