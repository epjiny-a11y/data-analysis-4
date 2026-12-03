# =====================================================================
#  11. 종합 실습 - 배운 것으로 끝까지 가 보기  (교재 19단원)
# =====================================================================
#  한 줄 요약: 처음 보는 지저분한 데이터를 정제 → 채점 → 리포트 → 결론까지 혼자 끝내 보고,
#              "데이터로 말할 수 있는 것과 없는 것"의 선을 긋는 단원이야.
#  왜 배워?: 현장 데이터는 센서 이름이 번호뿐이고, 빈 칸이 수백 개고, 같은 줄이 두 번 들어가 있기도 해.
#            질문은 "이 설비, 고장 날까?"인데, 답은 "예/아니오"가 아니라 근거 있는 문장과 한계를 같이 적는 거야.
#            "고장을 예측할 수 있다"고 함부로 쓰면 그 보고서는 거짓이 돼.
#  보는 법: 위에서부터 읽으면서 py 11_종합실습.py 로 돌려 봐. 섹션마다 [실제 화면] 이랑 비교해.
#           그림·결론 CSV 는 outputs\데이터분석_가이드\그림\11_* 로 저장돼. 섞기 계산 때문에 몇 초 걸려.
#  쓰는 데이터
#    1부 19_열처리_공정.csv - 302행 22열, 빈 칸 746개(지저분한 쪽). 판정 -1 = 정상 282줄, 1 = 이상 20줄
#    2부 19_ai4i_샘플.csv  - 800행 8열, 빈 칸 0개(깨끗한 쪽). 고장여부 0 = 752줄, 1 = 48줄
#  이 파일에서 할 것 (괄호는 쓰는 단원)
#    1부 정제   1) 표 열기(04)  2) 시각 같은 글자 열(04·07)  3) 중복 지우기(08)  4) 빈 칸 두 방향(07·09)
#               5) 함정1 통째 dropna(07)  6) 버릴 열·채울 열, 두 길(07)  7) 함정2 두 길이 다른 답(06)
#               8) 이상치 Z·IQR(03·08)  9) 라벨로 채점(05·06·08)  10) 함정3 다중 비교(02·03·06)
#               11) 묶어서 재기(06·09)  12) 실습 ① (길잡이만)
#    2부 채점   13) 두 번째 표(04·06)  14) 함정4 '전부 정상' 94점  15) 함정5 이상치는 고장이 아니다
#               16) 파생 열 겨루기(05·09)  17) 실습 ② (길잡이만)
#    3부 보고   18) 리포트 한 장(10)  19) 말할 수 있는 것 / 없는 것
# =====================================================================

import os

import matplotlib

matplotlib.use("Agg")  # 창 대신 파일로 그리는 모드
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))   # 이 파일이 있는 폴더
DATA = os.path.join(HERE, "..", "..", "data")         # 저장소 맨 위의 data 폴더
os.chdir(DATA)  # 이제 pd.read_csv("19_열처리_공정.csv") 처럼 파일 이름만 써도 돼

OUT = os.path.join(HERE, "outputs", "그림")
os.makedirs(OUT, exist_ok=True)
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

HEAT = "19_열처리_공정.csv"
AI4I = "19_ai4i_샘플.csv"
VERDICT = "판정"  # 1부 정답(라벨) 열
FAILURE = "고장여부"  # 2부 정답(라벨) 열


# #####################################################################
#  1부 - 정제하기
# #####################################################################

# =====================================================================
# 1단계. 처음 보는 표 열기 - shape · columns · dtypes · head
# =====================================================================
# 안 보고 평균부터 내면 글자 열 때문에 에러가 나거나, 에러 없이 틀린 숫자를 받아. 네 가지부터 봐.
heat_raw = pd.read_csv(HEAT, encoding="utf-8-sig")
print("[1] 크기:", heat_raw.shape, "  (행 수, 열 수)")
print("    자료형별 열 개수:", heat_raw.dtypes.astype(str).value_counts().to_dict())
print(heat_raw[["측정시각", "sensor_01", "sensor_09", "sensor_20", VERDICT]].head(3).to_string(index=False))
print("    빈 칸:", int(heat_raw.isna().sum().sum()), "개 / 전체 칸:", heat_raw.shape[0] * heat_raw.shape[1])
print("    판정 값별 줄 수:", heat_raw[VERDICT].value_counts().to_dict())
sensors = [c for c in heat_raw.columns if c.startswith("sensor_")]  # 이름으로 골라내기
print("    센서 열:", len(sensors), "개")
# [실제 화면]
#    [1] 크기: (302, 22)   (행 수, 열 수)
#        자료형별 열 개수: {'float64': 20, 'str': 1, 'int64': 1}
#                측정시각  sensor_01  sensor_09  sensor_20  판정
#    2022-01-05 08:00      42.89     861.92        NaN  -1
#    2022-01-05 08:04     100.00     859.75     860.14  -1
#    2022-01-05 08:08     100.00     853.98     860.10   1
#        빈 칸: 746 개 / 전체 칸: 6644
#        판정 값별 줄 수: {-1: 282, 1: 20}
#        센서 열: 20 개
# [읽는 법] 302행 22열, 빈 칸 746/6644칸. 판정이 0·1 이 아니라 -1·1 이야.
#   1 을 '이상'으로 읽은 건 개수(20줄, 소수)를 보고 한 추론이지 확인된 사실은 아니야.


# =====================================================================
# 2단계. 시각처럼 보이는 글자 열
# =====================================================================
# pd.to_datetime 으로 바꾸려니 에러가 나. 왜 그런지 '시' 부분만 떼어 세 봐.
try:
    pd.to_datetime(heat_raw["측정시각"])
except ValueError as e:
    print("[2] to_datetime -> ValueError:", str(e).split(". You might")[0])
