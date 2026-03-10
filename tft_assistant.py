"""
云顶之弈S16辅助工具 - 纯提示版本
基于tactics.tools实时数据
分辨率: 1920x1080
"""

import cv2
import numpy as np
import pyautogui
import pytesseract
import keyboard
import threading
import time
import json
import os
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime

# 导入数据解析模块
from tft_data_parser import TFTDataParser, UnitStats

# 配置pyautogui
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1

# ============== 屏幕区域配置 (1920x1080) ==============
REGIONS_1920x1080 = {
    # 金币区域
    'gold': (860, 880, 100, 40),
    
    # 等级区域
    'level': (360, 880, 80, 40),
    
    # 商店弈子名称区域 (5个位置)
    'shop_names': [
        (450, 1000, 140, 40),   # 位置1
        (650, 1000, 140, 40),   # 位置2
        (850, 1000, 140, 40),   # 位置3
        (1050, 1000, 140, 40),  # 位置4
        (1250, 1000, 140, 40),  # 位置5
    ],
    
    # 商店弈子费用区域 (通过颜色识别)
    'shop_costs': [
        (450, 950, 140, 20),
        (650, 950, 140, 20),
        (850, 950, 140, 20),
        (1050, 950, 140, 20),
        (1250, 950, 140, 20),
    ],
    
    # 血量区域 (用于判断对战阶段)
    'health_bar': (20, 20, 200, 50),
    
    # 回合信息区域
    'round_info': (860, 20, 200, 40),
    
    # 羁绊面板区域 (按P键后)
    'traits_panel': (20, 100, 300, 600),
    
    # 装备栏区域
    'items_bar': (1600, 880, 300, 100),
}

# 费用颜色映射 (用于识别商店弈子费用)
COST_COLORS = {
    (180, 160, 100): 1,   # 1费 - 灰白色
    (100, 180, 120): 2,   # 2费 - 绿色
    (100, 140, 200): 3,   # 3费 - 蓝色
    (180, 100, 180): 4,   # 4费 - 紫色
    (200, 160, 80): 5,    # 5费 - 金色
}

# ============== 热键配置 ==============
HOTKEYS = {
    'toggle_pause': 'num lock',      # 暂停/继续
    'manual_scan': 'num 0',          # 手动扫描
    'lock_mode': 'num 5',            # 锁定模式 (不刷新)
    'emergency_stop': 'num decimal', # 紧急退出
    'show_recommendations': 'num 1', # 显示推荐阵容
    'refresh_data': 'num 2',         # 刷新数据
}


@dataclass
class GameState:
    """游戏状态"""
    gold: int = 0
    level: int = 1
    shop_units: List[str] = None
    shop_costs: List[int] = None
    current_units: Dict[str, int] = None
    is_combat: bool = False
    is_locked: bool = False
    
    def __post_init__(self):
        if self.shop_units is None:
            self.shop_units = []
        if self.shop_costs is None:
            self.shop_costs = []
        if self.current_units is None:
            self.current_units = {}


class ScreenCapture:
    """屏幕捕获模块"""
    
    def __init__(self, regions_config: dict = None):
        self.regions = regions_config or REGIONS_1920x1080
        self.last_screenshot = None
    
    def capture_region(self, region_name: str) -> np.ndarray:
        """捕获指定区域"""
        if region_name in self.regions:
            region = self.regions[region_name]
            if isinstance(region, tuple):
                screenshot = pyautogui.screenshot(region=region)
                return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        return None
    
    def capture_full_screen(self) -> np.ndarray:
        """捕获全屏"""
        screenshot = pyautogui.screenshot()
        self.last_screenshot = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        return self.last_screenshot
    
    def capture_shop_region(self) -> np.ndarray:
        """捕获商店区域"""
        # 商店整体区域
        region = (400, 930, 1000, 120)
        screenshot = pyautogui.screenshot(region=region)
        return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)


