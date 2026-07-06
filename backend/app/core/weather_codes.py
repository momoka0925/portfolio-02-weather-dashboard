# WMO Weather interpretation codes (Open-Meteoの weather_code) を日本語テキストへ対応付ける。
# 参考: https://open-meteo.com/en/docs (WMO Weather interpretation codes)
WEATHER_CODE_TEXT: dict[int, str] = {
    0: "快晴",
    1: "晴れ",
    2: "一部曇り",
    3: "曇り",
    45: "霧",
    48: "霧氷の霧",
    51: "霧雨（弱）",
    53: "霧雨（中）",
    55: "霧雨（強）",
    56: "着氷性の霧雨（弱）",
    57: "着氷性の霧雨（強）",
    61: "雨（弱）",
    63: "雨（中）",
    65: "雨（強）",
    66: "着氷性の雨（弱）",
    67: "着氷性の雨（強）",
    71: "雪（弱）",
    73: "雪（中）",
    75: "雪（強）",
    77: "霧雪",
    80: "にわか雨（弱）",
    81: "にわか雨（中）",
    82: "にわか雨（激しい）",
    85: "にわか雪（弱）",
    86: "にわか雪（強）",
    95: "雷雨",
    96: "雷雨（弱いひょう）",
    99: "雷雨（強いひょう）",
}


def weather_text(code: int) -> str:
    return WEATHER_CODE_TEXT.get(code, "不明")