hours = pd.to_numeric(heat_raw["측정시각"].str[11:13])  # 글자마다 11~12번째 두 글자 = '시'
print("    시 값의 범위:", int(hours.min()), "~", int(hours.max()))
print("    24시 이상인 줄:", int((hours >= 24).sum()), "줄")
print("    날짜 종류:", heat_raw["측정시각"].str[:10].nunique(), "가지")
# [실제 화면]
#    [2] to_datetime -> ValueError: time data "2022-01-05 24:00" doesn't match format "%Y-%m-%d %H:%M"
#        시 값의 범위: 8 ~ 27
#        24시 이상인 줄: 60 줄
#        날짜 종류: 1 가지
# [읽는 법] 날짜는 하나뿐인데 시가 27까지 가. 자정을 넘길 때 날짜를 안 바꾸고 시를 계속 올려 적은 기록이야.
#   이 파일은 고치지 않고 줄 번호를 '측정 순서'로 써. 대신 안 고쳤다는 사실을 결론(19단계)에 적어.


# =====================================================================
# 3단계. 완전히 같은 줄 지우기
# =====================================================================
# 중복 = 모든 열 값이 똑같은 줄. keep=False 는 "첫 등장도 같이 보여 줘".
twins = heat_raw[heat_raw.duplicated(keep=False)]
print("[3] 겹친 줄 전부 (원래 번호):", twins.index.tolist())
heat = heat_raw.drop_duplicates().reset_index(drop=True)  # 지우고 번호를 0부터 다시
print("    전:", heat_raw.shape, "-> 후:", heat.shape, "/ 마지막 번호:", heat.index.max())
print("    판정 - 후:", heat[VERDICT].value_counts().to_dict())
# [실제 화면]
#    [3] 겹친 줄 전부 (원래 번호): [10, 20, 300, 301]
#        전: (302, 22) -> 후: (300, 22) / 마지막 번호: 299
#        판정 - 후: {-1: 280, 1: 20}
# [읽는 법] 2줄이 지워져 300줄. reset_index(drop=True) 를 안 하면 번호에 구멍이 남아.
#   순서 원칙: 줄 수를 바꾸는 작업(중복 제거)을 먼저, 칸 값을 바꾸는 작업(채우기)을 나중에.


# =====================================================================
# 4단계. 빈 칸을 두 방향으로 세기
# =====================================================================
# 열별로 세면 "어느 센서를 못 믿나", 행별로 세면 "빈 칸 없는 줄이 몇 줄인가". 두 합이 같은지 검산.
col_na = heat[sensors].isna().sum()  # 열별 - 결과 길이 20
row_na = heat[sensors].isna().sum(axis=1)  # 행별 - 결과 길이 300
print("[4] 열별 합:", int(col_na.sum()), "/ 행별 합:", int(row_na.sum()))
na_table = pd.DataFrame({"빈칸": col_na, "비율%": (heat[sensors].isna().mean() * 100).round(1)})
na_table = na_table[na_table["빈칸"] > 0].sort_values("빈칸", ascending=False)
print("    빈 칸 비율(%):", na_table["비율%"].to_dict())
print("    빈 칸 있는 열:", len(na_table), "개 / 빈 칸 없는 줄:", int((row_na == 0).sum()), "/", len(heat), "줄")

plt.figure(figsize=(9, 5))
plt.barh(na_table.index[::-1], na_table["빈칸"].values[::-1], color="tab:orange")  # 09단원 가로 막대
plt.axvline(len(heat) * 0.2, color="tab:red", linestyle="--", label="20% 선 (60칸)")
plt.title("1부 - 센서별 빈 칸 개수 (300줄 중)")
plt.xlabel("빈 칸 개수(개)")
plt.legend(loc="lower right")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "11_04_빈칸.png"), dpi=100)
plt.close()
# [실제 화면]
#    [4] 열별 합: 741 / 행별 합: 741
#        빈 칸 비율(%): {'sensor_06': 40.0, 'sensor_12': 40.0, 'sensor_18': 40.0, 'sensor_11': 25.3, 'sensor_17': 25.0, 'sensor_05': 25.0, 'sensor_16': 10.3, 'sensor_10': 10.0, 'sensor_04': 10.0, 'sensor_15': 5.0, 'sensor_03': 5.0, 'sensor_09': 5.0, 'sensor_14': 2.3, 'sensor_02': 2.0, 'sensor_08': 1.7, 'sensor_20': 0.3}
#        빈 칸 있는 열: 16 개 / 빈 칸 없는 줄: 10 / 300 줄
# [읽는 법] 두 합이 741 로 같아. 16개 열에 빈 칸, 빈 칸 없는 줄은 10/300줄.
#   센서 세 개씩 같은 비율(40% · 25% · 10% · 5% 근처)로 비어 있어. 묶여서 빈다는 건 원인이 있다는 뜻인데, 아직 가설이야.
#   isna().mean() 은 참거짓의 평균 = 참의 비율이라 빈 칸 비율이 바로 나와.


# =====================================================================
# 5단계. 함정 1 - 통째로 dropna 하면 10줄 남는다
# =====================================================================
# dropna() 는 한 칸만 비어도 그 줄 전체를 버려.
survivors = heat.dropna()
print("[5] heat.dropna() 하면:", heat.dropna().shape[0], "줄 /", round(len(survivors) / len(heat) * 100, 1), "%")
print("    이상 비율 - 원래:", round((heat[VERDICT] == 1).mean() * 100, 1), "% / 남은 10줄:",
      round((survivors[VERDICT] == 1).mean() * 100, 1), "%")
# 중간 길: thresh = "채워진 칸이 t개 이상인 줄만 남기기" (빈 칸 개수가 아니야)
for t in (22, 20, 18):
    kept = heat.dropna(thresh=t)
    print("    thresh =", t, "->", kept.shape[0], "줄 / 이상", int((kept[VERDICT] == 1).sum()), "건")
# [실제 화면]
#    [5] heat.dropna() 하면: 10 줄 / 3.3 %
#        이상 비율 - 원래: 6.7 % / 남은 10줄: 20.0 %
#        thresh = 22 -> 10 줄 / 이상 2 건
#        thresh = 20 -> 158 줄 / 이상 16 건
#        thresh = 18 -> 287 줄 / 이상 20 건
# [읽는 법] 300줄 → 10줄(3.3%). 남은 줄의 이상 비율이 6.7% → 20.0% 로 세 배야.
#   고르는 방식이 결과를 한쪽으로 기울이는 것, 이게 선택 편향이야. thresh 를 낮추면 줄이 살아나.


