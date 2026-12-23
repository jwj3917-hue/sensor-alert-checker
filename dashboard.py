import csv
from pathlib import Path

THRESHOLD = 58
CSV_PATH = Path(__file__).with_name("sensor_log.csv")

with CSV_PATH.open(newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)
    records = [(row["시간"], float(row["온도"])) for row in reader]

count = len(records)
over_count = sum(temp > THRESHOLD for _, temp in records)

print("우리 공장 온도 관제판")
print(f"기록 수: {count}개")

if records:
    average = sum(temp for _, temp in records) / count
    max_time, max_temp = max(records, key=lambda record: record[1])
    print(f"평균 온도: {average:.1f}도")
    print(f"최고 온도: {max_time} {max_temp:.1f}도")
else:
    print("평균 온도: 없음")
    print("최고 온도: 없음")

print(f"기준값({THRESHOLD}도) 초과 횟수: {over_count}회")

for time, temp in sorted(records, key=lambda record: record[0]):
    bar = "■" * max(0, int(temp - 45))
    alert = "경보" if temp > THRESHOLD else ""
    print(" ".join(part for part in (time, f"{temp:.1f}도", bar, alert) if part))

# 인터넷 없이 열 수 있는 웹 보고서를 같은 폴더에 저장합니다.
from html import escape
import math

REPORT_PATH = CSV_PATH.with_name("report.html")
ordered_records = sorted(records, key=lambda record: record[0])
average_text = f"{average:.1f}°C" if records else "없음"
highest_text = f"{max_temp:.1f}°C" if records else "없음"
highest_time = escape(max_time) if records else "기록 없음"

# 0도를 포함하는 축을 만들고 모든 막대에 같은 비율을 적용합니다.
scale_min = min(0, math.floor(min((temp for _, temp in records), default=0) / 10) * 10)
scale_max = max(10, math.ceil(max((temp for _, temp in records), default=0) / 10) * 10)
scale_range = scale_max - scale_min
zero_position = -scale_min / scale_range * 100
chart_rows = []
table_rows = []

for time, temp in ordered_records:
    safe_time = escape(time)
    is_alert = temp > THRESHOLD
    state = "경보" if is_alert else "정상"
    color_class = "alert" if is_alert else "normal"
    position = (temp - scale_min) / scale_range * 100
    left = min(position, zero_position)
    width = abs(position - zero_position)
    chart_rows.append(
        f'<div class="chart-row"><span class="time">{safe_time}</span>'
        f'<div class="track"><div class="bar {color_class}" '
        f'style="left:{left:.3f}%;width:{width:.3f}%"></div></div>'
        f'<span class="value {color_class}">{temp:.1f}°C'
        f'{" · 경보" if is_alert else ""}</span></div>'
    )
    table_rows.append(
        f'<tr><td>{safe_time}</td><td>{temp:.1f}°C</td>'
        f'<td><span class="status {color_class}">{state}</span></td></tr>'
    )

chart_html = "\n".join(chart_rows) or '<p class="empty">기록이 없습니다.</p>'
table_html = "\n".join(table_rows) or '<tr><td colspan="3">기록이 없습니다.</td></tr>'

# 대표 색상은 CSS의 --primary 값만 변경하면 됩니다.
report_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>우리 공장 온도 관제판</title>
<style>
:root {{
    --primary: #2563eb;
    --danger: #dc2626;
    --ink: #172b4d;
    --muted: #53647b;
    --line: #dbe4f0;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: #f1f5fb; color: var(--ink);
        font-family: system-ui, "Malgun Gothic", sans-serif; line-height: 1.5; }}
header {{ background: var(--primary); color: white; padding: 36px 24px; }}
.header-inner, main {{ max-width: 1050px; margin: auto; }}
h1 {{ margin: 0; font-size: clamp(23px, 4vw, 34px); }}
header p {{ margin: 7px 0 0; font-size: 15px; }}
main {{ padding: 24px 16px 40px; }}
.cards {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; }}
.card, .panel {{ background: white; border: 1px solid var(--line);
                 border-radius: 14px; padding: 20px; }}
