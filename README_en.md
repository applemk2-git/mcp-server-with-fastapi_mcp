# MCP Server with FastAPI_MCP

> **Introduction**
> I am a network engineer by profession. I dabble in programming as a hobby.
> Therefore, there might be immature parts in the code quality and design.
> Please understand this.

This is an application that creates an MCP server using FastAPI_MCP.
**The logic in the endpoints is sample-only, so please modify it on the user side.**

## **Notes**
This app responds with weather information as sample processing.
Weather information uses the API from Open-Meteo.com.
Open-Meteo data is provided under CC BY 4.0 license and allows non-commercial use.
I don't think anyone will use this program commercially as is, but if you do, please check the Open-Meteo terms of use.

## Project Overview

This application provides the following main features:

- **MCP Integration**: Functions as an MCP server using FastApiMCP, allowing external clients to use weather retrieval tools
- **Weather Forecast API**: Retrieves current weather (temperature, weather code, weather description) for major Japanese cities and prefecture capitals
- **FastAPI-based**: Uses a fast and reliable REST API framework
- **Open-Meteo Integration**: Uses a reliable weather data provider

## Required Environment and Dependencies

### System Requirements
- Python 3.13 or higher
- uv (Python package manager)

### Dependencies
- `fastapi>=0.118.0`: Web API framework
- `fastapi-mcp>=0.4.0`: MCP integration library
- `uvicorn>=0.37.0`: ASGI server
- `httpx>=0.27.0`: Asynchronous HTTP client

## Installation and Execution Methods

### 1. Clone Repository
```bash
git clone https://github.com/applemk2-git/mcp-server-with-fastapi_mcp.git
cd mcp-server-with-fastapi_mcp
```

### 2. Install Dependencies
```bash
uv sync
```

### 3. Run Application
```bash
uv run main.py
```

Once the application starts, the server will run at `http://localhost:9999`.
In this program, the MCP mount path is set to `/weather/mcp`, so access to MCP is `http://localhost:9999/weather/mcp`.

### 4. Using MCP Client
To use this MCP server, add the following settings in the MCP client:

```json
{
  "weather-server": {
    "transport": "streamable-http",
    "url": "http://localhost:9999/weather/mcp"
  }
}
```

#### Example Using Streamlit MCP Agent
If you have an agent application with MCP client function, anything is fine, but here's an example using [streamlit-mcp-agent](https://github.com/applemk2-git/streamlit-mcp-agent).

#### **MCP Settings Screen**:
![MCP Settings Screen](sample_images/mcp_settings.png)

#### **Tool Execution in Progress**:
![Tool Execution in Progress](sample_images/getweather.png)

#### **Execution Results**:
![Execution Results](sample_images/result.png)

As shown, we can retrieve information via the MCP server.

## Points When Replacing Endpoint Processing with Individual Logic
- Be sure to change the `operation_id`, `summary`, and `description` in the `@app.post` decorator to match your business content. The `operation_id` is the tool name recognized by AI agents, and `summary` and `description` are used by AI agents to understand the tool's processing. Write them carefully, as if written carelessly, AI agents will not use the tool.
```
  @app.post(
      "/weather",
      operation_id="get_weather",
      response_model=WeatherResponse,
      summary="Endpoint that responds to current weather",
      description="Retrieves the current weather for a specified Japanese city.",
      tags=["mcp"],
  )
```
- In this sample, the tag "mcp" is used. In creating the mcp instance this time, include_tags=["mcp"] is set, and only endpoint logics containing this tag are applied to the mcp server. Therefore, endpoints that do not contain this tag cannot be used via mcp. Please modify the tag name accordingly.
```
  mcp = FastApiMCP(
      app,
      name="sample-mcp-server",
      description="Sample MCP server providing current weather of Japanese cities.",
      include_tags=["mcp"],
  )
```
- For Input classes, please describe description and example for each field using `Field`. Based on these two descriptions, AI agents think about what to set for arguments. If this is done carelessly, arguments will not be passed correctly.
- For Output classes, please also describe description and example for each field using `Field`. This is used for AI agents to understand the return values of the tool. Please write carefully.
- In this sample, the mcp server is published at /weather/mcp. Please adjust the path to fit your usage environment.
```
  mcp.mount_http(mount_path="/weather/mcp")
```

## Usage Examples
I repeat, the following is the usage method for running the sample logic as is.
In practice, replace this weather processing with your own business logic.

### Using Weather Retrieval Tool
This MCP server provides the following tool:

- **get_weather**: Retrieves current weather for a specified Japanese city

#### Parameters
- `city`: Urban name of Japanese prefecture capital (e.g. Tokyo, Yokohama, Osaka, Nagano). Do not include the "city" suffix (e.g. use "Nagano" not "Nagano City").

#### Return Values
- `temperature`: Current temperature (°C)
- `weather_code`: Weather code (Open-Meteo standard)
- `condition`: Weather description (in Japanese)

### Sample Request
```
City: Tokyo
Response: Temperature=18.5°C, Weather=Sunny
```

### Supported Cities
Supports major Japanese cities including:
札幌、青森、盛岡、仙台、秋田、山形、福島、水戸、宇都宮、前橋、さいたま、千葉、東京、横浜、新潟、富山、金沢、福井、甲府、長野、岐阜、静岡、名古屋、津、大津、京都、大阪、神戸、奈良、和歌山、鳥取、松江、岡山、広島、山口、徳島、高松、松山、高知、福岡、佐賀、長崎、熊本、大分、宮崎、鹿児島、那覿

## Feature Details

### API Endpoints
- `POST /weather`: Weather retrieval endpoint (MCP tool provision)
- `GET /docs`: FastAPI auto-generated documentation

### Data Source
- **Open-Meteo API**: Retrieves real-time weather data
- **Supported Cities**: Internal coordinate map holds longitude and latitude information for 47 cities including Japanese prefecture capitals

### Error Handling
- Appropriate error response for unsupported cities
- Error handling for Open-Meteo API connection failure
- Appropriate HTTP status code error returns

### Customization
- Possible to extend supported cities by expanding the `CITY_COORDS` map
- Possible to customize weather descriptions by changing the `WEATHER_CONDITIONS` map

## License

This project is licensed under Apache License 2.0. Please refer to the [LICENSE](LICENSE) file for details.

## Notes

- Depending on external API (Open-Meteo), always get latest weather data
- Follow usage terms of Open-Meteo or the open data provider
- Recommend implementing appropriate error handling and logging for actual operation

## About Development Environment

This project adopts `uv` as the package manager. Please refer to the [uv documentation](https://pypi.org/project/uv/) for details.

You can start the development server by directly executing `main.py`. Hot reloading is disabled, so change uvicorn settings if needed.
