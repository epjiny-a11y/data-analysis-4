# =====================================================================
#  03. NumPy - 센서데이터와 이상 탐지  (교재 11단원)
# =====================================================================
#  한 줄 요약: 센서 파일을 합치고 빈 칸(nan)을 다룬 다음, Z-score·사분위수·차분으로
#    "이상한 시점"을 숫자로 찾아내는 단원이야.
#  기억할 문장 하나: "이상한 값은 자기가 평균과 표준편차를 끌어올려 자기를 숨긴다."
#  왜 배워?: 유압쿨러가 고장 나기 직전엔 오일 온도가 오르고 냉각효율이 뚝 떨어져. 진동도
#    평소의 1.77배로 튀어. 그런데 센서마다 숫자 크기가 다르고 빈 칸도 섞여 있어서 그냥 비교하면
#    진짜 이상을 놓쳐. 그 함정을 피해서 "몇 번 사이클이 수상한가"를 숫자로 정하는 법을 배워.
#  보는 법: 위에서부터 읽으면서 py 03_NumPy_센서데이터와_이상탐지.py 로 돌려 봐.
#    섹션마다 [실제 화면] 이랑 비교해.
#
#  쓰는 데이터 두 개
#    11_diecasting_series.csv : 50행 5열(시점·사이클타임·실린더압력·주조압력·형체력), 빈 칸 없음, 값이 크게 튐
#    11_hydraulic_cooler.csv  : 50행 6열(cycle·oil_temperature·vibration·cooling_efficiency·
#                               cooling_power·status), 빈 칸 6개, status 는 고장이면 1
#    (두 파일 다 단위는 안 적혀 있어.)
#
#  이 파일에서 할 것
#    1) 배열 합치기 - column_stack / vstack / hstack
#    2) genfromtxt 와 nan - 빈 칸 있는 파일 읽기
#    3) nan 함정 둘과 nan 함수 (함정 ①②)
#    4) 자 맞추기 - 정규화와 표준화 (함정 ③)
#    5) Z-score 로 이상 고르기 - 3시그마 규칙
#    6) 이상치가 자기를 숨긴다 (함정 ④, 이 단원의 핵심)
#    7) 이동평균 vs 차분 - 흐름과 급변 (함정 ⑤)
#    8) 센서 판정 모으기 - any / all / 몇 개 이상
#    9) 덤 - 결과 저장(savetxt)과 속도 재기(perf_counter)
#    자주 하는 실수 / 명령어 치트시트 / 연습문제 길잡이 / 한 줄 정리
# =====================================================================

import os
import time  # 9번에서 시간 잴 때

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))   # 이 파일이 있는 폴더
DATA = os.path.join(HERE, "..", "..", "data")         # 저장소 맨 위의 data 폴더
os.chdir(DATA)   # 이제 pd.read_csv("17_열처리.csv") 처럼 파일 이름만 써도 돼

DIE = "11_diecasting_series.csv"
COOL = "11_hydraulic_cooler.csv"
OUT = os.path.join(HERE, "outputs", "결과")   # 9번 저장 위치
os.makedirs(OUT, exist_ok=True)

# 화면에 소수 둘째 자리까지만, 지수 표기(e+03) 없이 보여 줘. 값은 안 바뀌어 (자주 하는 실수 3번 참고).
np.set_printoptions(precision=2, suppress=True)


# =====================================================================
# 1. 배열 합치기 - column_stack / vstack / hstack
# =====================================================================
# 센서를 하나씩 읽으면 변수가 네 개야. 흩어진 걸 하나로 합쳐야 한 줄로 계산돼.
tick = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=0, encoding="utf-8-sig")   # 시점 1~50
ct = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=1, encoding="utf-8-sig")     # 사이클타임
cyl = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=2, encoding="utf-8-sig")    # 실린더압력
inj = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=3, encoding="utf-8-sig")    # 주조압력
clamp = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=4, encoding="utf-8-sig")  # 형체력

sensors = np.column_stack([ct, cyl, inj, clamp])   # 괄호 두 겹: 대괄호 목록 하나를 넘김
print("sensors.shape:", sensors.shape, "<- 줄 = 시점, 칸 = 센서")
print(sensors[:3])
print("열별 평균:", sensors.mean(axis=0))
# [실제 화면]
#    sensors.shape: (50, 4) <- 줄 = 시점, 칸 = 센서
#    [[  20.7  214.  1037.   258. ]
#     [  20.6  214.  1038.   255. ]
#     [  20.9  218.  1053.   259. ]]
#    열별 평균: [201.21 225.78 820.54 302.26]
# [읽는 법] (50, 4) 로 묶이니까 열별 평균이 axis=0 한 줄로 끝나. 6170 같은 튀는 값 때문에 사이클타임 평균이 커.

