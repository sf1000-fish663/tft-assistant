"""
云顶之弈S16辅助工具 - 轻量版
无需OCR, 使用快捷键手动输入, 纯提示
适合网吧环境
"""

import cv2
import numpy as np
import keyboard
import json
import os
import time
from typing import Dict, List, Optional
from dataclasses import dataclass, field

# ============== 热键配置 ==============
HOTKEYS = {
    'toggle_pause': 'num lock',
    'emergency_stop': 'num decimal',
    'show_recommendations': 'num 1',
    'input_gold': 'num 7',
    'input_level': 'num 8',
    'input_shop': 'num 9',
    'clear_shop': 'num subtract',
}


@dataclass
class GameState:
    """游戏状态"""
    gold: int = 0
    level: int = 1
    shop_units: List[str] = field(default_factory=list)
    owned_units: Dict[str, int] = field(default_factory=dict)


class OverlayWindow:
    """OpenCV覆盖层窗口"""
    
    def __init__(self, window_name: str = "TFT Assistant Lite"):
        self.window_name = window_name
        self.width = 450
        self.height = 700
        self.x_pos = 1470
        self.y_pos = 50
        
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.setWindowProperty(self.window_name, cv2.WND_PROP_TOPMOST, 1)
        cv2.moveWindow(self.window_name, self.x_pos, self.y_pos)
        cv2.resizeWindow(self.window_name, self.width, self.height)
        
        self.bg_color = (25, 25, 25)
        self.text_color = (255, 255, 255)
        self.highlight_color = (0, 255, 100)
        self.warning_color = (0, 200, 255)
    
    def create_overlay(self, content: Dict) -> np.ndarray:
        """创建覆盖层"""
        overlay = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        overlay[:] = self.bg_color
        
        y = 25
        
        # 标题
        cv2.putText(overlay, "云顶之弈S16助手", (15, y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.9, self.highlight_color, 2)
        y += 35
        
        # 游戏状态
        if 'game_state' in content:
            gs = content['game_state']
            cv2.putText(overlay, f"等级: {gs.get('level', '?')}  金币: {gs.get('gold', '?')}", 
                       (15, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, self.text_color, 1)
            y += 30
        
        # 商店分析
        if 'shop' in content and content['shop']:
            y += 10
            cv2.putText(overlay, "=== 当前商店 ===", (15, y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, self.highlight_color, 1)
            y += 25
            
            for item in content['shop']:
                name = item.get('name', '未知')
                cost = item.get('cost', '?')
                rec = item.get('recommendation', '')
                
                if '推荐' in rec:
                    color = self.highlight_color
                    symbol = "✓"
                elif '不建议' in rec:
                    color = (0, 0, 255)
                    symbol = "✗"
                else:
                    color = self.text_color
                    symbol = "?"
                
                text = f"{symbol} [{cost}费] {name}"
                cv2.putText(overlay, text, (15, y), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 1)
                y += 22
        
        # 推荐阵容
        if 'recommendations' in content:
            y += 10
            cv2.putText(overlay, "=== 推荐拿牌 ===", (15, y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, self.highlight_color, 1)
            y += 25
            
            for rec in content['recommendations'][:10]:
                name = rec.get('name', '未知')
                cost = rec.get('cost', '?')
                top4 = rec.get('top4', 0)
                
                text = f"[{cost}费] {name}"
                cv2.putText(overlay, text, (15, y), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.55, self.text_color, 1)
                y += 20
                
                if rec.get('top_items'):
                    items = ", ".join([i[0] for i in rec['top_items'][:2]])
                    cv2.putText(overlay, f"  装备: {items}", (15, y), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.45, self.warning_color, 1)
                    y += 18
        
        # 状态
        y += 10
        status = content.get('status', {})
        running = "运行中" if status.get('running') else "已暂停"
        cv2.putText(overlay, f"状态: {running}", (15, y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.highlight_color, 1)
        
        # 热键提示
        y = self.height - 100
        cv2.putText(overlay, "=== 热键 ===", (15, y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.warning_color, 1)
        y += 22
        cv2.putText(overlay, "Num7:输入金币  Num8:输入等级", (15, y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.text_color, 1)
        y += 20
        cv2.putText(overlay, "Num9:输入商店  Num-:清空商店", (15, y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.text_color, 1)
        y += 20
        cv2.putText(overlay, "NumLock:暂停  Num.:退出", (15, y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.text_color, 1)
        
        return overlay
    
    def update(self, content: Dict):
        overlay = self.create_overlay(content)
        cv2.imshow(self.window_name, overlay)
        cv2.waitKey(1)
    
    def close(self):
        cv2.destroyWindow(self.window_name)


class TFTAssistantLite:
    """轻量版辅助"""
    
    def __init__(self):
        print("=" * 50)
        print("云顶之弈S16辅助工具 - 轻量版")
        print("无需OCR, 手动输入游戏状态")
        print("=" * 50)
        
        self.overlay = OverlayWindow()
        self.game_state = GameState()
        
        # 加载数据
        self.data = self.load_offline_data()
        self.units_data = self.data.get('units', {})
        self.comps = self.data.get('comps', [])
        
        # 状态
        self.is_running = True
        self.is_paused = False
        self.recommendations = []
        self.shop_analysis = []
        
        # 初始化推荐
        self.update_recommendations()
        
        # 注册热键
        self.register_hotkeys()
        
        print(f"\n✓ 已加载 {len(self.units_data)} 个弈子数据")
        print(f"✓ 已加载 {len(self.comps)} 套推荐阵容")
    
    def load_offline_data(self) -> dict:
        """加载离线数据"""
        data_file = "offline_data.json"
        
        if os.path.exists(data_file):
            with open(data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        # 返回空数据
        return {"units": {}, "comps": []}
    
    def register_hotkeys(self):
        """注册热键"""
        keyboard.on_press_key(HOTKEYS['toggle_pause'], lambda _: self.toggle_pause())
        keyboard.on_press_key(HOTKEYS['emergency_stop'], lambda _: self.emergency_stop())
        keyboard.on_press_key(HOTKEYS['show_recommendations'], lambda _: self.update_recommendations())
        keyboard.on_press_key(HOTKEYS['input_gold'], lambda _: self.input_gold())
        keyboard.on_press_key(HOTKEYS['input_level'], lambda _: self.input_level())
        keyboard.on_press_key(HOTKEYS['input_shop'], lambda _: self.input_shop())
        keyboard.on_press_key(HOTKEYS['clear_shop'], lambda _: self.clear_shop())
        
        print("\n=== 热键 ===")
        print("  Num7: 输入金币")
        print("  Num8: 输入等级")
        print("  Num9: 输入商店弈子")
        print("  Num-: 清空商店")
        print("  NumLock: 暂停/继续")
        print("  Num.: 退出")
    
    def toggle_pause(self):
        self.is_paused = not self.is_paused
        print(f"\n[{'暂停' if self.is_paused else '继续'}]")
    
    def emergency_stop(self):
        print("\n[退出]")
        self.is_running = False
    
    def input_gold(self):
        """输入金币"""
        try:
            gold = int(input("\n输入当前金币: "))
            self.game_state.gold = gold
            print(f"金币已设置为: {gold}")
            self.analyze_shop()
        except ValueError:
            print("输入无效")
    
    def input_level(self):
        """输入等级"""
        try:
            level = int(input("\n输入当前等级: "))
            self.game_state.level = level
            print(f"等级已设置为: {level}")
            self.update_recommendations()
        except ValueError:
            print("输入无效")
    
    def input_shop(self):
        """输入商店弈子"""
        print("\n输入商店5个弈子名称 (用空格分隔):")
        print("例如: 克格莫 贾克斯 厄运小姐 艾希 泽丽")
        try:
            units = input("> ").strip().split()
            self.game_state.shop_units = units[:5]
            print(f"商店: {units}")
            self.analyze_shop()
        except Exception as e:
            print(f"输入失败: {e}")
    
    def clear_shop(self):
        """清空商店"""
        self.game_state.shop_units = []
        self.shop_analysis = []
        print("\n[商店已清空]")
    
    def update_recommendations(self):
        """更新推荐"""
        level = self.game_state.level
        
        # 根据等级确定主要费用
        if level <= 4:
            target_costs = [1, 2]
        elif level <= 6:
            target_costs = [2, 3]
        elif level <= 7:
            target_costs = [3, 4]
        else:
            target_costs = [4, 5]
        
        # 筛选弈子
        units = []
        for uid, udata in self.units_data.items():
            cost = udata.get('cost', 1)
            if cost in target_costs:
                units.append({
                    'id': uid,
                    'name': udata.get('name', '未知'),
                    'cost': cost,
                    'top_items': [(item, 0) for item in udata.get('top_items', [])[:2]]
                })
        
        # 按费用排序
        units.sort(key=lambda x: (x['cost'], x['name']))
        
        self.recommendations = units[:12]
        print(f"\n[推荐已更新] 等级{level}, 目标费用: {target_costs}")
    
    def analyze_shop(self):
        """分析商店"""
        self.shop_analysis = []
        
        for name in self.game_state.shop_units:
            analysis = self._analyze_unit(name)
            self.shop_analysis.append(analysis)
        
        print(f"\n[商店分析完成] {len(self.shop_analysis)} 个弈子")
    
    def _analyze_unit(self, name: str) -> dict:
        """分析单个弈子"""
        # 查找弈子
        unit = None
        for uid, udata in self.units_data.items():
            if udata.get('name') == name:
                unit = udata
                unit['id'] = uid
                break
        
        if not unit:
            return {'name': name, 'cost': '?', 'recommendation': '未识别'}
        
        cost = unit.get('cost', 1)
        gold = self.game_state.gold
        
        # 判断逻辑
        if gold < cost:
            return {'name': name, 'cost': cost, 'recommendation': f'金币不足(需{cost})'}
        
        # 检查是否是推荐弈子
        rec_names = [r['name'] for r in self.recommendations]
        if name in rec_names:
            return {'name': name, 'cost': cost, 'recommendation': '推荐购买!'}
        
        # 检查等级是否合适
        level = self.game_state.level
        if level < 5 and cost >= 4:
            return {'name': name, 'cost': cost, 'recommendation': f'等级{level}不建议拿{cost}费'}
        
        # 金币策略
        if level >= 7 and gold < 33:
            return {'name': name, 'cost': cost, 'recommendation': '建议存钱(留33金币)'}
        
        return {'name': name, 'cost': cost, 'recommendation': '可买但不优先'}
    
    def update_overlay(self):
        """更新覆盖层"""
        content = {
            'game_state': {
                'level': self.game_state.level,
                'gold': self.game_state.gold
            },
            'shop': self.shop_analysis,
            'recommendations': self.recommendations,
            'status': {'running': not self.is_paused}
        }
        self.overlay.update(content)
    
    def run(self):
        """主循环"""
        print("\n" + "=" * 50)
        print("辅助工具已启动!")
        print("按 Num. 退出")
        print("=" * 50 + "\n")
        
        try:
            while self.is_running:
                if not self.is_paused:
                    self.update_overlay()
                time.sleep(0.1)
        except KeyboardInterrupt:
            pass
        finally:
            self.cleanup()
    
    def cleanup(self):
        print("\n正在退出...")
        self.overlay.close()
        keyboard.unhook_all()
        print("✓ 已退出")


def main():
    assistant = TFTAssistantLite()
    assistant.run()


if __name__ == "__main__":
    main()
