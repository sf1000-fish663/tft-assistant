"""
云顶之弈S16辅助工具 - 极简版
仅使用Python标准库，无需安装任何依赖
"""

import json
import os
import sys

# ============== 离线数据 (嵌入代码中) ==============
UNITS_DATA = {
    # 1费卡
    "克格莫": {"cost": 1, "traits": ["迅捷射手", "源计划"], "top_items": ["鬼索的狂暴之刃", "巨人杀手"], "tier": "S"},
    "贾克斯": {"cost": 1, "traits": ["堡垒卫士", "源计划"], "top_items": ["泰坦的坚决", "饮血剑"], "tier": "A"},
    "厄运小姐": {"cost": 1, "traits": ["强袭射手", "幻灵战队"], "top_items": ["朔极之矛", "珠光护手"], "tier": "B"},
    "维迦": {"cost": 1, "traits": ["法师", "天才"], "top_items": ["蓝霸符", "珠光护手"], "tier": "A"},
    "瑟提": {"cost": 1, "traits": ["斗士", "福牛守护者"], "top_items": ["泰坦的坚决", "饮血剑"], "tier": "B"},
    
    # 2费卡
    "阿卡丽": {"cost": 2, "traits": ["杀手", "迅捷战士"], "top_items": ["无尽之刃", "巨人杀手"], "tier": "A"},
    "格雷福斯": {"cost": 2, "traits": ["强袭射手", "迅捷战士"], "top_items": ["饮血剑", "无尽之刃"], "tier": "B"},
    "辛德拉": {"cost": 2, "traits": ["法师", "唤灵者"], "top_items": ["蓝霸符", "珠光护手"], "tier": "A"},
    "薇古丝": {"cost": 2, "traits": ["法师", "幻灵战队"], "top_items": ["石像鬼石板甲", "狂徒铠甲"], "tier": "B"},
    "扎克": {"cost": 2, "traits": ["斗士", "霸主"], "top_items": ["狂徒铠甲", "石像鬼石板甲"], "tier": "B"},
    
    # 3费卡
    "伊泽瑞尔": {"cost": 3, "traits": ["神射手", "迅捷射手"], "top_items": ["最后的轻语", "无尽之刃"], "tier": "A"},
    "盖伦": {"cost": 3, "traits": ["护卫", "源计划"], "top_items": ["狂徒铠甲", "石像鬼石板甲"], "tier": "B"},
    "卡尔玛": {"cost": 3, "traits": ["法师", "唤灵者"], "top_items": ["蓝霸符", "珠光护手"], "tier": "A"},
    "妮蔻": {"cost": 3, "traits": ["法师", "幻灵战队"], "top_items": ["离子火花", "日炎斗篷"], "tier": "B"},
    "永恩": {"cost": 3, "traits": ["迅捷战士", "杀手"], "top_items": ["饮血剑", "泰坦的坚决"], "tier": "S"},
    "泽丽": {"cost": 3, "traits": ["神射手", "源计划"], "top_items": ["鬼索的狂暴之刃", "巨人杀手"], "tier": "A"},
    "劫": {"cost": 3, "traits": ["杀手", "源计划"], "top_items": ["无尽之刃", "正义之手"], "tier": "A"},
    
    # 4费卡
    "安妮": {"cost": 4, "traits": ["法师", "幻灵战队"], "top_items": ["蓝霸符", "珠光护手"], "tier": "S"},
    "厄斐琉斯": {"cost": 4, "traits": ["神射手", "迅捷射手"], "top_items": ["鬼索的狂暴之刃", "无尽之刃"], "tier": "S"},
    "艾希": {"cost": 4, "traits": ["神射手", "源计划"], "top_items": ["最后的轻语", "无尽之刃"], "tier": "A"},
    "布兰德": {"cost": 4, "traits": ["法师", "源计划"], "top_items": ["蓝霸符", "珠光护手"], "tier": "A"},
    "凯特琳": {"cost": 4, "traits": ["神射手", "战略家"], "top_items": ["无尽之刃", "最后的轻语"], "tier": "A"},
    "科加斯": {"cost": 4, "traits": ["斗士", "霸主"], "top_items": ["狂徒铠甲", "石像鬼石板甲"], "tier": "B"},
    "费德提克": {"cost": 4, "traits": ["法师", "霸主"], "top_items": ["珠光护手", "灭世者的死亡之帽"], "tier": "A"},
    "纳尔": {"cost": 4, "traits": ["斗士", "幻灵战队"], "top_items": ["泰坦的坚决", "饮血剑"], "tier": "A"},
    "杰斯": {"cost": 4, "traits": ["战略家", "源计划"], "top_items": ["朔极之矛", "巨人杀手"], "tier": "B"},
    "乐芙兰": {"cost": 4, "traits": ["法师", "战略家"], "top_items": ["蓝霸符", "珠光护手"], "tier": "S"},
    "瑟庄妮": {"cost": 4, "traits": ["护卫", "斗士"], "top_items": ["狂徒铠甲", "石像鬼石板甲"], "tier": "B"},
    "霞": {"cost": 4, "traits": ["神射手", "迅捷射手"], "top_items": ["鬼索的狂暴之刃", "无尽之刃"], "tier": "A"},
    "吉格斯": {"cost": 4, "traits": ["法师", "战略家"], "top_items": ["蓝霸符", "珠光护手"], "tier": "B"},
    
    # 5费卡
    "亚托克斯": {"cost": 5, "traits": ["霸主", "福牛守护者"], "top_items": ["饮血剑", "泰坦的坚决"], "tier": "A"},
    "奥罗拉": {"cost": 5, "traits": ["法师", "幻灵战队"], "top_items": ["蓝霸符", "灭世者的死亡之帽"], "tier": "S"},
    "古拉加斯": {"cost": 5, "traits": ["斗士", "福牛守护者"], "top_items": ["狂徒铠甲", "石像鬼石板甲"], "tier": "B"},
    "玛尔扎哈": {"cost": 5, "traits": ["法师", "霸主"], "top_items": ["蓝霸符", "珠光护手"], "tier": "A"},
    "娜美": {"cost": 5, "traits": ["法师", "唤灵者"], "top_items": ["蓝霸符", "海克斯科技枪刃"], "tier": "A"},
    "锐雯": {"cost": 5, "traits": ["迅捷战士", "源计划"], "top_items": ["饮血剑", "泰坦的坚决"], "tier": "S"},
    "莎弥拉": {"cost": 5, "traits": ["神射手", "杀手"], "top_items": ["无尽之刃", "最后的轻语"], "tier": "S"},
    "佛耶戈": {"cost": 5, "traits": ["杀手", "霸主"], "top_items": ["正义之手", "无尽之刃"], "tier": "S"},
    "佐伊": {"cost": 5, "traits": ["法师", "幻灵战队"], "top_items": ["蓝霸符", "珠光护手"], "tier": "S"},
}