# 이름이 비슷한데 만드는 모양이 달라.
a = np.array([1.0, 2.0, 3.0])
b = np.array([10.0, 20.0, 30.0])
print("column_stack:", np.column_stack([a, b]).shape, "<- 세로로 세워 칸을 만듦")
print(np.column_stack([a, b]))
print("vstack      :", np.vstack([a, b]).shape, "<- 위아래로 쌓아 줄을 만듦")
print(np.vstack([a, b]))
print("hstack      :", np.hstack([a, b]).shape, "<- 한 줄로 이어 붙임")
print(np.concatenate([a, b]), "<- concatenate 도 1차원끼리는 hstack 이랑 같아")
# [실제 화면]
#    column_stack: (3, 2) <- 세로로 세워 칸을 만듦
#    [[ 1. 10.]
#     [ 2. 20.]
#     [ 3. 30.]]
#    vstack      : (2, 3) <- 위아래로 쌓아 줄을 만듦
#    [[ 1.  2.  3.]
#     [10. 20. 30.]]
#    hstack      : (6,) <- 한 줄로 이어 붙임
#    [ 1.  2.  3. 10. 20. 30.] <- concatenate 도 1차원끼리는 hstack 이랑 같아

stacked = np.vstack([ct, cyl, inj, clamp])
print("vstack:", stacked.shape, "/ .T 하면:", stacked.T.shape)
print("vstack.T == column_stack:", np.array_equal(stacked.T, sensors))
# [실제 화면]
#    vstack: (4, 50) / .T 하면: (50, 4)
#    vstack.T == column_stack: True
# [읽는 법] 센서를 vstack 하면 센서가 '줄' 이 돼서 (4, 50). .T(전치, 줄과 칸 바꾸기)로 돌리면 같아져.

# 길이가 다르면(50과 49) column_stack·vstack 은 멈추는데, hstack 은 오류 없이 붙여 버려.
short = cyl[:49]
try:
    np.column_stack([ct, short])
except ValueError as e:
    print("column_stack:", type(e).__name__, "-", e)
try:
    np.vstack([ct, short])
except ValueError as e:
    print("vstack      :", type(e).__name__, "-", e)
print("hstack      :", np.hstack([ct, short]).shape, "<- 오류 안 남. 그래서 더 위험해")
# [실제 화면]
#    column_stack: ValueError - all the input array dimensions except for the concatenation axis must match exactly, but along dimension 0, the array at index 0 has size 50 and the array at index 1 has size 49
#    vstack      : ValueError - all the input array dimensions except for the concatenation axis must match exactly, but along dimension 1, the array at index 0 has size 50 and the array at index 1 has size 49
#    hstack      : (99,) <- 오류 안 남. 그래서 더 위험해


# =====================================================================
# 2. genfromtxt 와 nan - 빈 칸 있는 파일 읽기
# =====================================================================
# 빈 칸이 있으면 loadtxt 는 멈추고, genfromtxt 는 그 자리에 nan("값 모름")을 넣고 끝까지 읽어.
# 첫 줄 건너뛰는 손잡이 이름이 달라: loadtxt 는 skiprows, genfromtxt 는 skip_header.
try:
    np.loadtxt(COOL, delimiter=",", skiprows=1, encoding="utf-8-sig")
except ValueError as e:
    print("loadtxt:", type(e).__name__, "-", e)
cool = np.genfromtxt(COOL, delimiter=",", skip_header=1, encoding="utf-8-sig")
print("genfromtxt shape:", cool.shape)
print("nan 총 개수 :", np.isnan(cool).sum())
print("열별 nan    :", np.isnan(cool).sum(axis=0))
cycle, oil, vib, eff, power, status = (cool[:, i] for i in range(6))
print("vibration 앞 8개:", vib[:8])
# [실제 화면]
#    loadtxt: ValueError - could not convert string '' to float64 at row 5, column 3.
#    genfromtxt shape: (50, 6)
#    nan 총 개수 : 6
#    열별 nan    : [0 0 6 0 0 0]
#    vibration 앞 8개: [0.52 0.52 0.56 0.52 0.51  nan 0.51 0.52]
# [읽는 법] nan 6개가 전부 2번 열(vibration)에 있어. 다른 열은 깨끗해.


