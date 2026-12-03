# =====================================================================
#  01단원 데이터 분석이란 5문제 -- 정답
# =====================================================================
#  문제마다 「# [1-N]」 머리줄 아래가 그 문제의 정답입니다.
#  변수 이름은 한 예입니다. 출력이 칸과 같으면 이름은 달라도 됩니다.
#  1-2 ~ 1-5 의 파일 읽기 네 줄은 문제 파일에 이미 써 둔 줄입니다.
# =====================================================================

import os
import csv

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data"))
# 위 줄은 문제 파일과 같습니다. 저장소 맨 위 data 폴더를 작업 폴더로 잡아 줍니다.


# [1-1] (1/5) 열처리 기록 파일, 몇 줄 몇 칸인가
with open("17_열처리.csv", encoding="utf-8-sig") as f:
    r = csv.reader(f)
    header = next(r)
    rows = list(r)
print("열 이름:", header)
print("데이터 줄 수:", len(rows), "/ 칸 수:", len(header))
print("첫 줄:", rows[0])
print()


# [1-2] (2/5) 온도 44개, 평균·최고·최저
with open("17_열처리.csv", encoding="utf-8-sig") as f:
    r = csv.reader(f)
    header = next(r)
    rows = list(r)
temps = [float(row[2]) for row in rows]
avg = sum(temps) / len(temps)
print("온도 개수:", len(temps))
print(f"평균 {avg:.2f} / 최고 {max(temps)} / 최저 {min(temps)}")
print(f"범위 {max(temps) - min(temps):.1f}")
print()


# [1-3] (3/5) 배치별 줄 수 세고 빠진 줄 찾기
with open("17_열처리.csv", encoding="utf-8-sig") as f:
    r = csv.reader(f)
    header = next(r)
    rows = list(r)
counts = {}
for row in rows:
    counts[row[1]] = counts.get(row[1], 0) + 1
for lot, n in counts.items():
    print(f"{lot}: {n}줄")
times = set(row[0] for row in rows)
expect = len(times) * len(counts)
print(f"측정시각 {len(times)}종 x 배치 {len(counts)}종 = {expect}줄 -> 빠진 줄 {expect - len(rows)}개")
print()


# [1-4] (4/5) 배치별 평균과 흔들림 -- 함수로 한 번에
with open("17_열처리.csv", encoding="utf-8-sig") as f:
    r = csv.reader(f)
    header = next(r)
    rows = list(r)


def stat(values):
    m = sum(values) / len(values)
    gaps = [abs(v - m) for v in values]
    s = sum(gaps) / len(gaps)
    return round(m, 2), round(s, 2)


for lot in ("로트A", "로트B", "로트C"):
    lot_temps = [float(row[2]) for row in rows if row[1] == lot]
    m, s = stat(lot_temps)
    print(f"{lot}  {len(lot_temps)}줄  평균 {m}  흔들림 {s}")
print()


# [1-5] (5/5) 라벨 안 보고 수상한 줄 찾기 -- 종합
with open("17_열처리.csv", encoding="utf-8-sig") as f:
    r = csv.reader(f)
    header = next(r)
    rows = list(r)
temps = [float(row[2]) for row in rows]
m, s = stat(temps)
print(f"전체 평균 {m} / 흔들림 {s}")
for k in (2, 3):
    far = [row for row in rows if abs(float(row[2]) - m) > k * s]
    print(f"흔들림 {k}배 초과: {len(far)}건")
for row in far:
    print(f"  {row[1]} {row[0]}  온도 {row[2]}  상태={row[5]}")