class OCRProcessor:
    """OCR识别模块"""
    
    def __init__(self):
        # 配置Tesseract路径 (如果不在系统PATH中)
        # pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        pass
    
    def preprocess_for_ocr(self, image: np.ndarray) -> np.ndarray:
        """预处理图像以提高OCR准确率"""
        # 转换为灰度
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 二值化
        _, binary = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY_INV)
        
        # 去噪
        denoised = cv2.fastNlMeansDenoising(binary, None, 10, 7, 21)
        
        return denoised
    
    def recognize_text(self, image: np.ndarray, lang: str = 'chi_sim+eng') -> str:
        """识别图像中的文字"""
        try:
            processed = self.preprocess_for_ocr(image)
            text = pytesseract.image_to_string(processed, lang=lang)
            return text.strip()
        except Exception as e:
            print(f"OCR识别失败: {e}")
            return ""
    
    def recognize_number(self, image: np.ndarray) -> int:
        """识别数字"""
        try:
            processed = self.preprocess_for_ocr(image)
            # 只使用英文数字识别
            text = pytesseract.image_to_string(processed, config='--psm 7 -c tessedit_char_whitelist=0123456789')
            # 提取数字
            numbers = ''.join(filter(str.isdigit, text))
            return int(numbers) if numbers else 0
        except Exception as e:
            print(f"数字识别失败: {e}")
            return 0
    
    def recognize_shop_units(self, shop_image: np.ndarray) -> List[str]:
        """识别商店中的弈子名称"""
        units = []
        height, width = shop_image.shape[:2]
        
        # 每个商店位置大约200像素宽
        slot_width = width // 5
        
        for i in range(5):
            x1 = i * slot_width
            x2 = (i + 1) * slot_width
            slot_image = shop_image[:, x1:x2]
            
            # 识别弈子名称
            text = self.recognize_text(slot_image, lang='chi_sim')
            
            # 清理和匹配
            unit_name = self._match_unit_name(text)
            units.append(unit_name)
        
        return units
    
    def _match_unit_name(self, text: str) -> str:
        """匹配弈子名称"""
        # 这里需要建立弈子名称的模糊匹配
        # 简化版本: 直接返回识别的文本
        return text.strip()