# =====================================================================
# 3. nan 함정 둘과 nan 함수 (함정 ①②)
# =====================================================================
# 함정 ① nan 이 하나라도 섞이면 mean·max·sum·std 가 전부 nan. 오류는 안 나.
print("vib.mean():", vib.mean(), "/ max:", vib.max(), "/ sum:", vib.sum(), "/ std:", vib.std())
# 함정 ② np.nan == np.nan 이 False 라서 == 로는 nan 을 못 찾아. np.isnan 으로 찾아.
print("(vib == np.nan).sum():", (vib == np.nan).sum())
print("np.nan == np.nan     :", np.nan == np.nan)
print("np.isnan(vib).sum()  :", np.isnan(vib).sum())
print("빈 칸 난 시점        :", cycle[np.isnan(vib)].astype(int))
# [실제 화면]
#    vib.mean(): nan / max: nan / sum: nan / std: nan
#    (vib == np.nan).sum(): 0
#    np.nan == np.nan     : False
#    np.isnan(vib).sum()  : 6
#    빈 칸 난 시점        : [ 6 13 20 27 34 41]

# nan 빼고 계산하는 함수들. 단, "몇 개로 나눴는지" 알고 써.
print("np.nanmean(vib): %.4f" % np.nanmean(vib))
print("np.nanstd(vib) : %.4f" % np.nanstd(vib))
print("np.nansum(vib) : %.3f" % np.nansum(vib))
print("np.nanmin / nanmax: %.2f / %.2f" % (np.nanmin(vib), np.nanmax(vib)))
alive = (~np.isnan(vib)).sum()        # ~ = 뒤집기. nan 아닌 것의 개수
print("성한 값", alive, "개 / 전체", vib.size)
print("nansum / 44: %.4f   nansum / 50: %.4f" % (np.nansum(vib) / alive, np.nansum(vib) / 50))
# [실제 화면]
#    np.nanmean(vib): 0.5660
#    np.nanstd(vib) : 0.1173
#    np.nansum(vib) : 24.904
#    np.nanmin / nanmax: 0.50 / 0.96
#    성한 값 44 개 / 전체 50
#    nansum / 44: 0.5660   nansum / 50: 0.4981
# [읽는 법] nanmean 0.5660 은 성한 값 44개로 나눈 평균이야. 50으로 나누면 0.4981 로 달라져.

# nan 은 조건 비교에서도 조용히 빠져.
print("(vib < 0.6).sum() =", (vib < 0.6).sum(), "/ (vib >= 0.6).sum() =", (vib >= 0.6).sum(),
      "/ 합", (vib < 0.6).sum() + (vib >= 0.6).sum())
# [실제 화면]
#    (vib < 0.6).sum() = 40 / (vib >= 0.6).sum() = 4 / 합 44
# [읽는 법] 40 + 4 = 44. 50 이 아니야. 조건으로 셀 땐 합이 전체와 맞는지 검산해.


# =====================================================================
# 4. 자 맞추기 - 정규화와 표준화 (함정 ③)
# =====================================================================
# "평균에서 2 이상 떨어지면 이상" 을 모든 센서에 똑같이 쓰면?
labels = ["oil_temperature", "vibration", "cooling_efficiency", "cooling_power"]
cols = [oil, vib, eff, power]
for i in range(4):
    far = (np.abs(cols[i] - np.nanmean(cols[i])) > 2).sum()
    print("%-19s 범위 %7.2f ~ %7.2f / 2 이상 떨어진 값 %2d 개"
          % (labels[i], np.nanmin(cols[i]), np.nanmax(cols[i]), far))
print("status 1 인 시점:", cycle[status == 1].astype(int))
print("그때 진동은 평소(앞 45개)의 %.2f 배" % (vib[status == 1].mean() / np.nanmean(vib[:45])))
# [실제 화면]
#    oil_temperature     범위   35.30 ~   57.90 / 2 이상 떨어진 값 21 개
#    vibration           범위    0.50 ~    0.96 / 2 이상 떨어진 값  0 개
#    cooling_efficiency  범위   19.00 ~   47.77 / 2 이상 떨어진 값 36 개
#    cooling_power       범위   54.40 ~   61.73 / 2 이상 떨어진 값 11 개
#    status 1 인 시점: [47 48 49 50]
#    그때 진동은 평소(앞 45개)의 1.77 배
# [읽는 법] 냉각효율은 36개 걸리고 진동은 0개. 진동 값이 1도 안 돼서 2 를 넘을 수가 없어.
#   그런데 고장 땐 진동이 1.77배로 튀었어. 자(눈금)가 달라서 놓친 거야. 그래서 자를 통일해.
#   "%-19s" = 글자 19칸 왼쪽 정렬, "%7.2f" = 7칸 소수 둘째 자리 (% 서식, f-string 의 옛날 버전).

