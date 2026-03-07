import config

# ==========================================
# レアリティ定義
# ==========================================
RARITY_SETTINGS = {
    "コモン": {"weight": 60, "price_mult": 1.0, "stat_mult": 1.0, "color": config.GRAY},
    "レア":   {"weight": 25, "price_mult": 1.5, "stat_mult": 1.6, "color": config.SKY_BLUE},
    "激レア": {"weight": 12, "price_mult": 2.0, "stat_mult": 2.3, "color": config.PURPLE},
    "伝説":   {"weight": 3,  "price_mult": 3.6, "stat_mult": 4.0, "color": config.RED}
}

# ==========================================
# ショップアイテム定義
# ==========================================
SHOP_ITEMS = [
    # --- 武器 ---
    {
        "type": "weapon", "id": "pistol", "name": "ピストル", "cost": 25, "desc": "遠距離・標準",
        "data": {"class_id": "pistol", "type": "ranged", "dmg": 16, "cooldown": 38, "range": 450, "color": config.YELLOW}
    },
    {
        "type": "weapon", "id": "knife", "name": "ナイフ", "cost": 25, "desc": "近距離・高威力",
        "data": {"class_id": "knife", "type": "melee", "dmg": 20, "cooldown": 20, "range": 150, "color": config.WHITE}
    },
    {
        "type": "weapon", "id": "smg", "name": "SMG", "cost": 30, "spawn_weight": 10, "inflation_rate": 6,
        "desc": "連射・低威力",
        "data": {"class_id": "smg", "type": "ranged", "dmg": 5, "cooldown": 12, "range": 390, "scaling": 0.4, "color": (0, 255, 255)}
    },
    {
        "type": "weapon", "id": "hammer", "name": "ハンマー", "cost": 30, "spawn_weight": 8, "inflation_rate": 5,
        "desc": "粉砕・広範囲",
        "data": {"class_id": "hammer", "type": "melee", "dmg": 35, "cooldown": 60, "range": 180, "scaling": 2.0, "color": (139, 69, 19)}
    },
    {
        "type": "weapon", "id": "sniper", "name": "スナイパー", "cost": 35, "spawn_weight": 5, "inflation_rate": 8,
        "desc": "遠距離・高威力",
        "data": {"class_id": "sniper", "type": "ranged", "dmg": 35, "cooldown": 130, "range": 800, "scaling": 1.5, "color": config.SNIPER_COLOR}
    },

    # --- 構造物 ---
    {"type": "structure", "id": "mine", "name": "地雷製造機", "cost": 30, "spawn_weight": 7, "desc": "地雷を定期設置"},
    {"type": "structure", "id": "turret", "name": "タレット", "cost": 40, "spawn_weight": 8, "desc": "固定砲台(Wave毎)"},
    {"type": "structure", "id": "garden", "name": "ガーデン", "cost": 110, "spawn_weight": 6, "desc": "回復フルーツ生成", "inflation_rate": 7},

    # --- ステータス ---
    {"type": "stat", "key": "max_hp", "val": 3, "name": "おにぎり", "cost": 15, "spawn_weight": 8, "desc": "最大HP +3"},
    {"type": "stat", "key": "melee_dmg", "val": 2, "name": "プロテイン", "cost": 25, "desc": "近接ダメ +2"},
    {"type": "stat", "key": "ranged_dmg", "val": 2, "name": "スコープ", "cost": 25, "desc": "遠距離ダメ +2"},
    {"type": "stat", "key": "engineering", "val": 3, "name": "レンチ", "cost": 32, "desc": "工学 +3"},
    {"type": "stat", "key": "atk_speed", "val": 10, "name": "コーヒー", "cost": 30, "desc": "攻撃速度 +10%"},
    {"type": "stat", "key": "speed", "val": 1, "name": "スニーカー", "cost": 25, "desc": "移動速度 +1"},
    {"type": "stat", "key": "knockback", "val": 1, "name": "グローブ", "cost": 30, "desc": "ノックバック +1"},

    # --- 特殊 ---
    {"type": "stat", "key": "regen_cooldown", "val": -30, "name": "絆創膏", "cost": 15, "desc": "自然治癒速度UP"},
    # ミサイル強化アイテム
    {"type": "stat", "key": "missile_damage", "val": 5, "name": "火薬樽", "cost": 35, "desc": "ミサイル威力 +5"},
    # --- 回復 ---
    {"type": "heal", "val": 10, "name": "ポーション", "cost": 15, "desc": "HP 10回復", "fixed_price": True}
]

# 初期選択画面用のデータ
STARTING_WEAPONS = [
    {"name": "ピストル", "desc": "バランス型", "color": (255, 255, 0), "id": "pistol", "type": "ranged"},
    {"name": "ナイフ", "desc": "近接・高速", "color": (200, 200, 200), "id": "knife", "type": "melee"},
    {"name": "SMG", "desc": "連射・低威力", "color": (0, 255, 255), "id": "smg", "type": "ranged"},
    {"name": "ハンマー", "desc": "粉砕・広範囲", "color": (139, 69, 19), "id": "hammer", "type": "melee"},
]