# =====================================================================
# 6단계. 버릴 열과 채울 열 고르기 - 두 길
# =====================================================================
# 빈 칸 20% 넘는 센서를 버려. 25.3% 와 10.3% 사이에 틈이 있어서 20% 로 잘랐어(사람이 정한 기준).
CUT = 0.20
drop_cols = [c for c in sensors if heat[c].isna().mean() > CUT]
keep_cols = [c for c in sensors if c not in drop_cols]
print("[6] 버릴 센서", len(drop_cols), "개:", drop_cols)
# 길 A: 열 버리고 빈 칸 있는 줄 지움 / 길 B: 모든 빈 칸을 중앙값으로 채움
heat_kept = heat.drop(columns=drop_cols).dropna().copy()  # copy: 따로 떼어 낸 새 표
heat_filled = heat.copy()  # copy 가 없으면 heat_filled 를 고칠 때 heat 까지 바뀔 수 있어
for c in sensors:
    heat_filled[c] = heat_filled[c].fillna(heat_filled[c].median())  # 중앙값은 극단값에 덜 끌려
n_fill = int(heat[sensors].isna().sum().sum())
print("    길 A:", heat_kept.shape, "이상", int((heat_kept[VERDICT] == 1).sum()), "건")
print("    길 B:", heat_filled.shape, "이상", int((heat_filled[VERDICT] == 1).sum()), "건 / 추정값",
      n_fill, "칸 (", round(n_fill / (len(heat) * len(sensors)) * 100, 1), "% )")
# [실제 화면]
#    [6] 버릴 센서 6 개: ['sensor_05', 'sensor_06', 'sensor_11', 'sensor_12', 'sensor_17', 'sensor_18']
#        길 A: (177, 16) 이상 13 건
#        길 B: (300, 22) 이상 20 건 / 추정값 741 칸 ( 12.3 % )
# [읽는 법] 길 A 는 177줄·이상 13건으로 줄었고, 길 B 는 300줄을 지켰지만 741칸(12.3%)이 우리가 넣은 값이야.
#   어느 쪽도 공짜가 아니야. 고른 대가를 숫자로 적어.


# =====================================================================
# 7단계. 함정 2 - 두 길이 다른 답을 준다
# =====================================================================
# 판정과의 상관을 두 길에서 따로 재. corr()[열].drop(열) = 한 열과의 상관만 꺼내고 자기 자신(1.0)은 빼기.
corr_a = heat_kept[keep_cols + [VERDICT]].corr()[VERDICT].drop(VERDICT)
corr_b = heat_filled[keep_cols + [VERDICT]].corr()[VERDICT].drop(VERDICT)
for name, cc in (("길 A", corr_a), ("길 B", corr_b)):
    order = cc.abs().sort_values(ascending=False)
    print("[7]", name, "상위 3:", [(c, round(float(cc[c]), 3)) for c in order.index[:3]])
print("    길 A 1등(idxmax):", corr_a.abs().idxmax())
# [실제 화면]
#    [7] 길 A 상위 3: [('sensor_09', -0.452), ('sensor_01', 0.186), ('sensor_03', -0.158)]
#    [7] 길 B 상위 3: [('sensor_09', -0.33), ('sensor_10', 0.133), ('sensor_03', -0.118)]
#        길 A 1등(idxmax): sensor_09
# [읽는 법] 1등은 둘 다 sensor_09 지만 -0.452 vs -0.33 으로 달라. 2등은 아예 다른 센서야.
#   중앙값으로 많이 채우면 관계가 묽어져(희석). 처리를 바꿔도 안 바뀌는 것만 믿는 게 민감도 분석이야.
#   idxmax 는 가장 큰 값의 '이름'을 돌려줘(값 자체 아님).


# =====================================================================
# 8단계. 이상치 두 방식 - Z-score 와 IQR
# =====================================================================
# Z-score: 평균에서 표준편차 몇 배 떨어졌나 / IQR: Q1·Q3 에서 IQR 1.5배 밖인가. 3배·1.5배 둘 다 사람이 고른 값.
def z_flags(values, limit=3.0):
    z = (values - values.mean()) / values.std()
    return z.abs() > limit


def iqr_flags(values, k=1.5):
    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1
    return (values < q1 - k * iqr) | (values > q3 + k * iqr)


print("[8] 채운 표(길 B)로 센서 20개 - Z:", int(sum(z_flags(heat_filled[c]).sum() for c in sensors)),
      "칸 / IQR:", int(sum(iqr_flags(heat_filled[c]).sum() for c in sensors)), "칸")
# 함정: 채운 표로 IQR 을 재면 안 돼. 중앙값이 한가운데 몰려서 IQR 이 좁아져.
for label, table in (("원본", heat), ("채움", heat_filled)):
    v = table["sensor_06"]
    print("    sensor_06", label, "IQR", round(v.quantile(0.75) - v.quantile(0.25), 3), "-> 이상치", int(iqr_flags(v).sum()), "개")
# sensor_09 하나만 판정으로 채점 (원본 기준)
s09 = heat["sensor_09"]
is_bad = heat[VERDICT] == 1  # 정답
low = s09.quantile(0.25) - 1.5 * (s09.quantile(0.75) - s09.quantile(0.25))
high = s09.quantile(0.75) + 1.5 * (s09.quantile(0.75) - s09.quantile(0.25))
for label, mask in (("IQR 1.5배", iqr_flags(s09)), ("Z 3배", z_flags(s09))):
    hit = int((mask & is_bad).sum())
    print("   ", label.ljust(10), "고른 줄", str(int(mask.sum())).rjust(3), "| 맞춤", str(hit).rjust(2),
          "| 정밀도", str(round(hit / int(mask.sum()) * 100, 1)).rjust(5) + "%",
          " 재현율", str(round(hit / int(is_bad.sum()) * 100, 1)).rjust(5) + "%")