# 정규화: (값 - 최소) / (최대 - 최소) -> 0~1
scaled = (oil - oil.min()) / (oil.max() - oil.min())
print("정규화 앞 5개:", scaled[:5], "/ 뒤 4개:", scaled[-4:])
print("0.05 아래로 뭉친 개수:", (scaled[:45] < 0.05).sum(), "/ 앞 45개")
newval = 62.0                          # 새 측정값이 지금까지 최대보다 크면
over = (newval - oil.min()) / (oil.max() - oil.min())
print("새 값 62.0 정규화: %.4f / np.clip 으로 묶으면: %.4f" % (over, np.clip(over, 0, 1)))
# [실제 화면]
#    정규화 앞 5개: [0. 0. 0. 0. 0.] / 뒤 4개: [1. 1. 1. 1.]
#    0.05 아래로 뭉친 개수: 45 / 앞 45개
#    새 값 62.0 정규화: 1.1814 / np.clip 으로 묶으면: 1.0000
# [읽는 법] 앞 5개가 0. 으로 보이는 건 precision=2 때문이야(실제는 0.0044 같은 값, 실수 3번).
#   약점 둘. ① 튀는 값이 자를 늘려서 평소 값 45개가 다 0 근처에 몰려.
#   ② 새 값은 1.1814 로 1 을 넘어. clip 으로 1.0 에 묶을 순 있지만 얼마나 넘었는지는 사라져.

# 표준화: (값 - 평균) / 표준편차 -> 평균 0, 표준편차 1. 결과가 Z-score.
zoil = (oil - oil.mean()) / oil.std()
zvib = (vib - np.nanmean(vib)) / np.nanstd(vib)   # 진동은 nan 있어서 nan 함수
print("표준화한 oil 평균 %.4f / 표준편차 %.4f" % (zoil.mean(), zoil.std()))
print("시점 47~50 oil:", zoil[-4:])
print("시점 47~50 vib:", zvib[-4:])
# [실제 화면]
#    표준화한 oil 평균 -0.0000 / 표준편차 1.0000
#    시점 47~50 oil: [3.37 3.37 3.37 3.39]
#    시점 47~50 vib: [2.93 3.1  3.19 3.36]
# [읽는 법] 0개였던 진동이 3 근처로 보이기 시작해. 자를 맞추니 센서끼리 같은 기준으로 비교돼.


# =====================================================================
# 5. Z-score 로 이상 고르기 - 3시그마 규칙
# =====================================================================
# Z-score = 평균에서 표준편차 몇 개만큼 떨어졌나. 시그마(σ) = 표준편차.
# 3시그마 규칙 = "|Z| 가 3 을 넘으면 이상". 임계값(정상/이상을 가르는 숫자)은 사람이 정해.
zabs = np.abs(zoil)                    # 위로 튄 것·아래로 튄 것 같이 보려고 절댓값
print("3시그마 밖:", (zabs > 3).sum(), cycle[zabs > 3].astype(int))
print("|Z| 최댓값 %.4f / 그 자리 %d / 그 시점 %d" % (zabs.max(), zabs.argmax(), cycle[zabs.argmax()]))
print("|Z| 최솟값 자리:", zabs.argmin())
zvabs = np.abs(zvib)
print("진동 3시그마 밖:", (zvabs > 3).sum(), cycle[zvabs > 3].astype(int))
print("nan 자리의 |Z|:", zvabs[np.isnan(vib)][:3], "/ > 3 인가:", (zvabs[np.isnan(vib)] > 3)[:3])
# [실제 화면]
#    3시그마 밖: 4 [47 48 49 50]
#    |Z| 최댓값 3.3893 / 그 자리 49 / 그 시점 50
#    |Z| 최솟값 자리: 45
#    진동 3시그마 밖: 3 [48 49 50]
#    nan 자리의 |Z|: [nan nan nan] / > 3 인가: [False False False]
# [읽는 법] argmax 는 가장 큰 값의 '자리'(번호), max 는 값. 자리 49 = 시점 50.
#   nan 자리는 > 3 비교에서 False 로 빠지는데, "이상 아님" 이 아니라 "판정 못 함" 이야.


# =====================================================================
# 6. 이상치가 자기를 숨긴다 (함정 ④, 이 단원의 핵심)
# =====================================================================
# 이상치(다른 값들에서 멀리 떨어진 값). 사이클타임을 눈으로 보면 4개(시점 43·46·48·50)가 수상해.
print("41~50번:", ct[40:])
mean0, sd0 = ct.mean(), ct.std()
z0 = np.abs(ct - mean0) / sd0
print("평균 %.2f / 표준편차 %.2f / 중앙값 %.2f" % (mean0, sd0, np.median(ct)))
print("3시그마 밖:", (z0 > 3).sum(), tick[z0 > 3].astype(int))
print("2시그마 밖:", (z0 > 2).sum(), tick[z0 > 2].astype(int))
# [실제 화면]
#    41~50번: [  36.    36.2  652.3   21.3   21.6   91.2   38.1 1885.3   36.1 6170. ]
#    평균 201.21 / 표준편차 895.21 / 중앙값 22.60
#    3시그마 밖: 1 [50]
#    2시그마 밖: 1 [50]
# [읽는 법] 3시그마로 1개(50)만, 2 로 낮춰도 1개. 6170 하나가 표준편차를 895.21 까지 끌어올려
#   문턱을 높였거든. 범인은 임계값이 아니라 표준편차야. 평균과 중앙값 차이도 그 신호.

