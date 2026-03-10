"""
云顶之弈S16数据解析模块
基于tactics.tools实际API数据结构
"""

import requests
import json
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import os

# ============== 弈子ID到中文名映射 ==============
# 基于TFT16_前缀的ID映射
UNIT_NAME_MAP = {
    # 1费卡
    "TFT16_Diana": "黛安娜",
    "TFT16_DrMundo": "蒙多",
    "TFT16_Jax": "贾克斯",
    "TFT16_KogMaw": "克格莫",
    "TFT16_MissFortune": "厄运小姐",
    "TFT16_Nocturne": "魔腾",
    "TFT16_Sett": "瑟提",
    "TFT16_Sylas": "塞拉斯",
    "TFT16_Veigar": "维迦",
    "TFT16_Vladimir": "弗拉基米尔",
    "TFT16_Warwick": "沃里克",
    "TFT16_Zyra": "婕拉",
    
    # 2费卡
    "TFT16_Akali": "阿卡丽",
    "TFT16_Braum": "布隆",
    "TFT16_Cassiopeia": "卡西奥佩娅",
    "TFT16_Ekko": "艾克",
    "TFT16_Galio": "加里奥",
    "TFT16_Graves": "格雷福斯",
    "TFT16_JarvanIV": "嘉文四世",
    "TFT16_Kayle": "凯尔",
    "TFT16_Leona": "蕾欧娜",
    "TFT16_Milio": "米利欧",
    "TFT16_Nidalee": "奈德丽",
    "TFT16_Renekton": "雷克顿",
    "TFT16_Senna": "赛娜",
    "TFT16_Seraphine": "萨勒芬妮",
    "TFT16_Shyvana": "希瓦娜",
    "TFT16_Syndra": "辛德拉",
    "TFT16_Taliyah": "塔莉垭",
    "TFT16_TwistedFate": "崔斯特",
    "TFT16_Vex": "薇古丝",
    "TFT16_Zac": "扎克",
    
    # 3费卡
    "TFT16_Alistar": "阿利斯塔",
    "TFT16_Bard": "巴德",
    "TFT16_Elise": "伊莉丝",
    "TFT16_Ezreal": "伊泽瑞尔",
    "TFT16_Garen": "盖伦",
    "TFT16_Illaoi": "俄洛伊",
    "TFT16_Jhin": "烬",
    "TFT16_Karma": "卡尔玛",
    "TFT16_Kled": "克烈",
    "TFT16_Lillia": "莉莉娅",
    "TFT16_Neeko": "妮蔻",
    "TFT16_Rakan": "洛",
    "TFT16_Rumble": "兰博",
    "TFT16_Vi": "蔚",
    "TFT16_Yone": "永恩",
    "TFT16_Zed": "劫",
    "TFT16_Zeri": "泽丽",
    
    # 4费卡
    "TFT16_Annie": "安妮",
    "TFT16_Aphelios": "厄斐琉斯",
    "TFT16_Ashe": "艾希",
    "TFT16_Brand": "布兰德",
    "TFT16_Caitlyn": "凯特琳",
    "TFT16_ChoGath": "科加斯",
    "TFT16_Fiddlesticks": "费德提克",
    "TFT16_Gnar": "纳尔",
    "TFT16_Jayce": "杰斯",
    "TFT16_LeBlanc": "乐芙兰",
    "TFT16_Nasusus": "内瑟斯",
    "TFT16_Renata": "烈娜塔",
    "TFT16_Sejuani": "瑟庄妮",
    "TFT16_VelKoz": "维克兹",
    "TFT16_Xayah": "霞",
    "TFT16_Yorick": "约里克",
    "TFT16_Ziggs": "吉格斯",
    
    # 5费卡
    "TFT16_Aatrox": "亚托克斯",
    "TFT16_Aurora": "奥罗拉",
    "TFT16_Gragas": "古拉加斯",
    "TFT16_Malzahar": "玛尔扎哈",
    "TFT16_Nami": "娜美",
    "TFT16_Riven": "锐雯",
    "TFT16_Samira": "莎弥拉",
    "TFT16_Viego": "佛耶戈",
    "TFT16_Zoe": "佐伊",
}