COMPS = [
    {
        "name": "源计划射手",
        "units": ["克格莫", "贾克斯", "厄运小姐", "艾希", "泽丽", "凯特琳"],
        "core": "克格莫/艾希",
        "level": "6级D克格莫, 8级找艾希"
    },
    {
        "name": "法师阵容",
        "units": ["维迦", "辛德拉", "卡尔玛", "妮蔻", "乐芙兰", "佐伊", "奥罗拉"],
        "core": "维迦/佐伊",
        "level": "6级D维迦, 8级找佐伊"
    },
    {
        "name": "迅捷战士",
        "units": ["贾克斯", "阿卡丽", "格雷福斯", "永恩", "锐雯"],
        "core": "永恩/锐雯",
        "level": "7级D永恩, 9级找锐雯"
    },
    {
        "name": "神射手",
        "units": ["厄运小姐", "伊泽瑞尔", "凯特琳", "厄斐琉斯", "莎弥拉"],
        "core": "厄斐琉斯/莎弥拉",
        "level": "7级D烬, 8级找厄斐琉斯"
    },
    {
        "name": "95至尊",
        "units": ["佐伊", "奥罗拉", "锐雯", "莎弥拉", "佛耶戈"],
        "core": "5费大哥",
        "level": "9级找5费2星"
    }
]