# [실제 화면]
#    [8] 채운 표(길 B)로 센서 20개 - Z: 79 칸 / IQR: 531 칸
#        sensor_06 원본 IQR 3.032 -> 이상치 6 개
#        sensor_06 채움 IQR 0.835 -> 이상치 80 개
#        IQR 1.5배   고른 줄  33 | 맞춤 20 | 정밀도  60.6%  재현율 100.0%
#        Z 3배       고른 줄   4 | 맞춤  4 | 정밀도 100.0%  재현율  20.0%
# [읽는 법] 같은 데이터인데 Z 는 79칸, IQR 은 531칸을 골라. sensor_06 은 채우니까 IQR 이 3.032 → 0.835 로
#   좁아져서 이상치가 6개 → 80개가 됐어. 그래서 이상치는 원본으로 먼저 재고, 채우기는 그다음.
#   sensor_09: IQR 은 넓게 잡아 20건 다(재현율 100%), Z 3배는 좁게 잡아 고른 건 다 맞음(정밀도 100%).
#   ljust·rjust 는 칸 맞춰 왼쪽·오른쪽 정렬하는 화면 정리용이야.


# =====================================================================
# 9단계. 라벨로 채점하기
# =====================================================================
# 채점판 세 칸: 맞춤(골랐고 진짜 이상) · 놓침(안 골랐는데 이상) · 헛맞춤(골랐는데 정상).
# 정밀도 = 고른 것 중 진짜 비율, 재현율 = 진짜 중 잡은 비율. & 그리고 · ~ 뒤집기.
def grade(picked, truth):
    hit = int((picked & truth).sum())
    miss = int((~picked & truth).sum())
    false_alarm = int((picked & ~truth).sum())
    n_picked = int(picked.sum())
    precision = round(hit / n_picked * 100, 1) if n_picked else 0.0  # 0 으로 못 나누니까
    recall = round(hit / int(truth.sum()) * 100, 1)
    return {"고른줄": n_picked, "맞춤": hit, "놓침": miss, "헛맞춤": false_alarm,
            "정밀도%": precision, "재현율%": recall}


score_rows = []
for c in sensors:
    row = {"센서": c}
    row.update(grade(iqr_flags(heat[c]), is_bad))  # dict.update: 사전에 칸 붙이기
    score_rows.append(row)
sensor_score = pd.DataFrame(score_rows).set_index("센서").sort_values("맞춤", ascending=False)
print("[9]")
print(sensor_score.head(3).to_string())
print("    나머지 17개 맞춤 최대:", int(sensor_score["맞춤"].iloc[3:].max()), "건")
print(pd.crosstab(iqr_flags(s09), heat[VERDICT]).to_string())  # 같은 숫자를 crosstab 으로 검산
# [실제 화면]
#    [9]
#               고른줄  맞춤  놓침  헛맞춤  정밀도%   재현율%
#    센서
#    sensor_09   33  20   0   13  60.6  100.0
#    sensor_01   23   3  17   20  13.0   15.0
#    sensor_10    6   3  17    3  50.0   15.0
#        나머지 17개 맞춤 최대: 3 건
#    판정          -1   1
#    sensor_09
#    False      267   0
#    True        13  20
# [읽는 법] sensor_09 만 20건, 나머지는 3건 이하야. crosstab 의 267 · 0 · 13 · 20(합 300)이
#   grade 결과(맞춤 20, 놓침 0, 헛맞춤 13)와 같아. 두 방법이 같아야 계산을 믿을 수 있어.


# =====================================================================
# 10단계. 함정 3 - 스무 개를 훑으면 하나는 우연히 높다
# =====================================================================
# 판정을 200번 섞어(관계를 끊어) "우연만으로 20개 중 1등 상관이 얼마나 나오나"를 재. 이게 기준선이야.
# default_rng(0): 씨앗이 같으면 매번 같은 결과. permutation: 순서 마구 섞기.
# corrwith: 모든 열과 한 열의 상관. 줄 번호(index)가 맞아야 하니까 index=heat.index 를 꼭 달아.
rng = np.random.default_rng(0)
best_by_chance = []
for i in range(200):
    shuffled = pd.Series(rng.permutation(heat[VERDICT].values), index=heat.index)
    best_by_chance.append(float(heat[sensors].corrwith(shuffled).abs().max()))
best_by_chance = np.array(best_by_chance)
real = heat[sensors].corrwith(heat[VERDICT]).abs().sort_values(ascending=False)
real_best = float(real.iloc[0])
print("[10] 실제 1등:", real.index[0], round(real_best, 3), "/ 3등:", real.index[2], round(float(real.iloc[2]), 3))
print("     섞기 200번 - 평균", round(float(best_by_chance.mean()), 3), "/ 최대", round(float(best_by_chance.max()), 3))
print("     1등보다 큰 회차:", int((best_by_chance > real_best).sum()), "/ 3등보다 큰 회차:",
      round(float((best_by_chance > real.iloc[2]).mean()) * 100, 1), "%")
# [실제 화면]
#    [10] 실제 1등: sensor_09 0.329 / 3등: sensor_10 0.133
#         섞기 200번 - 평균 0.134 / 최대 0.254
#         1등보다 큰 회차: 0 / 3등보다 큰 회차: 45.0 %
# [읽는 법] 섞어도 최대 0.254 까지 나와. 1등 sensor_09(0.329)는 200번 중 0번 → 진짜.
#   3등 sensor_10(0.133)은 45.0% 회차에서 우연이 더 컸어 → 우연일 수 있어. 이게 다중 비교 문제야.


# =====================================================================
# 11단계. 묶어서 재기 - 구간별·판정별
# =====================================================================
# pd.cut: 구간 나누기. 구간은 '초과~이하'라서 0번 줄을 넣으려면 -1 부터 시작해.
heat["구간"] = pd.cut(
    heat.index,
    bins=[-1, 74, 149, 224, 299],
    labels=["1~75줄", "76~150줄", "151~225줄", "226~300줄"],
)
by_part = heat.groupby("구간", observed=True).agg(  # observed=True: 빈 구간 빼기
    줄수=(VERDICT, "size"),  # 이름=(열, 함수) 로 이름 붙인 집계
    이상건수=(VERDICT, lambda col: int((col == 1).sum())),
)
by_part["이상비율%"] = (by_part["이상건수"] / by_part["줄수"] * 100).round(1)
print("[11]")
print(by_part.to_string())
g = heat.groupby(VERDICT)["sensor_09"].mean()
print("     sensor_09 판정별 평균 차이 / 표준편차:", round(float(abs(g[1] - g[-1]) / heat["sensor_09"].std()), 3), "배")