# 装备ID到中文名映射
ITEM_NAME_MAP = {
    # 成装
    "TFT_Item_Bloodthirster": "饮血剑",
    "TFT_Item_BlueBuff": "蓝霸符",
    "TFT_Item_Crownguard": "冕卫",
    "TFT_Item_Deathblade": "死亡之刃",
    "TFT_Item_DragonsClaw": "巨龙之爪",
    "TFT_Item_Evenshroud": "薄暮法袍",
    "TFT_Item_GargoyleStoneplate": "石像鬼石板甲",
    "TFT_Item_GiantSlayer": "巨人杀手",
    "TFT_Item_GuardianAngel": "守护天使",
    "TFT_Item_GuinsoosRageblade": "鬼索的狂暴之刃",
    "TFT_Item_HandOfJustice": "正义之手",
    "TFT_Item_HextechGunblade": "海克斯科技枪刃",
    "TFT_Item_InfinityEdge": "无尽之刃",
    "TFT_Item_IonicSpark": "离子火花",
    "TFT_Item_JeweledGauntlet": "珠光护手",
    "TFT_Item_LastWhisper": "最后的轻语",
    "TFT_Item_Morellonomicon": "莫雷洛秘典",
    "TFT_Item_NashorsTooth": "纳什之牙",
    "TFT_Item_Quicksilver": "水银",
    "TFT_Item_RabadonsDeathcap": "灭世者的死亡之帽",
    "TFT_Item_RapidFireCannon": "疾射火炮",
    "TFT_Item_Redemption": "救赎",
    "TFT_Item_RunaansHurricane": "卢安娜的飓风",
    "TFT_Item_SpearOfShojin": "朔极之矛",
    "TFT_Item_StatikkShiv": "斯塔缇克电刃",
    "TFT_Item_SteraksGage": "斯特拉克的挑战护手",
    "TFT_Item_SunfireCape": "日炎斗篷",
    "TFT_Item_TacticiansRing": "战术戒指",
    "TFT_Item_ThiefsGloves": "窃贼手套",
    "TFT_Item_Thornmail": "荆棘之甲",
    "TFT_Item_TitansResolve": "泰坦的坚决",
    "TFT_Item_WarmogsArmor": "狂徒铠甲",
    
    # 辅助装
    "TFT_Item_AegisOfTheLegion": "军团圣盾",
    "TFT_Item_BansheesVeil": "女妖面纱",
    "TFT_Item_Chalice": "能量圣杯",
    "TFT_Item_CrestOfCinders": "灰烬之冠",
    "TFT_Item_DarkBlossom": "黑暗之花",
    "TFT_Item_EternalWinter": "永恒凛冬",
    "TFT_Item_FrozenHeart": "冰霜之心",
    "TFT_Item_GlamorousGauntlet": "华丽手套",
    "TFT_Item_GuardianAngel": "守护天使",
    "TFT_Item_Locket": "钢铁烈阳之匣",
    "TFT_Item_Moonstone": "月石再生器",
    "TFT_Item_NeedlesslyBigGem": "无用大宝石",
    "TFT_Item_ObsidianCleaver": "黑曜石切割者",
    "TFT_Item_RanduinsOmen": "兰顿之兆",
    "TFT_Item_SpectralCutlass": "幽魂弯刀",
    "TFT_Item_StatikkShiv": "斯塔缇克电刃",
    "TFT_Item_SunfireCape": "日炎斗篷",
    "TFT_Item_ZekesHerald": "基克的先驱",
    "TFT_Item_Zephyr": "灵风",
    "TFT_Item_ZzRotPortal": "兹若特传送门",
    
    # 光明装备
    "TFT5_Item_BloodthirsterRadiant": "光明饮血剑",
    "TFT5_Item_BlueBuffRadiant": "光明蓝霸符",
    "TFT5_Item_CrownguardRadiant": "光明冕卫",
    "TFT5_Item_DeathbladeRadiant": "光明死亡之刃",
    "TFT5_Item_DragonsClawRadiant": "光明巨龙之爪",
    "TFT5_Item_EvenshroudRadiant": "光明薄暮法袍",
    "TFT5_Item_GargoyleStoneplateRadiant": "光明石像鬼石板甲",
    "TFT5_Item_GiantSlayerRadiant": "光明巨人杀手",
    "TFT5_Item_GuinsoosRagebladeRadiant": "光明鬼索的狂暴之刃",
    "TFT5_Item_HandOfJusticeRadiant": "光明正义之手",
    "TFT5_Item_HextechGunbladeRadiant": "光明海克斯科技枪刃",
    "TFT5_Item_InfinityEdgeRadiant": "光明无尽之刃",
    "TFT5_Item_IonicSparkRadiant": "光明离子火花",
    "TFT5_Item_JeweledGauntletRadiant": "光明珠光护手",
    "TFT5_Item_LastWhisperRadiant": "光明最后的轻语",
    "TFT5_Item_MorellonomiconRadiant": "光明莫雷洛秘典",
    "TFT5_Item_NashorsToothRadiant": "光明纳什之牙",
    "TFT5_Item_QuicksilverRadiant": "光明水银",
    "TFT5_Item_RabadonsDeathcapRadiant": "光明灭世者的死亡之帽",
    "TFT5_Item_RapidFireCannonRadiant": "光明疾射火炮",
    "TFT5_Item_RedemptionRadiant": "光明救赎",
    "TFT5_Item_RunaansHurricaneRadiant": "光明卢安娜的飓风",
    "TFT5_Item_SpearOfShojinRadiant": "光明朔极之矛",
    "TFT5_Item_StatikkShivRadiant": "光明斯塔缇克电刃",
    "TFT5_Item_SteraksGageRadiant": "光明斯特拉克的挑战护手",
    "TFT5_Item_SunfireCapeRadiant": "光明日炎斗篷",
    "TFT5_Item_ThiefsGlovesRadiant": "光明窃贼手套",
    "TFT5_Item_ThornmailRadiant": "光明荆棘之甲",
    "TFT5_Item_TitansResolveRadiant": "光明泰坦的坚决",
    "TFT5_Item_WarmogsArmorRadiant": "光明狂徒铠甲",
    
    # 奥恩神器
    "TFT9_Item_AegisOfTheLegion": "军团圣盾",
    "TFT9_Item_AnimaVisage": "生命之盔",
    "TFT9_Item_BlacksmithsGloves": "铁匠手套",
    "TFT9_Item_CursedAxe": "诅咒之斧",
    "TFT9_Item_CursedDeathblade": "诅咒死亡之刃",
    "TFT9_Item_DeathfireGrasp": "冥火之拥",
    "TFT9_Item_DeathsDefiance": "死亡之蔑",
    "TFT9_Item_EternalWinter": "永恒凛冬",
    "TFT9_Item_Fishbones": "鱼骨头",
    "TFT9_Item_GoldCollector": "收集者",
    "TFT9_Item_GoldmancersStaff": "黄金法杖",
    "TFT9_Item_HorizonFocus": "视界专注",
    "TFT9_Item_Hullbreaker": "破舰者",
    "TFT9_Item_InfinityForce": "三相之力",
    "TFT9_Item_LichBane": "巫妖之祸",
    "TFT9_Item_LightningRod": "闪电杖",
    "TFT9_Item_Mittens": "连指手套",
    "TFT9_Item_MogulsMail": "大亨之铠",
    "TFT9_Item_NeedlesslyBigGem": "无用大宝石",
    "TFT9_Item_ProwlersClaw": "暗行者之爪",
    "TFT9_Item_RapidFirecannon": "疾射火炮",
    "TFT9_Item_SnipersFocus": "狙击手的专注",
    "TFT9_Item_SpearOfShojin": "朔极之矛",
    "TFT9_Item_Spellbinder": "缚法宝珠",
    "TFT9_Item_StatikkShiv": "斯塔缇克电刃",
    "TFT9_Item_SteraksGage": "斯特拉克的挑战护手",
    "TFT9_Item_SunfireCape": "日炎斗篷",
    "TFT9_Item_ThiefsGloves": "窃贼手套",
    "TFT9_Item_TitanicHydra": "巨九头蛇",
    "TFT9_Item_UnstableTreasureChest": "不稳定宝箱",
    "TFT9_Item_Vanquisher": "征服者",
    "TFT9_Item_WitsEnd": "智慧末刃",
    "TFT9_Item_ZekesHerald": "基克的先驱",
    "TFT9_Item_ZzRotPortal": "兹若特传送门",
}