keep = z0 <= 3                         # 1차에서 안 걸린 것만
mean1, sd1 = ct[keep].mean(), ct[keep].std()
z1 = np.abs(ct - mean1) / sd1          # 다시 잼 (비교 대상은 ct 전체)
print("2차: 남은 %d개 / 표준편차 %.2f -> 3시그마 밖 %d개 %s"
      % (keep.sum(), sd1, (z1 > 3).sum(), tick[z1 > 3].astype(int)))
# [실제 화면]
#    2차: 남은 49개 / 표준편차 275.40 -> 3시그마 밖 2개 [48 50]

# 걸린 걸 빼고 다시 재기를 결과가 안 바뀔 때까지 반복.
mask = np.ones(ct.size, dtype=bool)    # 처음엔 50개 전부 "성한 값"
for turn in range(1, 6):
    m, s = ct[mask].mean(), ct[mask].std()
    far = np.abs(ct - m) / s > 3
    print("%d차: 성한 값 %2d개 / 표준편차 %8.2f -> 3시그마 밖 %d개 %s"
          % (turn, mask.sum(), s, far.sum(), tick[far].astype(int)))
    if np.array_equal(~far, mask):
        print("%d차에서 안 바뀜. 멈춤" % turn)
        break
    mask = ~far
# [실제 화면]
#    1차: 성한 값 50개 / 표준편차   895.21 -> 3시그마 밖 1개 [50]
#    2차: 성한 값 49개 / 표준편차   275.40 -> 3시그마 밖 2개 [48 50]
#    3차: 성한 값 48개 / 표준편차    89.80 -> 3시그마 밖 3개 [43 48 50]
#    4차: 성한 값 47개 / 표준편차    11.67 -> 3시그마 밖 4개 [43 46 48 50]
#    5차: 성한 값 46개 / 표준편차     7.25 -> 3시그마 밖 4개 [43 46 48 50]
#    5차에서 안 바뀜. 멈춤
# [읽는 법] 표준편차 895.21 -> 275.40 -> 89.80 -> 11.67 -> 7.25 로 줄고, 찾은 개수는 1 -> 2 -> 3 -> 4.

# 평균을 안 쓰는 자, 사분위수(줄 세워 25%·75% 자리 값). IQR(3사분위 - 1사분위, 가운데 절반의 폭)의
# 1.5배 바깥을 이상으로 봐. 반복 없이 한 번에 찾아.
q1, q3 = np.percentile(ct, [25, 75])
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
far_iqr = (ct < low) | (ct > high)
print("Q1 %.2f / Q3 %.2f / IQR %.2f / 경계 %.2f ~ %.2f" % (q1, q3, iqr, low, high))
print("바깥:", far_iqr.sum(), "개", tick[far_iqr].astype(int))
print("반복해서 찾은 답과 같나:", np.array_equal(far_iqr, far))
# [실제 화면]
#    Q1 20.90 / Q3 36.00 / IQR 15.10 / 경계 -1.75 ~ 58.65
#    바깥: 4 개 [43 46 48 50]
#    반복해서 찾은 답과 같나: True
# [읽는 법] 다른 방법으로 같은 답이 나오면 믿을 만해.


# =====================================================================
# 7. 이동평균 vs 차분 - 흐름과 급변 (함정 ⑤)
# =====================================================================
# 이동평균: 몇 개씩 묶어 평균 내며 한 칸씩 옮기는 것. 흐름은 보이는데 급변이 뭉개져.
ma = np.convolve(oil, np.ones(5) / 5, mode="valid")   # 5개씩. 개수가 n - k + 1 로 줄어
zma = np.abs(ma - ma.mean()) / ma.std()
print("개수 %d -> %d" % (oil.size, ma.size))
print("원본 뒤 6개    :", oil[-6:])
print("이동평균 뒤 6개:", ma[-6:])
print("3시그마 밖: 원본", (zabs > 3).sum(), "개 / 이동평균", (zma > 3).sum(), "개")
# [실제 화면]
#    개수 50 -> 46
#    원본 뒤 6개    : [36.4 38.9 57.8 57.8 57.8 57.9]
#    이동평균 뒤 6개: [36.34 36.86 41.16 45.44 49.74 54.04]
#    3시그마 밖: 원본 4 개 / 이동평균 2 개
# [읽는 법] 4개가 2개로 줄고, 50개가 46개가 돼서 시점이 어긋나(ma[0] 은 시점 1~5 의 평균 = 시점 3 자리).
#   이동평균은 흐름 볼 때만.