plt.figure(figsize=(11, 4.5))  # 09단원 선 그래프 + 점
plt.plot(heat.index, heat["sensor_09"], color="tab:blue", linewidth=0.9, label="sensor_09")
plt.scatter(heat.index[is_bad], heat.loc[is_bad, "sensor_09"], color="tab:red", s=35,
            zorder=3, label="판정 1 (이상 20줄)")  # zorder=3: 점을 선 위에 그려 (안 깔리게)
plt.axhline(low, color="tab:green", linestyle="--", linewidth=1, label="IQR 경계")
plt.axhline(high, color="tab:green", linestyle="--", linewidth=1)
plt.title("측정 순서에 따른 sensor_09 (빈 칸은 선이 끊겨)")
plt.xlabel("측정 순서 (0 ~ 299줄)")
plt.legend(loc="upper left")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "11_11_sensor09.png"), dpi=100)
plt.close()
# [실제 화면]
#    [11]
#              줄수  이상건수  이상비율%
#    구간
#    1~75줄     75     1    1.3
#    76~150줄   75     4    5.3
#    151~225줄  75     8   10.7
#    226~300줄  75     7    9.3
#         sensor_09 판정별 평균 차이 / 표준편차: 1.286 배
# [읽는 법] 이상 비율이 1.3 → 5.3 → 10.7 → 9.3% 로 늘어 보여. 하지만 전체 20건뿐이라 "경향"이라고 단정하면 안 돼.
#   판정별 평균 차이를 표준편차로 나눠도 1등은 sensor_09(1.286배). 재는 방법을 바꿔도 같으면 믿을 만해.


# =====================================================================
# 12단계. 실습 ① - 1부 정제 결과 저장
# =====================================================================
# 중복 제거 → 열 선별 → 이상치 표시(지우지 않고 세기만) → 결측 대체 순서로 표를 만들고
# CSV 로 저장한 뒤 다시 읽어 검산하는 문제야. 맨 아래 '연습문제 길잡이'를 봐.
# 저장 모양만 미리: df.to_csv(경로, encoding="utf-8-sig", index=False)  (utf-8-sig = 엑셀 한글 깨짐 방지)


# #####################################################################
#  2부 - 채점하기
# #####################################################################

# =====================================================================
# 13단계. 두 번째 표 열기
# =====================================================================
ai4i = pd.read_csv(AI4I, encoding="utf-8-sig")
print("[13] 크기:", ai4i.shape, "/ 빈 칸:", int(ai4i.isna().sum().sum()), "/ 중복:", int(ai4i.duplicated().sum()))
print("     열:", list(ai4i.columns))
print(pd.crosstab(ai4i["제품타입"], ai4i[FAILURE]).to_string())
rate = (ai4i.groupby("제품타입")[FAILURE].mean() * 100).round(1).sort_values(ascending=False)
print("     고장률(%):", rate.to_dict())
# [실제 화면]
#    [13] 크기: (800, 8) / 빈 칸: 0 / 중복: 0
#         열: ['UID', '제품타입', '공기온도_K', '공정온도_K', '회전속도_rpm', '토크_Nm', '공구마모_min', '고장여부']
#    고장여부    0   1
#    제품타입
#    H     149  12
#    L     388  22
#    M     215  14
#         고장률(%): {'H': 7.5, 'M': 6.1, 'L': 5.4}
# [읽는 법] 800줄, 빈 칸 0, 중복 0. 열 이름에 단위까지 붙어 있어(_K, _rpm ...).
#   고장 건수는 L 이 22건으로 제일 많지만, 비율로는 H 7.5% · M 6.1% · L 5.4% 로 순서가 뒤집혀.
#   개수표는 분모가 큰 쪽을 크게 보이게 해.


# =====================================================================
# 14단계. 함정 4 - '전부 정상'이 94점
# =====================================================================
# 고장이 6% 뿐인 불균형(두 부류 개수 차이가 큰 것) 데이터에선 "전부 정상"만 답해도 정확도가 높아.
truth = ai4i[FAILURE] == 1
print("[14] '전부 정상' 정확도:", round(float((~truth).mean()) * 100, 1), "%")
print("     grade:", grade(pd.Series(False, index=ai4i.index), truth))
# [실제 화면]
#    [14] '전부 정상' 정확도: 94.0 %
#         grade: {'고른줄': 0, '맞춤': 0, '놓침': 48, '헛맞춤': 0, '정밀도%': 0.0, '재현율%': 0.0}
# [읽는 법] 94.0점인데 고장은 0건 맞췄어. 그래서 정확도 대신 맞춤·놓침·헛맞춤으로 채점해.


# =====================================================================
# 15단계. 함정 5 - 이상치는 고장이 아니다
# =====================================================================
NUMS = ["공기온도_K", "공정온도_K", "회전속도_rpm", "토크_Nm", "공구마모_min"]
grade_rows = []
for c in NUMS:
    for method, mask in (("Z 3배", z_flags(ai4i[c])), ("IQR 1.5배", iqr_flags(ai4i[c]))):
        row = {"열": c, "방식": method}
        row.update(grade(mask, truth))
        grade_rows.append(row)
raw_grade = pd.DataFrame(grade_rows).set_index(["열", "방식"])
print("[15] 10가지 조합 중 최고 맞춤:", int(raw_grade["맞춤"].max()), "건 / 48건")
print("     공구마모 이상치 개수:", raw_grade.loc["공구마모_min", "고른줄"].tolist())
print(ai4i.groupby(FAILURE)[NUMS].mean().round(2).to_string())
g = ai4i.groupby(FAILURE)["공구마모_min"].mean()
print("     공구마모 평균 차이 / 표준편차:", round(float(abs(g[1] - g[0]) / ai4i["공구마모_min"].std()), 3), "배",
      "/ 범위", ai4i["공구마모_min"].min(), "~", ai4i["공구마모_min"].max())