class OverlayWindow:
    """OpenCV覆盖层窗口"""
    
    def __init__(self, window_name: str = "TFT Assistant"):
        self.window_name = window_name
        self.width = 400
        self.height = 600
        self.x_pos = 1520  # 屏幕右侧
        self.y_pos = 100
        
        # 创建透明窗口
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.setWindowProperty(self.window_name, cv2.WND_PROP_TOPMOST, 1)
        cv2.moveWindow(self.window_name, self.x_pos, self.y_pos)
        cv2.resizeWindow(self.window_name, self.width, self.height)
        
        # 背景色
        self.bg_color = (30, 30, 30)
        self.text_color = (255, 255, 255)
        self.highlight_color = (0, 255, 0)
        self.warning_color = (0, 165, 255)
        self.danger_color = (0, 0, 255)
    
    def create_overlay(self, content: Dict) -> np.ndarray:
        """创建覆盖层内容"""
        # 创建半透明背景
        overlay = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        overlay[:] = self.bg_color
        
        y_offset = 20
        line_height = 25
        
        # 标题
        cv2.putText(overlay, "云顶之弈S16助手", (10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, self.highlight_color, 2)
        y_offset += line_height * 2
        
        # 游戏状态
        if 'game_state' in content:
            gs = content['game_state']
            cv2.putText(overlay, f"等级: {gs.get('level', '?')}  金币: {gs.get('gold', '?')}", 
                       (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.text_color, 1)
            y_offset += line_height
        
        # 商店信息
        if 'shop' in content:
            y_offset += 10
            cv2.putText(overlay, "=== 当前商店 ===", (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.highlight_color, 1)
            y_offset += line_height
            
            for i, unit_info in enumerate(content['shop']):
                name = unit_info.get('name', '未知')
                cost = unit_info.get('cost', '?')
                recommendation = unit_info.get('recommendation', '')
                
                # 根据推荐程度选择颜色
                if '推荐' in recommendation:
                    color = self.highlight_color
                elif '不建议' in recommendation:
                    color = self.danger_color
                else:
                    color = self.text_color
                
                text = f"{i+1}. [{cost}费] {name}"
                cv2.putText(overlay, text, (10, y_offset), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                y_offset += line_height
                
                if recommendation:
                    cv2.putText(overlay, f"   {recommendation}", (10, y_offset), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
                    y_offset += line_height - 5
        
        # 推荐阵容
        if 'recommendations' in content:
            y_offset += 10
            cv2.putText(overlay, "=== 推荐拿牌 ===", (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.highlight_color, 1)
            y_offset += line_height
            
            for rec in content['recommendations'][:8]:  # 显示前8个
                name = rec.get('name', '未知')
                cost = rec.get('cost', '?')
                top4 = rec.get('top4', 0)
                
                text = f"[{cost}费] {name} (前四{top4:.0%})"
                cv2.putText(overlay, text, (10, y_offset), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.text_color, 1)
                y_offset += line_height
        
        # 状态信息
        if 'status' in content:
            y_offset += 10
            status = content['status']
            color = self.highlight_color if status.get('running') else self.danger_color
            status_text = "运行中" if status.get('running') else "已暂停"
            if status.get('locked'):
                status_text += " [锁定]"
            
            cv2.putText(overlay, f"状态: {status_text}", (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 1)
            y_offset += line_height
            
            if 'last_update' in status:
                cv2.putText(overlay, f"数据更新: {status['last_update']}", (10, y_offset), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, self.text_color, 1)
        
        # 热键提示
        y_offset = self.height - 80
        cv2.putText(overlay, "=== 热键 ===", (10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.warning_color, 1)
        y_offset += line_height
        cv2.putText(overlay, "NumLock:暂停  Num0:扫描  Num5:锁定", (10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, self.text_color, 1)
        y_offset += line_height - 5
        cv2.putText(overlay, "Num1:推荐  Num2:刷新数据  Num.:退出", (10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, self.text_color, 1)
        
        return overlay
    
    def update(self, content: Dict):
        """更新覆盖层显示"""
        overlay = self.create_overlay(content)
        cv2.imshow(self.window_name, overlay)
        cv2.waitKey(1)
    
    def close(self):
        """关闭窗口"""
        cv2.destroyWindow(self.window_name)


class TFTAssistant:
    """云顶之弈辅助主类"""
    
    def __init__(self):
        print("=" * 50)
        print("云顶之弈S16辅助工具 - 纯提示版本")
        print("分辨率: 1920x1080")
        print("=" * 50)
        
        # 初始化模块
        self.data_parser = TFTDataParser()
        self.screen_capture = ScreenCapture()
        self.ocr = OCRProcessor()
        self.overlay = OverlayWindow()
        
        # 游戏状态
        self.game_state = GameState()
        
        # 运行状态
        self.is_running = True
        self.is_paused = False
        self.is_locked = False
        
        # 数据
        self.recommendations: List[Dict] = []
        self.shop_analysis: List[Dict] = []
        
        # 加载数据
        self._init_data()
        
        # 注册热键
        self._register_hotkeys()
    
    def _init_data(self):
        """初始化数据"""
        print("\n正在初始化数据...")
        
        # 尝试加载缓存
        if self.data_parser.load_cache():
            print(f"✓ 已加载缓存数据")
            print(f"  弈子: {len(self.data_parser.units)}个")
            print(f"  羁绊: {len(self.data_parser.traits)}个")
            print(f"  装备: {len(self.data_parser.items)}个")
        else:
            print("! 无缓存数据, 需要联网获取")
        
        # 尝试更新数据
        print("\n正在检查数据更新...")
        if self.data_parser.update_data():
            print("✓ 数据更新成功!")
        else:
            print("! 数据更新失败, 使用缓存数据")
        
        # 初始化推荐列表
        self._update_recommendations()
    
    def _update_recommendations(self):
        """更新推荐列表"""
        top_units = self.data_parser.get_top_units(limit=15)
        self.recommendations = [
            {
                'name': u.name,
                'cost': u.cost,
                'top4': u.top4,
                'won': u.won,
                'top_items': u.top_items
            }
            for u in top_units
        ]
    
    def _register_hotkeys(self):
        """注册热键"""
        keyboard.on_press_key(HOTKEYS['toggle_pause'], lambda _: self.toggle_pause())
        keyboard.on_press_key(HOTKEYS['manual_scan'], lambda _: self.manual_scan())
        keyboard.on_press_key(HOTKEYS['lock_mode'], lambda _: self.toggle_lock())
        keyboard.on_press_key(HOTKEYS['emergency_stop'], lambda _: self.emergency_stop())
        keyboard.on_press_key(HOTKEYS['show_recommendations'], lambda _: self.show_recommendations())
        keyboard.on_press_key(HOTKEYS['refresh_data'], lambda _: self.refresh_data())
        
        print("\n=== 热键已注册 ===")
        for action, key in HOTKEYS.items():
            print(f"  {key}: {action}")
    
    def toggle_pause(self):
        """暂停/继续"""
        self.is_paused = not self.is_paused
        status = "暂停" if self.is_paused else "继续"
        print(f"\n[热键] {status}")
    
    def toggle_lock(self):
        """锁定模式"""
        self.is_locked = not self.is_locked
        status = "已锁定" if self.is_locked else "已解锁"
        print(f"\n[热键] {status} (商店不会刷新)")
    
    def manual_scan(self):
        """手动扫描"""
        print("\n[热键] 手动扫描中...")
        self.scan_game_state()
        self.analyze_shop()
    
    def emergency_stop(self):
        """紧急停止"""
        print("\n[热键] 紧急退出!")
        self.is_running = False
    
    def show_recommendations(self):
        """显示推荐阵容"""
        print("\n[热键] 显示推荐阵容")
        self._update_recommendations()
    
    def refresh_data(self):
        """刷新数据"""
        print("\n[热键] 刷新数据中...")
        if self.data_parser.update_data():
            print("✓ 数据刷新成功!")
            self._update_recommendations()
        else:
            print("! 数据刷新失败")
    
    def scan_game_state(self):
        """扫描游戏状态"""
        try:
            # 识别金币
            gold_img = self.screen_capture.capture_region('gold')
            if gold_img is not None:
                self.game_state.gold = self.ocr.recognize_number(gold_img)
            
            # 识别等级
            level_img = self.screen_capture.capture_region('level')
            if level_img is not None:
                self.game_state.level = self.ocr.recognize_number(level_img)
            
            print(f"  等级: {self.game_state.level}, 金币: {self.game_state.gold}")
            
        except Exception as e:
            print(f"扫描游戏状态失败: {e}")
    
    def analyze_shop(self):
        """分析商店"""
        try:
            # 捕获商店区域
            shop_img = self.screen_capture.capture_shop_region()
            
            # 识别商店弈子
            unit_names = self.ocr.recognize_shop_units(shop_img)
            self.game_state.shop_units = unit_names
            
            # 分析每个弈子
            self.shop_analysis = []
            for i, name in enumerate(unit_names):
                analysis = self._analyze_unit(name)
                self.shop_analysis.append(analysis)
            
            print(f"  商店: {', '.join([a['name'] for a in self.shop_analysis])}")
            
        except Exception as e:
            print(f"分析商店失败: {e}")
    
    def _analyze_unit(self, name: str) -> Dict:
        """分析单个弈子"""
        # 查找弈子数据
        unit = self.data_parser.get_unit_by_name(name)
        
        if not unit:
            return {
                'name': name or '未知',
                'cost': '?',
                'recommendation': '未识别',
                'top4': 0,
                'won': 0
            }
        
        # 判断是否推荐购买
        should_buy, reason = self.data_parser.should_buy(
            name, 
            self.game_state.level, 
            self.game_state.gold,
            self.game_state.current_units
        )
        
        return {
            'name': unit.name,
            'cost': unit.cost,
            'recommendation': '推荐购买!' if should_buy else f'不建议: {reason}',
            'top4': unit.top4,
            'won': unit.won,
            'top_items': unit.top_items
        }
    
    def update_overlay(self):
        """更新覆盖层"""
        content = {
            'game_state': {
                'level': self.game_state.level,
                'gold': self.game_state.gold
            },
            'shop': self.shop_analysis,
            'recommendations': self.recommendations,
            'status': {
                'running': not self.is_paused,
                'locked': self.is_locked,
                'last_update': self.data_parser.last_update.strftime('%H:%M') if self.data_parser.last_update else '未知'
            }
        }
        
        self.overlay.update(content)
    
    def run(self):
        """主循环"""
        print("\n" + "=" * 50)
        print("辅助工具已启动!")
        print("按 Num. (小数点) 退出")
        print("=" * 50 + "\n")
        
        last_scan_time = 0
        scan_interval = 2  # 扫描间隔(秒)
        
        try:
            while self.is_running:
                if not self.is_paused:
                    current_time = time.time()
                    
                    # 定期扫描
                    if current_time - last_scan_time > scan_interval:
                        if not self.is_locked:
                            self.scan_game_state()
                            self.analyze_shop()
                        last_scan_time = current_time
                    
                    # 更新覆盖层
                    self.update_overlay()
                
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print("\n用户中断")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """清理资源"""
        print("\n正在清理资源...")
        self.overlay.close()
        keyboard.unhook_all()
        print("✓ 已退出")


def main():
    """主函数"""
    assistant = TFTAssistant()
    assistant.run()


if __name__ == "__main__":
    main()