# 차분: 바로 앞 값과의 차이. 급변한 순간을 바로 잡아. 개수가 하나 줄어.
gap = np.diff(oil)
print("개수 %d -> %d" % (oil.size, gap.size))
print("가장 크게 오른 곳: %.1f (시점 %d -> %d)" % (gap.max(), cycle[gap.argmax()], cycle[gap.argmax() + 1]))
gap_eff = np.diff(eff)
print("냉각효율 가장 크게 내린 곳: %.2f (시점 %d -> %d)"
      % (gap_eff.min(), cycle[gap_eff.argmin()], cycle[gap_eff.argmin() + 1]))
# [실제 화면]
#    개수 50 -> 49
#    가장 크게 오른 곳: 18.9 (시점 46 -> 47)
#    냉각효율 가장 크게 내린 곳: -28.57 (시점 46 -> 47)
# [읽는 법] 같은 순간(46 -> 47) oil 은 18.9 오르고 냉각효율은 28.57 떨어졌어.
#   차분은 고장이 "시작된 순간", Z-score 는 고장이 "이어지는 구간" 을 보여줘서 같이 써.

# 검산: 차분을 누적합(cumsum)으로 다시 더하면 원본이 돼야 해.
back = oil[0] + np.concatenate([[0.0], np.cumsum(gap)])
print("되돌린 앞 5개:", back[:5], "/ 원본:", oil[:5])
print("== 로 전부 같나:", (back == oil).all(), "/ np.allclose:", np.allclose(back, oil))
# nan 이 있으면 차분에서 번져.
print("진동 nan %d개 -> 차분 nan %d개" % (np.isnan(vib).sum(), np.isnan(np.diff(vib)).sum()))
# [실제 화면]
#    되돌린 앞 5개: [35.3 35.4 35.4 35.4 35.3] / 원본: [35.3 35.4 35.4 35.4 35.3]
#    == 로 전부 같나: True / np.allclose: True
#    진동 nan 6개 -> 차분 nan 12개
# [읽는 법] 이번엔 == 도 True 지만, 소수 계산은 끝자리 오차가 날 수 있어서 비교는 allclose 가 안전해.
#   결측 하나가 차분 두 개를 망쳐(6 -> 12). 결측부터 처리하고 차분·이동평균을 해.


# =====================================================================
# 8. 센서 판정 모으기 - any / all / 몇 개 이상
# =====================================================================
# 센서별로 이상 여부(True/False) 표를 만들고, 시점별로 몇 개 걸렸는지 세.
three = np.column_stack([oil, eff, power])
zthree = np.abs((three - three.mean(axis=0)) / three.std(axis=0))   # 브로드캐스팅으로 열별 표준화
hits = zthree > 2            # (50, 3) True/False 표
votes = hits.sum(axis=1)     # 시점별로 걸린 센서 수
print("hits.shape:", hits.shape, "/ 센서별 걸린 수:", hits.sum(axis=0))
print("cooling_power 가 걸린 시점:", cycle[hits[:, 2]].astype(int))
print("any (하나라도):", hits.any(axis=1).sum(), "개", cycle[hits.any(axis=1)].astype(int))
print("all (전부)    :", hits.all(axis=1).sum(), "개")
print("두 개 이상    :", (votes >= 2).sum(), "개", cycle[votes >= 2].astype(int))
print("status 1 과 같나:", np.array_equal(cycle[status == 1], cycle[votes >= 2]))
# [실제 화면]
#    hits.shape: (50, 3) / 센서별 걸린 수: [4 4 3]
#    cooling_power 가 걸린 시점: [15 30 36]
#    any (하나라도): 7 개 [15 30 36 47 48 49 50]
#    all (전부)    : 0 개
#    두 개 이상    : 4 개 [47 48 49 50]
#    status 1 과 같나: True
# [읽는 법] "하나라도" 면 7개인데 cooling_power 가 엉뚱한 15·30·36 을 가리켜. 거짓 경보(이상 아닌데 알림)야.
#   "두 개 이상" 으로 하면 걸러지고 status 와 똑같아. 단, 이건 고장 난 뒤에 찾은 탐지지 미리 맞히는 예측은 아니야.