# 羁绊ID到中文名映射
TRAIT_NAME_MAP = {
    "TFT16_AnimaSquad": "幻灵战队",
    "TFT16_Bastion": "堡垒卫士",
    "TFT16_Bruiser": "斗士",
    "TFT16_Cyberboss": "赛博老大",
    "TFT16_Dynamo": "强袭射手",
    "TFT16_Exotech": "源计划",
    "TFT16_Genius": "天才",
    "TFT16_GoldenOx": "福牛守护者",
    "TFT16_Marksman": "神射手",
    "TFT16_Nimble": "迅捷战士",
    "TFT16_Overlord": "霸主",
    "TFT16_Rapidfire": "迅捷射手",
    "TFT16_Slayer": "杀手",
    "TFT16_Sorcerer": "法师",
    "TFT16_Strategist": "战略家",
    "TFT16_Syndicate": "地下魔盗团",
    "TFT16_Techie": "技工",
    "TFT16_Vanguard": "护卫",
    "TFT16_Invoker": "唤灵者",
}


@dataclass
class UnitStats:
    """弈子统计数据"""
    unit_id: str
    name: str
    cost: int
    count: int  # 使用率
    place: float  # 平均排名
    top4: float  # 前四率
    won: float  # 胜率
    top_items: List[Tuple[str, float]]  # 推荐装备及胜率
    star_count: Dict[str, int]  # 各星级使用率
    star_place: Dict[str, float]  # 各星级平均排名
    star_top4: Dict[str, float]  # 各星级前四率
    star_won: Dict[str, float]  # 各星级胜率
    
    @property
    def priority_score(self) -> float:
        """综合优先级评分 (越高越好)"""
        # 基于前四率和胜率的综合评分
        return self.top4 * 0.6 + self.won * 0.4 - self.place * 5


