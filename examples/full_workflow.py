"""完整工作流示例

展示如何使用 AI-DevFlow 完成从需求到代码的完整流程。
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_devflow import DevFlow


def workflow_example():
    """完整工作流示例"""

    # 初始化
    flow = DevFlow(config_path="config.yaml")

    try:
        # 场景: 快速构建一个博客系统 API
        requirement = """
        构建一个博客系统 API，包含以下功能：
        1. 文章 CRUD（标题、内容、标签、状态）
        2. 用户认证（JWT）
        3. 评论功能
        4. 分页和搜索
        """

        tech_stack = "fastapi + sqlalchemy + jwt + postgresql"

        print("🚀 开始工作流...")
        print(f"需求: {requirement.strip()}")
        print(f"技术栈: {tech_stack}")
        print("-" * 60)

        # Step 1: 规划
        print("\n📋 Step 1: 需求规划")
        plan = flow.planner.plan_from_requirement(requirement, tech_stack)
        print(f"规划完成，任务数: {len(plan.tasks)}")

        # Step 2: 生成代码
        print("\n💻 Step 2: 代码生成")
        result = flow.generate(
            requirement=requirement,
            tech_stack=tech_stack,
            output_dir="./output/blog_api",
        )

        if result.success:
            print(f"✅ 生成成功!")
            print(f"   文件数: {len(result.files)}")

            # 列出文件
            print("\n   文件列表:")
            for f in result.files:
                print(f"   - {f.path}")
        else:
            print(f"❌ 生成失败: {result.errors}")

        # Step 3: 统计
        stats = flow.get_token_stats()
        print("\n📊 Token 统计:")
        print(f"   总消耗: {stats.get('total_tokens', 0):,}")
        print(f"   请求次数: {stats.get('requests_count', 0)}")

    finally:
        flow.close()


if __name__ == "__main__":
    workflow_example()