# [실제 화면]
#    [15] 10가지 조합 중 최고 맞춤: 1 건 / 48건
#         공구마모 이상치 개수: [0, 0]
#          공기온도_K  공정온도_K  회전속도_rpm  토크_Nm  공구마모_min
#    고장여부
#    0     299.99  309.99   1543.72  40.37    125.22
#    1     300.15  310.22   1524.71  44.28    191.25
#         공구마모 평균 차이 / 표준편차: 0.926 배 / 범위 0 ~ 249
# [읽는 법] 최고가 48건 중 1건이야. 공구마모는 고장과 가장 관계가 깊은데(0.926배) 이상치가 0개.
#   0~249 에 고르게 퍼져 튀는 값이 없거든. 고장은 '튀는 값'이 아니라 '높은 쪽에 몰린 값'이야.


# =====================================================================
# 16단계. 파생 열 만들어 겨루기
# =====================================================================
# 파생 열 = 원래 열로 계산해 만든 새 열. 공정하게 모두 '상위 40줄'만 골라 겨뤄.
ai4i["온도차_K"] = (ai4i["공정온도_K"] - ai4i["공기온도_K"]).round(3)
ai4i["동력_W"] = (ai4i["토크_Nm"] * ai4i["회전속도_rpm"] * 2 * np.pi / 60).round(1)
ai4i["마모토크"] = (ai4i["공구마모_min"] * ai4i["토크_Nm"]).round(1)
PICK = 40


def pick_top(table, column, n=PICK):
    # kind="stable": 같은 값이면 원래 순서 유지. 공구마모는 정수라 같은 값이 많아서 꼭 필요해
    return table.sort_values(column, ascending=False, kind="stable").head(n)


hits = {c: int((pick_top(ai4i, c)[FAILURE] == 1).sum())
        for c in ["마모토크", "토크_Nm", "공구마모_min", "온도차_K", "동력_W"]}
print("[16] 상위 40줄 맞춤:", hits)
rng2 = np.random.default_rng(42)
random_hits = np.array([int(truth.values[rng2.choice(800, 40, replace=False)].sum()) for _ in range(500)])
print("     무작위 40줄 500번 - 평균", round(float(random_hits.mean()), 2), "/ 11건 이상",
      int((random_hits >= 11).sum()), "번 / 5건 이상", round(float((random_hits >= 5).mean()) * 100, 1), "%")
# [실제 화면]
#    [16] 상위 40줄 맞춤: {'마모토크': 11, '토크_Nm': 5, '공구마모_min': 4, '온도차_K': 3, '동력_W': 3}
#         무작위 40줄 500번 - 평균 2.45 / 11건 이상 0 번 / 5건 이상 8.8 %
# [읽는 법] 마모토크 11건, 토크 5건, 공구마모 4건, 온도차·동력 3건. 무작위는 평균 2.45건이고 11건 이상은 0번.
#   토크 5건은 무작위로도 8.8% 나와서 근거가 약해. choice(800, 40, replace=False) = 겹치지 않게 40개 뽑기.


# =====================================================================
# 17단계. 실습 ② - 규칙 만들고 채점
# =====================================================================
# 조건 두 개를 & / | 로 묶어 규칙을 만들고, 기준값을 바꿔 가며 표를 만든 뒤 최선을 고르는 문제야(길잡이 참고).
# 묶을 때 조건마다 괄호가 꼭 필요해.
#   ai4i["공구마모_min"] > 200 & ai4i["토크_Nm"] > 45
#   <- TypeError: Cannot perform 'rand_' with a dtyped [float64] array and scalar of type [bool]
#   (& 가 > 보다 먼저 계산돼서 200 & ai4i["토크_Nm"] 부터 하려다 터진 거야)
rule = (ai4i["공구마모_min"] > 200) & (ai4i["토크_Nm"] > 45)
print("[17] 괄호 친 규칙이 고른 줄:", int(rule.sum()))
# [실제 화면]
#    [17] 괄호 친 규칙이 고른 줄: 43
# [읽는 법] 괄호만 치면 잘 돌아. 채점은 grade(rule, truth) 로 직접 해 봐.


# #####################################################################
#  3부 - 보고하기
# #####################################################################

# =====================================================================
# 18단계. 리포트 한 장
# =====================================================================
# 네 칸에 "발견 · 의심 · 한계 · 성과"를 하나씩. 칸 제목엔 그 칸이 하는 '주장'을 적어.
bar_names = ["무작위\n(평균)", "공구마모\n상위40", "토크\n상위40", "마모토크\n상위40"]
bar_values = [round(float(random_hits.mean()), 2), hits["공구마모_min"], hits["토크_Nm"], hits["마모토크"]]
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
axes[0, 0].boxplot([s09[~is_bad].dropna().values, s09[is_bad].dropna().values],
                   tick_labels=["정상 (-1)", "이상 (1)"], patch_artist=True)  # 3.9 전엔 labels
axes[0, 0].set_title("1부: sensor_09 가 판정을 가른다")  # 발견
axes[0, 1].hist(best_by_chance, bins=20, color="tab:gray", edgecolor="white")
axes[0, 1].axvline(real_best, color="tab:red", linewidth=2)
axes[0, 1].set_title("1부: 20개 중 1등이라 우연을 의심했다")  # 의심
axes[0, 1].set_xlabel("판정을 섞었을 때의 최대 |상관|")
axes[1, 0].bar(["정상 (0)", "고장 (1)"], [int((~truth).sum()), int(truth.sum())], color=["tab:blue", "tab:red"])
axes[1, 0].set_title("2부: 고장은 48건뿐 (6.0%)")  # 한계
axes[1, 1].bar(bar_names, bar_values, color=["tab:gray", "tab:blue", "tab:blue", "tab:red"])
axes[1, 1].set_ylim(0, 50)
axes[1, 1].set_title("2부: 40줄을 골랐을 때 맞춘 고장 (전체 48건)")  # 성과
for i, v in enumerate(bar_values):
    axes[1, 1].text(i, v + 1, str(v), ha="center")