def clear_screen():
    """清屏"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header():
    """打印标题"""
    print("=" * 60)
    print("          云顶之弈S16辅助工具 - 极简版")
    print("=" * 60)


def print_menu():
    """打印菜单"""
    print("\n【主菜单】")
    print("1. 输入当前状态 (等级/金币/商店)")
    print("2. 查看推荐阵容")
    print("3. 查看弈子图鉴")
    print("4. 查看装备推荐")
    print("5. 金币管理建议")
    print("0. 退出")


def get_recommendations(level: int, gold: int) -> list:
    """根据等级获取推荐弈子"""
    if level <= 4:
        target_costs = [1, 2]
    elif level <= 6:
        target_costs = [2, 3]
    elif level <= 7:
        target_costs = [3, 4]
    else:
        target_costs = [4, 5]
    
    recommendations = []
    for name, data in UNITS_DATA.items():
        if data["cost"] in target_costs and data["tier"] in ["S", "A"]:
            recommendations.append({
                "name": name,
                "cost": data["cost"],
                "tier": data["tier"],
                "items": data["top_items"]
            })
    
    # 按费用和tier排序
    tier_order = {"S": 0, "A": 1, "B": 2}
    recommendations.sort(key=lambda x: (x["cost"], tier_order.get(x["tier"], 3)))
    
    return recommendations[:12]


def analyze_shop(shop_units: list, level: int, gold: int) -> list:
    """分析商店"""
    results = []
    recommendations = get_recommendations(level, gold)
    rec_names = [r["name"] for r in recommendations]
    
    for unit_name in shop_units:
        unit_name = unit_name.strip()
        if not unit_name:
            continue
            
        if unit_name not in UNITS_DATA:
            results.append({
                "name": unit_name,
                "cost": "?",
                "recommendation": "未识别",
                "should_buy": False
            })
            continue
        
        data = UNITS_DATA[unit_name]
        cost = data["cost"]
        
        # 判断逻辑
        if gold < cost:
            results.append({
                "name": unit_name,
                "cost": cost,
                "recommendation": f"金币不足(需{cost})",
                "should_buy": False
            })
        elif unit_name in rec_names:
            results.append({
                "name": unit_name,
                "cost": cost,
                "recommendation": "★★★ 强烈推荐!",
                "should_buy": True,
                "items": data["top_items"]
            })
        elif level < 5 and cost >= 4:
            results.append({
                "name": unit_name,
                "cost": cost,
                "recommendation": f"等级{level}不建议拿{cost}费",
                "should_buy": False
            })
        elif level >= 7 and gold < 33:
            results.append({
                "name": unit_name,
                "cost": cost,
                "recommendation": "建议存钱(留33金币)",
                "should_buy": False
            })
        else:
            results.append({
                "name": unit_name,
                "cost": cost,
                "recommendation": "可买但不优先",
                "should_buy": False
            })
    
    return results


def input_state():
    """输入当前状态"""
    clear_screen()
    print_header()
    
    print("\n【输入当前状态】")
    
    try:
        level = int(input("当前等级 (1-9): "))
        gold = int(input("当前金币: "))
        
        print("\n商店5个弈子 (用空格分隔):")
        print("例如: 克格莫 贾克斯 厄运小姐 艾希 泽丽")
        shop_input = input("> ").strip()
        shop_units = shop_input.split() if shop_input else []
        
        # 分析
        print("\n" + "=" * 60)
        print("【分析结果】")
        print("=" * 60)
        
        # 显示推荐
        print(f"\n等级{level} 推荐拿牌:")
        recommendations = get_recommendations(level, gold)
        for i, rec in enumerate(recommendations[:8], 1):
            tier_symbol = "★" if rec["tier"] == "S" else ""
            print(f"  {i}. [{rec['cost']}费] {rec['name']} {tier_symbol}")
            print(f"     推荐装备: {', '.join(rec['items'])}")
        
        # 分析商店
        if shop_units:
            print(f"\n【商店分析】")
            analysis = analyze_shop(shop_units, level, gold)
            for item in analysis:
                symbol = "✓" if item.get("should_buy") else "✗"
                print(f"  {symbol} [{item['cost']}费] {item['name']}: {item['recommendation']}")
                if item.get("items"):
                    print(f"      装备: {', '.join(item['items'])}")
        
        # 金币建议
        print(f"\n【金币管理】")
        if level >= 7 and gold < 33:
            print(f"  ⚠ 建议存钱! 当前{gold}金币, 升级后至少留33金币")
        elif level >= 8 and gold < 33:
            print(f"  ⚠ 建议存钱! 当前{gold}金币, 拉9级至少留20金币")
        else:
            print(f"  ✓ 金币充足 ({gold})")
        
    except ValueError:
        print("输入无效!")
    
    input("\n按回车继续...")


def show_comps():
    """显示推荐阵容"""
    clear_screen()
    print_header()
    
    print("\n【推荐阵容】")
    for i, comp in enumerate(COMPS, 1):
        print(f"\n{i}. {comp['name']}")
        print(f"   核心: {comp['core']}")
        print(f"   弈子: {', '.join(comp['units'][:6])}")
        print(f"   节奏: {comp['level']}")
    
    input("\n按回车继续...")


def show_units():
    """显示弈子图鉴"""
    clear_screen()
    print_header()
    
    print("\n【弈子图鉴】")
    print("\n1费卡 (S级):")
    for name, data in UNITS_DATA.items():
        if data["cost"] == 1 and data["tier"] == "S":
            print(f"  ★ {name} - {', '.join(data['traits'])}")
    
    print("\n2费卡 (S/A级):")
    for name, data in UNITS_DATA.items():
        if data["cost"] == 2 and data["tier"] in ["S", "A"]:
            print(f"  {'★' if data['tier']=='S' else ' '} {name} - {', '.join(data['traits'])}")
    
    print("\n3费卡 (S/A级):")
    for name, data in UNITS_DATA.items():
        if data["cost"] == 3 and data["tier"] in ["S", "A"]:
            print(f"  {'★' if data['tier']=='S' else ' '} {name} - {', '.join(data['traits'])}")
    
    print("\n4费卡 (S/A级):")
    for name, data in UNITS_DATA.items():
        if data["cost"] == 4 and data["tier"] in ["S", "A"]:
            print(f"  {'★' if data['tier']=='S' else ' '} {name} - {', '.join(data['traits'])}")
    
    print("\n5费卡 (S级):")
    for name, data in UNITS_DATA.items():
        if data["cost"] == 5 and data["tier"] == "S":
            print(f"  ★ {name} - {', '.join(data['traits'])}")
    
    input("\n按回车继续...")


def show_items():
    """显示装备推荐"""
    clear_screen()
    print_header()
    
    print("\n【热门装备搭配】")
    
    # 按弈子显示装备
    print("\n【主C装备】")
    main_carries = ["克格莫", "厄斐琉斯", "永恩", "乐芙兰", "莎弥拉", "佛耶戈", "佐伊"]
    for name in main_carries:
        if name in UNITS_DATA:
            data = UNITS_DATA[name]
            print(f"\n{name} ({data['cost']}费):")
            for i, item in enumerate(data["top_items"][:3], 1):
                print(f"  {i}. {item}")
    
    input("\n按回车继续...")


def gold_guide():
    """金币管理建议"""
    clear_screen()
    print_header()
    
    print("\n【金币管理指南】")
    
    print("\n1. 升级时机:")
    print("   - 2-1升4级 (如果连胜)")
    print("   - 2-5升5级")
    print("   - 3-2升6级")
    print("   - 4-1升7级")
    print("   - 4-5升8级")
    print("   - 5-5升9级 (如果血量健康)")
    
    print("\n2. 金币保留策略:")
    print("   - 拉7级后至少留 33金币")
    print("   - 拉8级后至少留 33金币")
    print("   - 拉9级后至少留 20金币")
    
    print("\n3. D牌时机:")
    print("   - 1费主C: 5级D")
    print("   - 2费主C: 6级D")
    print("   - 3费主C: 7级D")
    print("   - 4费主C: 8级D")
    print("   - 5费主C: 9级D")
    
    print("\n4. 利息管理:")
    print("   - 尽量保持50金币吃满利息")
    print("   - 血量低于30时停止吃利息")
    print("   - 连胜/连败时优先考虑人口")
    
    input("\n按回车继续...")


def main():
    """主函数"""
    while True:
        clear_screen()
        print_header()
        print_menu()
        
        choice = input("\n选择 (0-5): ").strip()
        
        if choice == "1":
            input_state()
        elif choice == "2":
            show_comps()
        elif choice == "3":
            show_units()
        elif choice == "4":
            show_items()
        elif choice == "5":
            gold_guide()
        elif choice == "0":
            print("\n感谢使用!")
            break
        else:
            print("无效选择!")
            input("按回车继续...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n已退出")
        sys.exit(0)
