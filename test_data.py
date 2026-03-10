"""
数据测试脚本
验证tactics.tools数据获取是否正常
"""

import sys
from tft_data_parser import TFTDataParser


def test_data_fetch():
    """测试数据获取"""
    print("=" * 60)
    print("云顶之弈S16数据测试")
    print("=" * 60)
    
    parser = TFTDataParser()
    
    # 测试1: 获取buildId
    print("\n[测试1] 获取buildId...")
    try:
        build_id = parser.get_build_id()
        print(f"  ✓ buildId: {build_id}")
    except Exception as e:
        print(f"  ✗ 失败: {e}")
        return False
    
    # 测试2: 获取数据
    print("\n[测试2] 获取API数据...")
    try:
        data = parser.fetch_data()
        if data:
            units_count = len(data.get('units', {}))
            traits_count = len(data.get('traits', {}))
            items_count = len(data.get('items', {}))
            print(f"  ✓ 获取成功")
            print(f"    - 弈子: {units_count}个")
            print(f"    - 羁绊: {traits_count}个")
            print(f"    - 装备: {items_count}个")
        else:
            print(f"  ✗ 获取失败")
            return False
    except Exception as e:
        print(f"  ✗ 失败: {e}")
        return False
    
    # 测试3: 解析数据
    print("\n[测试3] 解析数据...")
    try:
        parser.update_data()
        print(f"  ✓ 解析成功")
        print(f"    - 弈子: {len(parser.units)}个")
        print(f"    - 羁绊: {len(parser.traits)}个")
        print(f"    - 装备: {len(parser.items)}个")
    except Exception as e:
        print(f"  ✗ 失败: {e}")
        return False
    
    # 测试4: 显示顶级弈子
    print("\n[测试4] 顶级弈子推荐...")
    for cost in [1, 2, 3, 4, 5]:
        units = parser.get_top_units(cost=cost, limit=3)
        print(f"\n  {cost}费卡推荐:")
        for u in units:
            print(f"    - {u.name}: 前四率{u.top4:.1%}, 胜率{u.won:.1%}")
            if u.top_items:
                items = ", ".join([item[0] for item in u.top_items[:2]])
                print(f"      推荐装备: {items}")
    
    # 测试5: 保存缓存
    print("\n[测试5] 保存缓存...")
    try:
        parser.save_cache()
        print(f"  ✓ 缓存已保存")
    except Exception as e:
        print(f"  ✗ 失败: {e}")
    
    print("\n" + "=" * 60)
    print("所有测试通过!")
    print("=" * 60)
    return True


def test_offline_data():
    """测试离线数据"""
    print("\n" + "=" * 60)
    print("离线数据测试")
    print("=" * 60)
    
    import json
    import os
    
    if not os.path.exists('offline_data.json'):
        print("✗ 离线数据文件不存在")
        return False
    
    with open('offline_data.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"\n版本: {data.get('version', '未知')}")
    print(f"最后更新: {data.get('last_update', '未知')}")
    print(f"弈子: {len(data.get('units', {}))}个")
    print(f"羁绊: {len(data.get('traits', {}))}个")
    print(f"装备: {len(data.get('items', {}))}个")
    print(f"推荐阵容: {len(data.get('comps', []))}套")
    
    print("\n推荐阵容:")
    for comp in data.get('comps', []):
        print(f"  - {comp.get('name', '未知')}")
        print(f"    核心: {', '.join(comp.get('units', [])[:4])}")
    
    print("\n✓ 离线数据测试通过")
    return True


if __name__ == "__main__":
    print("\n选择测试项目:")
    print("1. 在线数据测试 (需要联网)")
    print("2. 离线数据测试")
    print("3. 全部测试")
    
    choice = input("\n选择 (1-3): ").strip()
    
    if choice == "1":
        success = test_data_fetch()
    elif choice == "2":
        success = test_offline_data()
    elif choice == "3":
        success1 = test_data_fetch()
        success2 = test_offline_data()
        success = success1 and success2
    else:
        print("无效选择")
        sys.exit(1)
    
    if success:
        print("\n✓ 测试完成")
        sys.exit(0)
    else:
        print("\n✗ 测试失败")
        sys.exit(1)
