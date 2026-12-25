"""Display-ready compound terms for localized classic-RTS TTS labels.

Keys are exact English strings from ``ui/tts.txt`` that would otherwise read
awkwardly when composed token-by-token.  Each value holds 12 translations in
``classic_rts_i18n_extra.LOCALES`` order.
"""
from __future__ import annotations

# en: (be, cs, de, es, fr, it, pl, pt-BR, ru, sk, vi, zh)
PHRASES = {
    "Vespene Gas": ("Газ веспен", "vespenský plyn", "Vespengas", "gas vespén", "gaz vespène", "gas vespene", "gaz wespene", "gás vespênio", "газ веспен", "vespenský plyn", "khí Vespene", "高能瓦斯"),
    "Command Center": ("Камандны цэнтр", "Velitelské centrum", "Kommandozentrum", "Centro de mando", "Centre de commandement", "Centro di comando", "Centrum dowodzenia", "Centro de Comando", "Командный центр", "Veliteľské centrum", "Trung Tâm Chỉ Huy", "指挥中心"),
    "Town Hall": ("Ратуша", "Radnice", "Rathaus", "Ayuntamiento", "Hôtel de ville", "Municipio", "Ratusz", "Prefeitura", "Ратуша", "Radnica", "Tòa Thị Chính", "城镇大厅"),
    "Night Elf": ("Ночны эльф", "Noční elf", "Nachtelf", "Elfo nocturno", "Elfe de la nuit", "Elfo notturno", "Elf nocny", "Elfo Noturno", "Ночной эльф", "Nočný elf", "Yêu Tinh Đêm", "暗夜精灵"),
    "Hunter's Hall": ("Зала паляўнічых", "Síň lovců", "Jägerhalle", "Sala de Cazadores", "Salle des Chasseurs", "Sala dei Cacciatori", "Sala Łowców", "Salão dos Caçadores", "Зал охотников", "Sieň lovcov", "Sảnh Thợ Săn", "猎手大厅"),
    "Siege Tank": ("Абсадны танк", "Oblehový tank", "Belagerungspanzer", "Tanque de asedio", "Char de siège", "Carro d'assedio", "Czołg oblężeniowy", "Tanque de Cerco", "Осадный танк", "Oblehový tank", "Xe Tăng Công Thành", "攻城坦克"),
    "Engineering Bay": ("Інжынерны аддзел", "Inženýrská hala", "Ingenieurbaucht", "Bahía de ingeniería", "Baie d'ingénierie", "Baia di ingegneria", "Hala inżynierii", "Baía de Engenharia", "Инженерный отсек", "Inžinierska hala", "Khoang Kỹ Thuật", "工程湾"),
    "Cybernetics Core": ("Кібернетычнае ядро", "Kybernetické jádro", "Kybernetikkern", "Núcleo cibernético", "Noyau cybernétique", "Nucleo cibernetico", "Rdzeń cybernetyki", "Núcleo Cibernético", "Кибернетическое ядро", "Kybernetické jadro", "Lõi Điều Khiển", "控制核"),
    "Science Vessel": ("Навуковы карабель", "Vědecká loď", "Wissenschaftsschiff", "Nave científica", "Vaisseau scientifique", "Nave scientifica", "Statek naukowy", "Navio Científico", "Научный корабль", "Vedecká loď", "Tàu Khoa Học", "科学球"),
    "Supply Depot": ("Склад паставак", "Sklad zásob", "Versorgungslager", "Depósito de suministro", "Dépôt de ravitaillement", "Deposito di approvvigionamento", "Magazyn zaopatrzenia", "Depósito de Suprimento", "Склад снабжения", "Sklad zásob", "Kho Hậu Cần", "补给站"),
    "Vespene": ("веспен", "vespenský", "Vespen", "vespén", "vespène", "vespene", "wespene", "vespênio", "веспен", "vespenský", "Vespene", "瓦斯"),
    "Gas": ("газ", "plyn", "Gas", "gas", "gaz", "gas", "gaz", "gás", "газ", "plyn", "khí", "气体"),
    "Ancient": ("Старажытны", "Prastarý", "Uralter", "Anciano", "Ancien", "Antico", "Prastary", "Ancião", "Древний", "Prastarý", "Cổ Đại", "远古"),
    "Protector": ("Ахоўнік", "Ochránce", "Beschützer", "Protector", "Protecteur", "Protettore", "Opiekun", "Protetor", "Защитник", "Ochranca", "Người Bảo Vệ", "守护者"),
    "Wisp": ("Дух", "Duch", "Wisp", "Espíritu", "Feu follet", "Spirito", "Duch", "Espírito", "Дух", "Duch", "Tinh Linh", "小精灵"),
    "Force": ("Сілавое", "Sílové", "Kraftfeld", "Campo de fuerza", "Champ de force", "Campo di forza", "Siłowe", "Campo de Força", "Силовое", "Silové", "Lực Trường", "力场"),
    "Field": ("поле", "pole", "feld", "campo", "champ", "campo", "pole", "campo", "поле", "pole", "Trường", "场"),
    "Light": ("Святло", "světlo", "Licht", "Luz", "Lumière", "Luce", "Światło", "Luz", "Свет", "svetlo", "Ánh Sáng", "光"),
    "Cannon": ("гармата", "dělo", "Kanone", "cañón", "canon", "cannone", "działo", "canhão", "пушка", "delo", "Pháo", "炮"),
    "Storm": ("шторм", "bouře", "Sturm", "tormenta", "tempête", "tempesta", "burza", "tempestade", "шторм", "búrka", "Bão", "风暴"),
    "Shields": ("шчыты", "štíty", "Schilde", "escudos", "boucliers", "scudi", "tarcze", "escudos", "щиты", "štíty", "Khiên", "护盾"),
    "Plasma": ("плазменныя", "plazmové", "Plasma", "plasma", "plasma", "plasma", "plazmowe", "plasma", "плазменные", "plazmové", "Plasma", "等离子"),
    "Psi": ("псі", "psi", "Psi", "psi", "psi", "psi", "psi", "psi", "пси", "psi", "Psi", "灵能"),
    "Yamato": ("Гармата Ямато", "Kanón Jamato", "Yamato-Kanone", "Cañón Yamato", "Canon Yamato", "Cannone Yamato", "Działo Yamato", "Canhão Yamato", "Пушка Ямато", "Kanón Jamato", "Pháo Yamato", "大和炮"),
}
