## UI Pro Max Search Results
**Domain:** chart | **Query:** real-time monitoring time series trend sensor
**Source:** charts.csv | **Found:** 4 results

### Result 1
- **Data Type:** Trend Over Time
- **Keywords:** trend, time-series, line, growth, timeline, progress
- **Best Chart Type:** Line Chart
- **Secondary Options:** Area Chart, Smooth Area
- **When to Use:** Data has a time axis; user needs to observe rise/fall trends or rate of change over a continuous period
- **When NOT to Use:** Fewer than 4 data points (use stat card); more than 6 series (visual noise); no time dimension exists
- **Data Volume Threshold:** <1000 pts: SVG; ≥1000 pts: Canvas + downsampling; >10000: aggregate to intervals
- **Color Guidance:** Primary: #0080FF. Multiple series: distinct colors + distinct line styles. Fill: 20% opacity
- **Accessibility Grade:** AA
- **Accessibility Notes:** Differentiate series by line style (solid/dashed/dotted) not color alone. Add pattern overlays for colorblind users.
- **A11y Fallback:** Dashed/dotted lines per series; togglable data table with timestamps and values
- **Library Recommendation:** Chart.js, Recharts, ApexCharts
- **Interactive Level:** Hover + Zoom

### Result 2
- **Data Type:** Anomaly Detection
- **Keywords:** anomaly, outlier, spike, alert, detection, monitoring, deviation
- **Best Chart Type:** Line Chart with Highlights
- **Secondary Options:** Scatter with Alert
- **When to Use:** Monitoring a time-series for outliers; alerting users to unexpected spikes or dips in operational data
- **When NOT to Use:** Anomalies are predefined categories (use bar with highlight); real-time context without a pause control
- **Data Volume Threshold:** Stream at ≤60fps with Canvas; batch: up to 10,000 pts; mark anomalies as a separate data layer
- **Color Guidance:** Normal: #0080FF solid line. Anomaly marker: #FF0000 circle + filled. Alert band: #FFF3CD background zone
- **Accessibility Grade:** AA
- **Accessibility Notes:** Use shape marker (not color only) for anomaly points. Add text annotation per anomaly event.
- **A11y Fallback:** Text alert annotation per anomaly; anomaly summary list panel alongside chart
- **Library Recommendation:** D3.js, Plotly, ApexCharts
- **Interactive Level:** Hover + Alert

### Result 3
- **Data Type:** Real-Time Streaming
- **Keywords:** streaming, real-time, ticker, live, velocity, pulse, monitoring
- **Best Chart Type:** Streaming Area Chart
- **Secondary Options:** Ticker Tape, Moving Gauge
- **When to Use:** Live monitoring dashboards; IoT/ops data updating at ≥1 Hz; user needs current value at a glance
- **When NOT to Use:** Update frequency < 1/min (use periodic-refresh line chart); flashing content without reduced-motion support
- **Data Volume Threshold:** Canvas/WebGL required. Buffer last 60–300s of data. Downsample older data on scroll
- **Color Guidance:** Current pulse: #00FF00 (dark theme) or #0080FF (light theme). History: fading opacity. Grid: dark background
- **Accessibility Grade:** B
- **Accessibility Notes:** Pause/resume control required. Current value as large visible text KPI. Respect prefers-reduced-motion.
- **A11y Fallback:** Pause/resume button required; current value shown as large text KPI; prefers-reduced-motion: freeze animation
- **Library Recommendation:** Smoothed D3.js, CanvasJS
- **Interactive Level:** Real-time + Pause + Zoom

### Result 4
- **Data Type:** Stock / Trading OHLC
- **Keywords:** stock, trading, ohlc, candlestick, finance, price, volume
- **Best Chart Type:** Candlestick Chart
- **Secondary Options:** OHLC Bar, Heikin-Ashi
- **When to Use:** Financial time-series with Open/High/Low/Close data; trading or investment product context only
- **When NOT to Use:** Non-financial audience; no OHLC data available (use line chart); accessibility-first context
- **Data Volume Threshold:** Real-time: Canvas required. Historical: paginate by time range. Max 500 candles visible at once
- **Color Guidance:** Bullish: #26A69A. Bearish: #EF5350. Volume bars: 40% opacity below. Body fill vs hollow for OHLC style
- **Accessibility Grade:** B
- **Accessibility Notes:** Provide OHLC data table. Colorblind: use fill vs outline pattern (bullish = filled, bearish = hollow).
- **A11y Fallback:** OHLC data table with sortable columns; numeric summary panel (daily change %)
- **Library Recommendation:** Lightweight Charts (TradingView), ApexCharts
- **Interactive Level:** Real-time + Hover + Zoom

