# =====================================================================
#  03단원 NumPy 센서데이터와 이상탐지 5문제 -- 정답
# =====================================================================
#  문제마다 「# [3-N]」 머리줄 아래가 그 문제의 정답입니다.
#  변수 이름은 한 예입니다. 출력이 칸과 같으면 이름은 달라도 됩니다.
#  3-1·3-3·3-4 의 loadtxt 줄은 문제 파일에 이미 써 둔 줄입니다.
# =====================================================================

import os
import numpy as np

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data"))
# 위 줄은 문제 파일과 같습니다. 저장소 맨 위 data 폴더를 작업 폴더로 잡아 줍니다.


# [3-1] (1/5) 흩어진 센서 넷을 한 표로
ct = np.loadtxt("11_diecasting_series.csv", delimiter=",", skiprows=1, usecols=1, encoding="utf-8-sig")
cyl = np.loadtxt("11_diecasting_series.csv", delimiter=",", skiprows=1, usecols=2, encoding="utf-8-sig")
inj = np.loadtxt("11_diecasting_series.csv", delimiter=",", skiprows=1, usecols=3, encoding="utf-8-sig")
clamp = np.loadtxt("11_diecasting_series.csv", delimiter=",", skiprows=1, usecols=4, encoding="utf-8-sig")
sensors = np.column_stack([ct, cyl, inj, clamp])
print("column_stack:", sensors.shape)
print("vstack:", np.vstack([ct, cyl, inj, clamp]).shape)
print("hstack:", np.hstack([ct, cyl, inj, clamp]).shape)
print("센서별 최대:", sensors.max(axis=0))
print()


# [3-2] (2/5) 빈 칸 있는 냉각기 파일
cool = np.genfromtxt("11_hydraulic_cooler.csv", delimiter=",", skip_header=1, encoding="utf-8-sig")
vib = cool[:, 2]
print("모양:", cool.shape)
print("열별 nan:", np.isnan(cool).sum(axis=0))
print("그냥 평균:", vib.mean())
print(f"nanmean: {np.nanmean(vib):.4f}")
print()


# [3-3] (3/5) 3시그마가 놓친 사이클타임
tick = np.loadtxt("11_diecasting_series.csv", delimiter=",", skiprows=1, usecols=0, encoding="utf-8-sig")
ct = np.loadtxt("11_diecasting_series.csv", delimiter=",", skiprows=1, usecols=1, encoding="utf-8-sig")
z0 = np.abs(ct - ct.mean()) / ct.std()
print(f"1차 표준편차 {ct.std():.2f} / |Z|>3 : {(z0 > 3).sum()}개 {tick[z0 > 3].astype(int)}")
keep = z0 <= 3
mean1 = ct[keep].mean()
sd1 = ct[keep].std()
z1 = np.abs(ct - mean1) / sd1
print(f"2차 표준편차 {sd1:.2f} / |Z|>3 : {(z1 > 3).sum()}개 {tick[z1 > 3].astype(int)}")
print()


# [3-4] (4/5) 사분위수로 한 번에 찾기
tick = np.loadtxt("11_diecasting_series.csv", delimiter=",", skiprows=1, usecols=0, encoding="utf-8-sig")
ct = np.loadtxt("11_diecasting_series.csv", delimiter=",", skiprows=1, usecols=1, encoding="utf-8-sig")
q1, q3 = np.percentile(ct, [25, 75])
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
print(f"정상 범위 {low:.2f} ~ {high:.2f}")
far = (ct < low) | (ct > high)
print(f"범위 밖: {far.sum()}개 {tick[far].astype(int)}")
print()


# [3-5] (5/5) 냉각기 고장 시점 찾기 -- 종합
cool = np.genfromtxt("11_hydraulic_cooler.csv", delimiter=",", skip_header=1, encoding="utf-8-sig")
cycle = cool[:, 0]
status = cool[:, 5]
three = np.column_stack([cool[:, 1], cool[:, 3], cool[:, 4]])
zthree = np.abs(three - three.mean(axis=0)) / three.std(axis=0)
votes = (zthree > 2).sum(axis=1)
print("1개 이상 걸린 시점:", cycle[votes >= 1].astype(int))
print("2개 이상 걸린 시점:", cycle[votes >= 2].astype(int))
print("고장 기록(status 1):", cycle[status == 1].astype(int))