fig.suptitle("설비 데이터 분석 - 말할 수 있는 것까지", fontsize=15)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "11_3부_리포트.png"), dpi=120)
plt.close(fig)
print("[18] 막대 값:", bar_values, "/ 저장됨:", os.path.exists(os.path.join(OUT, "11_3부_리포트.png")))
# [실제 화면]
#    [18] 막대 값: [2.45, 4, 5, 11] / 저장됨: True
# [읽는 법] 그림 전에 막대 값을 찍어 두면, 그림이 이상할 때 숫자와 대조할 수 있어.


# =====================================================================
# 19단계. 말할 수 있는 것 / 없는 것
# =====================================================================
# 최종 결과물은 그림이 아니라 문장 목록이야. '말할 수 있는 것'엔 전부 숫자가,
# '말할 수 없는 것'엔 전부 "왜 못 하는지"가 붙어.
can_say = [
    ("1부", "sensor_09 값이 855.15~863.31 밖인 줄 33개 중 20개가 판정 1 이었다 (헛맞춤 13)"),
    ("1부", "판정 1 인 20줄은 sensor_09 의 정상 범위 855.02~865.88 안에 하나도 없었다"),
    ("1부", "센서 20개 중 판정과의 상관이 우연 범위를 넘는 것은 sensor_09 하나뿐이었다"),
    ("1부", "측정 후반부에 판정 1 이 더 많았다 (앞 75줄 1건, 뒤 225줄 19건)"),
    ("2부", "800줄 중 고장은 48건(6.0%)이라 정확도는 채점 기준으로 쓸 수 없다"),
    ("2부", "Z-score·IQR 로 이상치를 골라도 고장 48건 중 최대 1건만 맞았다"),
    ("2부", "마모토크(공구마모 x 토크) 상위 40줄에 고장이 11건 있었다 (무작위는 평균 2.45건)"),
    ("2부", "같은 규칙도 '40대 점검' 과 '헛경보 10건 이하' 에서 다른 기준값이 최선이었다"),
]
cannot_say = [
    ("1부", "sensor_09 가 무엇을 재는 센서인지 - 이름이 번호뿐이고 설명서가 없다"),
    ("1부", "판정을 누가 어떤 기준으로 매겼는지 - 혹시 sensor_09 를 보고 매긴 것이라면 아무것도 발견한 게 아니다"),
    ("1부", "빈 칸 741개가 왜 생겼는지 - 센서 세 개씩 묶여 비는 모양이지만 배선표를 못 봤다"),
    ("1부", "측정시각 24~27시를 고치면 결과가 달라지는지 - 고치지 않았다"),
    ("1부", "이 경계값이 다른 날·다른 설비에도 맞는지 - 하루치 300줄로 정한 값이다"),
    ("2부", "고장의 원인 - 마모토크가 크면 왜 고장인지는 설비 담당자가 답할 일이다"),
    ("2부", "이 규칙으로 고장을 예측할 수 있는지 - 48건 중 37건을 놓친다"),
    ("2부", "두 데이터가 같은 설비인지 - 1부와 2부는 서로 다른 데이터이고 이어 붙이지 않았다"),
]
conclusion = pd.concat(
    [
        pd.DataFrame(can_say, columns=["구분", "문장"]).assign(종류="말할 수 있는 것"),  # assign: 새 열 붙인 표
        pd.DataFrame(cannot_say, columns=["구분", "문장"]).assign(종류="말할 수 없는 것"),
    ],
    ignore_index=True,  # 번호를 0부터 다시
)[["종류", "구분", "문장"]]
conclusion.to_csv(os.path.join(OUT, "11_3부_결론.csv"), encoding="utf-8-sig", index=False)
print("[19] 결론 표:", conclusion.shape, conclusion["종류"].value_counts().to_dict())
print("     1부 숫자 검산 - IQR 경계:", round(low, 2), "~", round(high, 2),
      "/ 정상 범위:", round(s09[~is_bad].min(), 2), "~", round(s09[~is_bad].max(), 2))
print("     2부 숫자 검산 - 마모토크", hits["마모토크"], "건, 놓침", int(truth.sum()) - hits["마모토크"], "건")
# [실제 화면]
#    [19] 결론 표: (16, 3) {'말할 수 있는 것': 8, '말할 수 없는 것': 8}
#         1부 숫자 검산 - IQR 경계: 855.15 ~ 863.31 / 정상 범위: 855.02 ~ 865.88
#         2부 숫자 검산 - 마모토크 11 건, 놓침 37 건
# [읽는 법] 문장 속 숫자(855.15~863.31, 855.02~865.88, 11건, 37건 놓침)가 위 계산과 같은지 대조해.
#   가장 중요한 줄은 "판정을 누가 어떤 기준으로 매겼는지 모른다"야. 판정이 sensor_09 를 보고 매겨졌다면
#   정답 누출(답이 입력에 이미 섞인 것)이라 아무것도 발견한 게 아니야.
#   01단원 질문의 답: "40대를 고를 때 아무거나보다 네 배쯤 잘 고른다. 48건 중 11건. 37건은 놓친다.
#   '예측'이라 부를 수준은 아니다."