# =====================================================================
# 9. 덤 - 결과 저장(savetxt)과 속도 재기(perf_counter)
# =====================================================================
# 배열을 CSV 로 저장. comments="" 를 빼면 열 이름 앞에 "# " 이 붙어.
report = np.column_stack([cycle, votes])
path = os.path.join(OUT, "03_votes.csv")
np.savetxt(path, report, delimiter=",", header="cycle,votes", comments="", fmt="%.3f", encoding="utf-8-sig")
with open(path, encoding="utf-8-sig") as f:
    print([next(f).strip() for _ in range(3)])
# [실제 화면]
#    ['cycle,votes', '1.000,0.000', '2.000,0.000']

# 02 에서 "배열이 빠르다" 고 했지? 시간을 재 보자. perf_counter 전후 차이가 걸린 시간.
big = np.arange(1000000, dtype=float)
t0 = time.perf_counter()
total_loop = 0.0
for v in big:                # for 로 하나씩
    total_loop += v * 2
t1 = time.perf_counter()
total_np = (big * 2).sum()   # 묶음에 한 번
t2 = time.perf_counter()
print("결과 같나:", total_loop == total_np, "/ NumPy 가 더 빠른가:", (t2 - t1) < (t1 - t0))
# 초 단위 숫자는 돌릴 때마다·기계마다 달라서 화면에 안 박았어. 직접 찍어 봐:
# print("for %.4f초 / NumPy %.4f초" % (t1 - t0, t2 - t1))
# [실제 화면]
#    결과 같나: True / NumPy 가 더 빠른가: True


# =====================================================================
# 자주 하는 실수
# =====================================================================
# 1) nan 섞인 채로 평균
# vib.mean()            <- nan. 오류가 없어서 그냥 지나가
print("1)", np.nanmean(vib).round(4), "<- isnan 으로 찾고 nanmean 으로")
# 2) nan 을 == 로 찾기
# (vib == np.nan).sum() <- 0
print("2)", np.isnan(vib).sum(), "<- 조건으로 셀 땐 합이 50 인지 검산")
# 3) 화면에 0 이라서 값도 0 인 줄 알기 - precision=2 때문에 0.0044 가 0. 으로 보여
print("3)", scaled[:3], "/ %.4f %.4f %.4f" % tuple(scaled[:3]))
# 4) 3시그마 0개 = 이상 없음? -> 0개가 나오면 자를 의심해. 평균 vs 중앙값, 눈으로 보기,
#    빼고 다시 재기, 사분위수까지 해 봐. (실린더압력이 그래: 3시그마 0개인데 빼고 다시 재면 5개.
#    연습문제 ② 에서 직접 확인)
# 5) 이동평균으로 이상 탐지 -> 4개가 2개로 줄고 시점이 2칸씩 어긋나 (7번). 이상 탐지는 원본이나 차분으로.
# [실제 화면]
#    1) 0.566 <- isnan 으로 찾고 nanmean 으로
#    2) 6 <- 조건으로 셀 땐 합이 50 인지 검산
#    3) [0. 0. 0.] / 0.0000 0.0044 0.0044
# [읽는 법] 3) 화면엔 0. 으로 보여도 %.4f 로 찍으면 0.0044 야. 의심되면 자릿수 늘려 다시 찍어.


# =====================================================================
# 명령어 치트시트
# =====================================================================
#  np.column_stack([a, b])          1차원 배열들을 칸으로 세워 합치기 (센서 합칠 때)
#  np.vstack([a, b])                위아래로 쌓기 (센서가 줄이 됨)
#  np.hstack([a, b])                한 줄로 이어 붙이기 (길이 달라도 오류 안 남)
#  arr.T                            줄과 칸 바꾸기(전치) (4, 50) -> (50, 4)
#  np.genfromtxt(..., skip_header=1)  빈 칸을 nan 으로 읽기 (skiprows 아님)
#  np.nan                           "값 모름" 표시 (소수 배열에만 들어감)
#  np.isnan(arr)                    nan 인지 값마다 묻기 (== np.nan 은 안 돼)
#  ~조건                            참/거짓 뒤집기 (배열엔 not 말고 ~)
#  np.nanmean / nanstd / nansum / nanmin / nanmax   nan 빼고 계산 (몇 개로 나눴는지 확인)
#  np.clip(값, 0, 1)                범위 안으로 잘라 넣기 (얼마나 넘었는지는 사라짐)
#  np.abs(z) > 3                    3시그마 밖 고르기 (위·아래 둘 다)
#  arr.argmax() / arr.argmin()      최대 / 최소의 자리 (같은 값 여럿이면 맨 앞)
#  np.ones(n, dtype=bool)           전부 True 인 표 ("일단 다 성한 값")
#  np.percentile(arr, [25, 75])     25% · 75% 자리 값 (사분위수)
#  np.convolve(arr, np.ones(k)/k, mode="valid")  이동평균 (개수가 n - k + 1)
#  np.diff(arr)                     차분 (개수 하나 줄어)
#  np.cumsum(arr)                   누적합 (차분 되돌리기 검산용)
#  np.concatenate([a, b])           배열 이어 붙이기
#  np.allclose(a, b)                작은 소수 오차는 같다고 보는 비교 (소수엔 == 대신)
#  hits.any(axis=1) / hits.all(axis=1)  줄마다 하나라도 / 전부 True? (중간 기준은 .sum() >= 2)
#  np.set_printoptions(precision=2, suppress=True)  소수 2자리까지만 보기 (0.0044 가 0. 으로 보임)
#  "%9.2f" % 값                     % 서식 9칸 소수 2자리 (%d 정수, %s 글자, %-10s 왼쪽 정렬)
#  np.savetxt(파일, arr, delimiter=",", header=..., comments="", fmt="%.3f", encoding="utf-8-sig")
#                                   배열을 CSV 로 저장 (comments="" 빼면 열 이름 앞에 "# ")
#  time.perf_counter()              정밀한 시간 재기 (전후 차이가 걸린 시간)


