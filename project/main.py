# 自进化数据采集系统 - 主入口
import sys
import os
sys.path.append(os.path.dirname(__file__))

from skills import skill_registry

def show_skills():
    """显示当前技能库"""
    print("\n=== 当前技能库 ===")
    skills = skill_registry.list_skills()
    for name, info in skills.items():
        print(f"\n技能: {name}")
        print(f"  描述: {info['desc']}")
        print(f"  版本: {info['version']}")
        print(f"  场景: {', '.join(info['scenes'])}")

if __name__ == "__main__":
    print("自进化数据采集系统已启动")
    show_skills()