.card {{ border-top: 4px solid var(--primary); }}
.card.alert-card {{ border-top-color: var(--danger); }}
.card-label {{ color: var(--muted); font-size: 14px; }}
.card-value {{ display: block; font-size: clamp(23px, 3vw, 32px);
               font-weight: 750; margin-top: 8px; overflow-wrap: anywhere; }}
.card small {{ color: var(--muted); }}
.panel {{ margin-top: 20px; }}
h2 {{ font-size: 20px; margin: 0 0 16px; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 16px; color: var(--muted); font-size: 13px; }}
.dot {{ display: inline-block; width: 12px; height: 12px; border-radius: 3px;
        vertical-align: -1px; margin-right: 5px; background: var(--primary); }}
.dot.alert {{ background: var(--danger); }}
.chart-row {{ display: grid; grid-template-columns: 62px minmax(0, 1fr) 118px;
              align-items: center; gap: 12px; margin: 10px 0; font-variant-numeric: tabular-nums; }}
.track {{ position: relative; height: 20px; background: #edf2f8; border-radius: 4px; }}
.bar {{ position: absolute; top: 0; height: 100%; border-radius: 4px; background: var(--primary); }}
.bar.alert {{ background: var(--danger); }}
.value {{ text-align: right; font-size: 13px; font-weight: 650; }}
.value.alert, .alert-card .card-value {{ color: var(--danger); }}
.axis {{ display: grid; grid-template-columns: 62px minmax(0, 1fr) 118px; gap: 12px;
         color: var(--muted); font-size: 12px; }}
.axis-labels {{ display: flex; justify-content: space-between; }}
table {{ width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }}
th, td {{ padding: 12px 10px; text-align: left; border-bottom: 1px solid var(--line); }}
th {{ color: var(--muted); background: #f5f8fc; font-size: 13px; }}
tbody tr:last-child td {{ border-bottom: 0; }}
.status {{ padding: 4px 10px; border-radius: 20px; font-size: 13px; font-weight: 650;
           background: #e9f1ff; color: #1d4ed8; white-space: nowrap; }}
.status.alert {{ background: #fee2e2; color: #b91c1c; }}
.empty {{ color: var(--muted); }}
@media (max-width: 740px) {{ .cards {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
@media (max-width: 420px) {{
    .card, .panel {{ padding: 13px; }}
    .chart-row, .axis {{ grid-template-columns: 46px minmax(0, 1fr) 85px; gap: 6px; }}
    .value {{ font-size: 11px; }}
    .time {{ font-size: 13px; }}
}}
</style>
</head>
<body>
<header><div class="header-inner">
<h1>우리 공장 온도 관제판</h1>
<p>온도 관측 기록 · 경보 기준 {THRESHOLD}°C 초과</p>
</div></header>
<main>
<section class="cards" aria-label="온도 요약">
<div class="card"><span class="card-label">기록 수</span><strong class="card-value">{count}개</strong></div>
<div class="card"><span class="card-label">평균 온도</span><strong class="card-value">{average_text}</strong></div>
<div class="card"><span class="card-label">최고 온도</span><strong class="card-value">{highest_text}</strong><small>{highest_time}</small></div>
<div class="card alert-card"><span class="card-label">경보 수</span><strong class="card-value">{over_count}회</strong></div>
</section>
<section class="panel">
<h2>시간별 온도</h2>
<p class="legend"><span><i class="dot"></i>정상</span><span><i class="dot alert"></i>{THRESHOLD}°C 초과</span></p>
<div class="axis"><span></span><span class="axis-labels"><span>{scale_min}°C</span><span>{scale_max}°C</span></span></div>
{chart_html}
</section>
<section class="panel">
<h2>전체 기록</h2>
<table>
<thead><tr><th scope="col">시간</th><th scope="col">온도</th><th scope="col">상태</th></tr></thead>
<tbody>{table_html}</tbody>
</table>
</section>
</main>
</body>
</html>
"""
REPORT_PATH.write_text(report_html, encoding="utf-8")