# =====================================================================
# 연습문제 길잡이
# =====================================================================
#  실습 ① - 진동과 냉각효율을 묶고 결측 세기
#    ① vibration(2번 열)과 cooling_efficiency(3번 열)를 묶어 shape·ndim -> 1번에서 센서 넷 묶던 함수. 대괄호로 한 번 묶어.
#    ② 열별 결측 개수, 합이 전체 nan 개수와 맞는지 -> isnan 으로 True/False, axis 로 방향. axis 없으면 전체 합.
#    ③ 결측 난 시점(cycle) -> cycle[조건] 불리언 인덱싱. 정수로 보려면 .astype(int).
#    ④ 그냥 mean(axis=0) 과 np.nanmean(axis=0) 비교, np.nanstd 도 -> 이름 앞에 nan 붙은 함수들.
#    ⑤ 진동 결측을 nanmean 으로 채우고 평균·표준편차 변화 -> "조건 맞으면 이 값, 아니면 원래 값" 을
#       해 주는, 괄호 안에 세 개 넣는 함수 (02 단원에서 봤어).
#    맞춰 볼 것: ① (50, 2) / 2, ② [6 0], ③ [ 6 13 20 27 34 41], ⑤ 평균 0.5660 그대로 / 표준편차 0.1101 로 줄어.
#       왜 표준편차만 줄었는지 생각해 봐.
#  실습 ② - 실린더압력에서 이상 시점 찾기
#    ① 평균·표준편차·중앙값 -> 중앙값만 앞에 np.
#    ② |Z| > 3, |Z| > 2 개수와 시점 -> 표준화 식을 절댓값으로 감싸 변수에 담고 두 번 써. 3시그마 0개여도 틀린 게 아니야.
#    ③ 2시그마 밖을 뺀 나머지로 평균·표준편차 다시 -> 6번처럼 True/False 표(<= 2)로 골라.
#    ④ ③ 의 값으로 |Z| > 3 시점 다시 -> 나누는 표준편차만 바뀌고, 비교 대상은 cyl 전체.
#    ⑤ 차분으로 가장 크게 오른 곳·내린 곳, 20 이상 변한 곳 개수 -> np.diff 와 argmax·argmin.
#       시점은 tick[자리] 와 tick[자리 + 1] 두 개.
#    ⑥ 시점·압력·1차 |Z|·재계산 |Z| 를 한 표로 저장 -> column_stack 으로 묶고 np.savetxt 에 header. comments="" 잊지 마.
#    맞춰 볼 것: ② 0개 / 5개, ③ 남은 45개, ④ 5개 [43 45 47 48 50], ⑤ 20 이상 변한 곳 9개.
# 이 단원 문제: 실습\데이터분석_문제\문제\03_NumPy_센서데이터와_이상탐지_문제.py


# =====================================================================
# 한 줄 정리
# =====================================================================
#  - 합치면 shape 부터 확인하고, nan 은 isnan 으로 찾고 nan 함수로 피하되 몇 개로 나눴는지 봐.
#  - 센서끼리 비교하려면 표준화로 자를 맞추고, 튀는 값이 표준편차를 키워 숨는 걸 조심해
#    (빼고 다시 재기, 사분위수로 검산).
#  - 이동평균은 흐름, 차분은 급변. 여러 센서를 "두 개 이상 걸리면" 으로 모으면 거짓 경보가 걸러져.