@dataclass
class TraitStats:
    """羁绊统计数据"""
    trait_id: str
    name: str
    count: int
    place: float
    top4: float
    won: float
    tier: str  # 羁绊等级


@dataclass
class ItemStats:
    """装备统计数据"""
    item_id: str
    name: str
    count: int
    place: float
    top4: float
    won: float


class TFTDataParser:
    """TFT数据解析器"""
    
    BASE_URL = "https://tactics.tools"
    
    def __init__(self, cache_dir: str = "./tft_cache"):
        self.cache_dir = cache_dir
        self.build_id: Optional[str] = None
        self.units: Dict[str, UnitStats] = {}
        self.traits: Dict[str, TraitStats] = {}
        self.items: Dict[str, ItemStats] = {}
        self.last_update: Optional[datetime] = None
        
        os.makedirs(cache_dir, exist_ok=True)
    
    def get_build_id(self) -> str:
        """获取Next.js build ID"""
        try:
            resp = requests.get(f"{self.BASE_URL}/zh/units", timeout=10)
            match = re.search(r'"buildId":"([^"]+)"', resp.text)
            if match:
                return match.group(1)
        except Exception as e:
            print(f"获取buildId失败: {e}")
        
        # 使用备用buildId
        return "v1"
    
    def fetch_data(self) -> Optional[dict]:
        """从API获取数据"""
        try:
            self.build_id = self.get_build_id()
            url = f"{self.BASE_URL}/_next/data/{self.build_id}/zh/units.json"
            
            resp = requests.get(url, timeout=15)
            resp.raise_for_status()
            
            data = resp.json()
            return data.get('pageProps', {}).get('statsData', {})
            
        except Exception as e:
            print(f"获取数据失败: {e}")
            return None
    
    def parse_units(self, units_data: dict) -> Dict[str, UnitStats]:
        """解析弈子数据"""
        units = {}
        
        for unit_id, unit_info in units_data.items():
            if not unit_id.startswith("TFT16_"):
                continue
            
            # 获取中文名
            name = UNIT_NAME_MAP.get(unit_id, unit_id.replace("TFT16_", ""))
            
            # 解析费用（从ID推断或使用默认值）
            cost = self._infer_cost(unit_id)
            
            # 解析星级数据
            star_count = {}
            star_place = {}
            star_top4 = {}
            star_won = {}
            
            for star_key in ['1', '2', '3']:
                star_count[star_key] = unit_info.get(f'star{star_key}Count', 0)
                star_place[star_key] = unit_info.get(f'star{star_key}Place', 5.0)
                star_top4[star_key] = unit_info.get(f'star{star_key}Top4', 0.0)
                star_won[star_key] = unit_info.get(f'star{star_key}Won', 0.0)
            
            # 解析推荐装备
            top_items = []
            items_data = unit_info.get('topItems', [])
            if items_data:
                for item in items_data[:3]:  # 取前3个推荐装备
                    item_id = item.get('item', '')
                    item_name = ITEM_NAME_MAP.get(item_id, item_id)
                    item_won = item.get('won', 0.0)
                    top_items.append((item_name, item_won))
            
            unit = UnitStats(
                unit_id=unit_id,
                name=name,
                cost=cost,
                count=unit_info.get('count', 0),
                place=unit_info.get('place', 5.0),
                top4=unit_info.get('top4', 0.0),
                won=unit_info.get('won', 0.0),
                top_items=top_items,
                star_count=star_count,
                star_place=star_place,
                star_top4=star_top4,
                star_won=star_won
            )
            
            units[unit_id] = unit
        
        return units
    
    def parse_traits(self, traits_data: dict) -> Dict[str, TraitStats]:
        """解析羁绊数据"""
        traits = {}
        
        for trait_id, trait_info in traits_data.items():
            if not trait_id.startswith("TFT16_"):
                continue
            
            name = TRAIT_NAME_MAP.get(trait_id, trait_id.replace("TFT16_", ""))
            
            trait = TraitStats(
                trait_id=trait_id,
                name=name,
                count=trait_info.get('count', 0),
                place=trait_info.get('place', 5.0),
                top4=trait_info.get('top4', 0.0),
                won=trait_info.get('won', 0.0),
                tier=trait_info.get('tier', '')
            )
            
            traits[trait_id] = trait
        
        return traits
    
    def parse_items(self, items_data: dict) -> Dict[str, ItemStats]:
        """解析装备数据"""
        items = {}
        
        for item_id, item_info in items_data.items():
            name = ITEM_NAME_MAP.get(item_id, item_id)
            
            item = ItemStats(
                item_id=item_id,
                name=name,
                count=item_info.get('count', 0),
                place=item_info.get('place', 5.0),
                top4=item_info.get('top4', 0.0),
                won=item_info.get('won', 0.0)
            )
            
            items[item_id] = item
        
        return items
    
    def _infer_cost(self, unit_id: str) -> int:
        """根据弈子ID推断费用"""
        # 这里可以根据实际数据优化
        # 暂时使用简单的映射
        cost_map = {
            # 1费
            "TFT16_Diana": 1, "TFT16_DrMundo": 1, "TFT16_Jax": 1,
            "TFT16_KogMaw": 1, "TFT16_MissFortune": 1, "TFT16_Nocturne": 1,
            "TFT16_Sett": 1, "TFT16_Sylas": 1, "TFT16_Veigar": 1,
            "TFT16_Vladimir": 1, "TFT16_Warwick": 1, "TFT16_Zyra": 1,
            # 2费
            "TFT16_Akali": 2, "TFT16_Braum": 2, "TFT16_Cassiopeia": 2,
            "TFT16_Ekko": 2, "TFT16_Galio": 2, "TFT16_Graves": 2,
            "TFT16_JarvanIV": 2, "TFT16_Kayle": 2, "TFT16_Leona": 2,
            "TFT16_Milio": 2, "TFT16_Nidalee": 2, "TFT16_Renekton": 2,
            "TFT16_Senna": 2, "TFT16_Seraphine": 2, "TFT16_Shyvana": 2,
            "TFT16_Syndra": 2, "TFT16_Taliyah": 2, "TFT16_TwistedFate": 2,
            "TFT16_Vex": 2, "TFT16_Zac": 2,
            # 3费
            "TFT16_Alistar": 3, "TFT16_Bard": 3, "TFT16_Elise": 3,
            "TFT16_Ezreal": 3, "TFT16_Garen": 3, "TFT16_Illaoi": 3,
            "TFT16_Jhin": 3, "TFT16_Karma": 3, "TFT16_Kled": 3,
            "TFT16_Lillia": 3, "TFT16_Neeko": 3, "TFT16_Rakan": 3,
            "TFT16_Rumble": 3, "TFT16_Vi": 3, "TFT16_Yone": 3,
            "TFT16_Zed": 3, "TFT16_Zeri": 3,
            # 4费
            "TFT16_Annie": 4, "TFT16_Aphelios": 4, "TFT16_Ashe": 4,
            "TFT16_Brand": 4, "TFT16_Caitlyn": 4, "TFT16_ChoGath": 4,
            "TFT16_Fiddlesticks": 4, "TFT16_Gnar": 4, "TFT16_Jayce": 4,
            "TFT16_LeBlanc": 4, "TFT16_Nasusus": 4, "TFT16_Renata": 4,
            "TFT16_Sejuani": 4, "TFT16_VelKoz": 4, "TFT16_Xayah": 4,
            "TFT16_Yorick": 4, "TFT16_Ziggs": 4,
            # 5费
            "TFT16_Aatrox": 5, "TFT16_Aurora": 5, "TFT16_Gragas": 5,
            "TFT16_Malzahar": 5, "TFT16_Nami": 5, "TFT16_Riven": 5,
            "TFT16_Samira": 5, "TFT16_Viego": 5, "TFT16_Zoe": 5,
        }
        return cost_map.get(unit_id, 1)
    
    def update_data(self) -> bool:
        """更新数据"""
        data = self.fetch_data()
        if not data:
            return False
        
        self.units = self.parse_units(data.get('units', {}))
        self.traits = self.parse_traits(data.get('traits', {}))
        self.items = self.parse_items(data.get('items', {}))
        self.last_update = datetime.now()
        
        # 保存缓存
        self.save_cache()
        
        return True
    
    def save_cache(self):
        """保存数据缓存"""
        cache_file = os.path.join(self.cache_dir, "tft_data_cache.json")
        
        cache_data = {
            'build_id': self.build_id,
            'last_update': self.last_update.isoformat() if self.last_update else None,
            'units': {uid: {
                'unit_id': u.unit_id,
                'name': u.name,
                'cost': u.cost,
                'count': u.count,
                'place': u.place,
                'top4': u.top4,
                'won': u.won,
                'top_items': u.top_items,
                'star_count': u.star_count,
                'star_place': u.star_place,
                'star_top4': u.star_top4,
                'star_won': u.star_won
            } for uid, u in self.units.items()},
            'traits': {tid: {
                'trait_id': t.trait_id,
                'name': t.name,
                'count': t.count,
                'place': t.place,
                'top4': t.top4,
                'won': t.won,
                'tier': t.tier
            } for tid, t in self.traits.items()},
            'items': {iid: {
                'item_id': i.item_id,
                'name': i.name,
                'count': i.count,
                'place': i.place,
                'top4': i.top4,
                'won': i.won
            } for iid, i in self.items.items()}
        }
        
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2)
    
    def load_cache(self) -> bool:
        """加载缓存数据"""
        cache_file = os.path.join(self.cache_dir, "tft_data_cache.json")
        
        if not os.path.exists(cache_file):
            return False
        
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
            
            self.build_id = cache_data.get('build_id')
            last_update_str = cache_data.get('last_update')
            if last_update_str:
                self.last_update = datetime.fromisoformat(last_update_str)
            
            # 解析units
            self.units = {}
            for uid, udata in cache_data.get('units', {}).items():
                self.units[uid] = UnitStats(
                    unit_id=udata['unit_id'],
                    name=udata['name'],
                    cost=udata['cost'],
                    count=udata['count'],
                    place=udata['place'],
                    top4=udata['top4'],
                    won=udata['won'],
                    top_items=[tuple(x) for x in udata['top_items']],
                    star_count=udata['star_count'],
                    star_place=udata['star_place'],
                    star_top4=udata['star_top4'],
                    star_won=udata['star_won']
                )
            
            # 解析traits
            self.traits = {}
            for tid, tdata in cache_data.get('traits', {}).items():
                self.traits[tid] = TraitStats(
                    trait_id=tdata['trait_id'],
                    name=tdata['name'],
                    count=tdata['count'],
                    place=tdata['place'],
                    top4=tdata['top4'],
                    won=tdata['won'],
                    tier=tdata['tier']
                )
            
            # 解析items
            self.items = {}
            for iid, idata in cache_data.get('items', {}).items():
                self.items[iid] = ItemStats(
                    item_id=idata['item_id'],
                    name=idata['name'],
                    count=idata['count'],
                    place=idata['place'],
                    top4=idata['top4'],
                    won=idata['won']
                )
            
            return True
            
        except Exception as e:
            print(f"加载缓存失败: {e}")
            return False
    
    def get_top_units(self, cost: Optional[int] = None, limit: int = 10) -> List[UnitStats]:
        """获取优先级最高的弈子"""
        units = list(self.units.values())
        
        if cost is not None:
            units = [u for u in units if u.cost == cost]
        
        # 按优先级排序
        units.sort(key=lambda u: u.priority_score, reverse=True)
        
        return units[:limit]
    
    def get_unit_by_name(self, name: str) -> Optional[UnitStats]:
        """根据中文名获取弈子"""
        for unit in self.units.values():
            if unit.name == name:
                return unit
        return None
    
    def get_unit_recommendations(self, level: int, gold: int) -> List[UnitStats]:
        """根据等级和金币获取推荐弈子"""
        recommendations = []
        
        # 根据等级确定主要拿牌费用
        if level <= 4:
            primary_costs = [1, 2]
        elif level <= 6:
            primary_costs = [2, 3]
        elif level <= 7:
            primary_costs = [3, 4]
        elif level <= 8:
            primary_costs = [4, 5]
        else:
            primary_costs = [4, 5]
        
        # 获取各费用的顶级弈子
        for cost in primary_costs:
            top_units = self.get_top_units(cost=cost, limit=5)
            recommendations.extend(top_units)
        
        # 按优先级重新排序
        recommendations.sort(key=lambda u: u.priority_score, reverse=True)
        
        return recommendations[:10]
    
    def should_buy(self, unit_name: str, level: int, gold: int, current_units: Dict[str, int]) -> Tuple[bool, str]:
        """判断是否应该购买某个弈子"""
        unit = self.get_unit_by_name(unit_name)
        if not unit:
            return False, "未找到弈子数据"
        
        # 检查金币是否足够
        if gold < unit.cost:
            return False, f"金币不足 (需要{unit.cost}, 当前{gold})"
        
        # 检查是否是推荐弈子
        recommendations = self.get_unit_recommendations(level, gold)
        rec_names = [u.name for u in recommendations]
        
        if unit.name not in rec_names:
            return False, f"{unit.name} 当前不推荐购买"
        
        # 检查是否已有2星或正在追3
        current_count = current_units.get(unit.name, 0)
        if current_count >= 6:
            return False, f"{unit.name} 已拥有6个(3星), 无需再买"
        
        # 检查等级是否适合拿该费用弈子
        if level < 5 and unit.cost >= 4:
            return False, f"等级{level}不建议拿{unit.cost}费卡"
        
        # 检查金币保留策略
        if level >= 7 and gold < 33:
            return False, f"升级后金币低于33, 建议存钱"
        
        # 综合评分判断
        if unit.top4 < 0.4:
            return False, f"{unit.name} 前四率过低 ({unit.top4:.1%})"
        
        return True, f"推荐购买! 前四率{unit.top4:.1%}, 胜率{unit.won:.1%}"


# 测试代码
if __name__ == "__main__":
    parser = TFTDataParser()
    
    # 尝试加载缓存
    if parser.load_cache():
        print(f"已加载缓存数据, 更新时间: {parser.last_update}")
    
    # 更新数据
    print("正在更新数据...")
    if parser.update_data():
        print(f"数据更新成功! 共{len(parser.units)}个弈子, {len(parser.traits)}个羁绊, {len(parser.items)}个装备")
        
        # 显示顶级弈子
        print("\n=== 各费用顶级弈子 ===")
        for cost in [1, 2, 3, 4, 5]:
            units = parser.get_top_units(cost=cost, limit=3)
            print(f"\n{cost}费卡推荐:")
            for u in units:
                print(f"  {u.name}: 前四率{u.top4:.1%}, 胜率{u.won:.1%}")
                if u.top_items:
                    items_str = ", ".join([f"{item[0]}" for item in u.top_items])
                    print(f"    推荐装备: {items_str}")
    else:
        print("数据更新失败, 使用缓存数据")