# =====================================================================
# 명령어 치트시트
# =====================================================================
#  c.startswith("sensor_")                  이름이 ~로 시작하나 - 열 이름으로 골라내기
#  pd.to_datetime(열)                       글자를 시각 타입으로 - 24시는 못 읽음
#  열.str[11:13]                            글자 값마다 일부 자르기 - '시' 두 글자
#  pd.to_numeric(열)                        글자 숫자를 진짜 숫자로 - 크기 비교하려면
#  열.nunique()                             값이 몇 종류인가 - 중복 의심할 때
#  df.duplicated(keep=False)                겹친 줄 전부 표시 - 첫 등장도 보여 줌
#  df.drop_duplicates()                     중복 줄 지우기 - 정제 첫 단계
#  reset_index(drop=True)                   번호 0부터 다시 - 옛 번호는 버림
#  isna().sum() / isna().sum(axis=1)        열별 / 행별 빈 칸 수 - 결과 길이로 구별
#  isna().mean()                            빈 칸 비율 - 참거짓 평균 = 참의 비율
#  df.dropna(thresh=t)                      채워진 칸 t개 이상인 줄만 - 빈 칸 개수가 아님
#  df.drop(columns=[...])                   열 버리기
#  열.fillna(열.median())                   중앙값으로 채우기 - 극단값에 덜 끌림
#  df.copy()                                따로 떼어 낸 새 표 - 없으면 원본까지 바뀜
#  to_csv(..., encoding="utf-8-sig", index=False)   CSV 저장 - 엑셀 한글 깨짐 방지
#  corr()[열].drop(열)                      한 열과의 상관만 - 자기 자신(1.0) 빼기
#  idxmax()                                 가장 큰 값의 '이름' - 값 자체 아님
#  & · | · ~                                그리고 · 또는 · 뒤집기 - 조건마다 괄호
#  np.random.default_rng(0)                 난수 생성기(씨앗 0) - 씨앗 같으면 결과 같음
#  rng.permutation(값)                      순서 마구 섞기 - 기준선 만들기
#  rng.choice(800, 40, replace=False)       겹치지 않게 뽑기 - 무작위 기준선
#  df.corrwith(열)                          모든 열과 한 열의 상관 - 줄 번호가 맞아야 함
#  pd.cut(값, bins=, labels=)               구간 나누기 - '초과~이하', 0번 줄은 -1 부터
#  groupby(..., observed=True).agg(이름=(열, 함수))   이름 붙인 집계 - 빈 구간 빼기
#  pd.crosstab(a, b)                        교차표 - 2x2 채점판
#  sort_values(..., kind="stable")          같은 값이면 원래 순서 유지 - 결과가 안 흔들림
#  .head(n)                                 위에서 n줄 - 상위 40줄 고르기
#  dict.update(다른사전)                    사전에 칸 붙이기 - 채점 결과 합치기
#  "글자".ljust(n) / .rjust(n)              칸 맞춰 왼쪽 / 오른쪽 정렬 - 화면 정리용
#  boxplot(..., tick_labels=[...])          상자 이름 - 3.9 전엔 labels
#  zorder=3                                 위에 그리기 - 점이 선에 안 깔리게
#  pd.concat([...], ignore_index=True)      표 이어 붙이기
#  .assign(종류="...")                      새 열 붙인 표 돌려주기

# =====================================================================
# 자주 하는 실수
# =====================================================================
#  - 표 전체에 dropna()          → 300줄이 10줄, 남은 줄의 이상 비율이 세 배로 기울어 (5단계)
#                                → 빈 칸 많은 열을 먼저 정리하고, 남은 건 채우거나 thresh
#  - 빈 칸을 채운 뒤에 IQR 로 이상치 → IQR 이 좁아져 멀쩡한 값이 이상치 (sensor_06: 6개 → 80개, 8단계)
#                                → 이상치는 원본으로 먼저, 채우기는 그다음
#  - 조건을 괄호 없이 묶기  ai4i["공구마모_min"] > 200 & ai4i["토크_Nm"] > 45
#                                → TypeError: Cannot perform 'rand_' ... → 조건마다 ( ) (17단계)
#  - 불균형 데이터를 정확도로 채점 → '전부 정상'도 94.0점 → 맞춤·놓침·헛맞춤 세 칸으로 (14단계)
#  - 20개 중 1등만 보고 "찾았다"  → 우연으로도 꽤 높은 값이 나와(섞기 평균 0.134)
#                                → 섞기로 기준선을 재고, "몇 개 중에서 골랐는지"를 같이 적어 (10단계)

# =====================================================================
# 연습문제 길잡이
# =====================================================================
#  실습 ① (섹션 12) 1부를 끝까지 정제해서 파일로 남기기
#    ① 중복 제거 → 열 선별 → 이상치 기록 → 결측 대체 순서로 표를 만들고, ② 단계마다 바뀐 줄·칸 수를
#    남기고, ③ CSV 로 저장해 원본과 비교하는 문제야.
#    - 열 선별은 섹션 6 의 keep_cols 를 써. 이상치는 지우지 말고, iqr_flags() 결과를 .astype(int) 로
#      바꿔 더해서 '줄마다 몇 칸'으로 남겨.
#    - 순서가 핵심이야. 이상치 기록이 채우기보다 먼저(섹션 8-2 이유). 저장 후 다시 읽어 shape 와 빈 칸 수를 비교해.
#  실습 ② (섹션 17) 내 규칙을 만들고 채점하기
#    ① 조건 두 개를 묶은 규칙을 채점하고, ② 기준값을 바꿔 가며 표를 만들고, ③ "40대 점검 제한"과
#    "헛경보 10건 이하" 중 하나를 골라 최선의 규칙을 고르는 문제야.
#    - 기준값은 quantile(0.90) 처럼 분위수로 잡으면 단위를 안 따져도 돼. grade() 결과 사전을 리스트에
#      모아 pd.DataFrame 으로.
#    - & 와 | 를 둘 다 해 보고 고른줄·헛맞춤을 비교해. 두 상황의 답이 왜 다른지 한 문장으로 써 봐.
#  실습 ③ (섹션 20) 내 리포트와 내 결론
#    ① 제품타입별 고장률 차이가 우연으로 설명되는지 섞기로 확인하고, ② sensor_01 을 채점해 sensor_09 와
#    비교하고, ③ 둘을 '말할 수 있는 것 / 없는 것' 문장으로 쓰는 문제야.
#    - 섞은 타입은 표에 없는 열이라 groupby 에 열 이름 대신 그 Series 자체를 넣어.
#      index=ai4i.index 로 번호를 달아야 줄끼리 맞아.
#    - sensor_01 은 값이 0 과 100 인 줄이 몇 개인지 세어 봐. 이상치가 많은 이유가 거기 있어. 네 문장 모두에 숫자를 넣어.
#
# 이 단원 문제: 실습\데이터분석_문제\문제\11_종합실습_문제.py

# =====================================================================
# 한 줄 정리
# =====================================================================
#  - 정제는 "줄 바꾸기(중복) → 열 고르기 → 이상치는 원본으로 → 채우기" 순서. 고른 대가는 숫자로 적어.
#  - 결과는 늘 기준선(섞기·무작위·'전부 정상')과 비교해야 발견인지 우연인지 알 수 있어.
#  - 결론은 숫자가 든 '말할 수 있는 것'과, 이유가 붙은 '말할 수 없는 것'을 같이 적어.
