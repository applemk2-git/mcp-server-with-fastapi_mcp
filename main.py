# -*- coding: utf-8 -*-
import httpx
from fastapi import FastAPI, HTTPException
import uvicorn
from pydantic import BaseModel, Field
from typing import Optional
from fastapi_mcp import FastApiMCP

app = FastAPI()

# 日本の主要都市の緯度・経度マップ (都道府県庁所在地等を含む)
CITY_COORDS = {
    "札幌": (43.0619, 141.3544),  # 北海道
    "青森": (40.8221, 140.7468),  # 青森県
    "盛岡": (39.7036, 141.1525),  # 岩手県
    "仙台": (38.2691, 140.8694),  # 宮城県
    "秋田": (39.7207, 140.1025),  # 秋田県
    "山形": (38.2556, 140.3393),  # 山形県
    "福島": (37.7503, 140.4675),  # 福島県
    "水戸": (36.3659, 140.4715),  # 茨城県
    "宇都宮": (36.5664, 139.8829),  # 栃木県
    "前橋": (36.3895, 139.0634),  # 群馬県
    "さいたま": (35.8608, 139.6435),  # 埼玉県
    "千葉": (35.6077, 140.1069),  # 千葉県
    "東京": (35.6895, 139.6917),  # 東京都
    "横浜": (35.4437, 139.6380),  # 神奈川県
    "新潟": (37.9167, 139.0367),  # 新潟県
    "富山": (36.6959, 137.2117),  # 富山県
    "金沢": (36.5947, 136.6251),  # 石川県
    "福井": (36.0657, 136.2225),  # 福井県
    "甲府": (35.6639, 138.5681),  # 山梨県
    "長野": (36.6512, 138.181),  # 長野県
    "岐阜": (35.4236, 136.7606),  # 岐阜県
    "静岡": (34.9756, 138.3828),  # 静岡県
    "名古屋": (35.1815, 136.9066),  # 愛知県
    "津": (34.7185, 136.5057),  # 三重県
    "大津": (35.0044, 135.8686),  # 滋賀県
    "京都": (35.0116, 135.7681),  # 京都府
    "大阪": (34.6864, 135.52),  # 大阪府
    "神戸": (34.6913, 135.1830),  # 兵庫県
    "奈良": (34.6851, 135.8048),  # 奈良県
    "和歌山": (34.2305, 135.1717),  # 和歌山県
    "鳥取": (35.5033, 134.2377),  # 鳥取県
    "松江": (35.4723, 133.0542),  # 島根県
    "岡山": (34.6617, 133.935),  # 岡山県
    "広島": (34.3853, 132.4553),  # 広島県
    "山口": (34.1859, 131.4705),  # 山口県
    "徳島": (34.0658, 134.5594),  # 徳島県
    "高松": (34.3428, 134.0466),  # 香川県
    "松山": (33.8399, 132.7653),  # 愛媛県
    "高知": (33.5597, 133.5312),  # 高知県
    "福岡": (33.5902, 130.4017),  # 福岡県
    "佐賀": (33.2494, 130.2988),  # 佐賀県
    "長崎": (32.7503, 129.8777),  # 長崎県
    "熊本": (32.7898, 130.7417),  # 熊本県
    "大分": (33.2380, 131.6125),  # 大分県
    "宮崎": (31.9111, 131.4239),  # 宮崎県
    "鹿児島": (31.5954, 130.5578),  # 鹿児島県
    "那覿": (26.2129, 127.6794),  # 沖縄県
}

# Open-Meteo の天気コードから説明へのマップ
WEATHER_CONDITIONS = {
    0: "晴れ",
    1: "主に晴れ",
    2: "一部曇り",
    3: "曇り",
    45: "霧",
    48: "霧",
    51: "霧雨",
    53: "霧雨",
    55: "霧雨",
    56: "凍結霧雨",
    57: "凍結霧雨",
    61: "弱い雨",
    63: "雨",
    65: "強い雨",
    66: "凍結雨",
    67: "強い凍結雨",
    71: "弱い雪",
    73: "雪",
    75: "強い雪",
    77: "雪",
    80: "弱いにわか雨",
    81: "にわか雨",
    82: "強いニワカ雨",
    85: "弱い雪か雨",
    86: "強い雪か雨",
    95: "雷雨",
    96: "雷雨 (雹あり)",
    99: "雷雨 (強い雹)",
}


class WeatherInput(BaseModel):
    city: str = Field(
        ...,
        description="日本の県庁所在地の都市名（例: 東京、横浜、大阪、長野）。「市」の字は付けないでください（例: 「長野市」ではなく「長野」）。",
        example="東京",
    )


class WeatherResponse(BaseModel):
    temperature: Optional[float] = Field(None, description="現在の気温 (°C)")
    weather_code: Optional[int] = Field(None, description="天気コード")
    condition: Optional[str] = Field(None, description="天気の説明")


@app.post(
    "/weather",
    operation_id="get_weather",
    response_model=WeatherResponse,
    summary="現在の天気を応答するエンドポイント",
    description="指定された日本の都市の現在の天気を取得します。",
    tags=["mcp"],
)
async def get_weather(inputData: WeatherInput):
    if inputData.city not in CITY_COORDS:
        raise HTTPException(status_code=400, detail="Unsupported city")
    lat, lon = CITY_COORDS[inputData.city]
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="Failed to fetch weather data")
        data = response.json()
        current = data.get("current_weather", {})
        temp = current.get("temperature")
        code = current.get("weathercode")
        condition = WEATHER_CONDITIONS.get(code, "不明")
    return WeatherResponse(temperature=temp, weather_code=code, condition=condition)


mcp = FastApiMCP(
    app,
    name="sample-mcp-server",
    description="日本の都市の現在天気を提供するサンプルMCPサーバーです。",
    include_tags=["mcp"],
)

mcp.mount_http(mount_path="/weather/mcp")


def main():
    uvicorn.run("main:app", host="127.0.0.1", port=9999, reload=False)


if __name__ == "__main__":
    main()
