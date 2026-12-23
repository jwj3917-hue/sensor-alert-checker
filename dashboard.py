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
