# =====================================================================
#  06. 그룹 집계와 상관관계  (교재 14단원)
# =====================================================================
#  한 줄 요약: 같은 값끼리 묶어서 그룹마다 숫자를 내고(groupby),
#    두 숫자 열이 같이 움직이는지 재는(corr) 단원이야.
#  왜 배워?: 유압 설비 표는 120줄 x 8열, 칸이 960개라 눈으로는 "냉각기가 고장이면 온도가 더 높아?"
#    에 답 못 해. groupby 한 줄이면 바로 나와. 그런데 이 단원 함정은 전부 "오류 없이 틀린 결론" 이라
#    숫자를 읽는 법까지 같이 배워.
#  기억할 문장: "묶어서 낸 숫자는 반드시 분모와 함께 읽는다." (분모 = 그 숫자를 낸 줄 수)
#  보는 법: 위에서부터 읽으면서 py 06_그룹집계와_상관관계.py 로 돌려 봐.
#    섹션마다 [실제 화면] 이랑 비교하고 [읽는 법] 을 읽어.
#  이 파일에서 할 것
#    0) 표 읽기 - 글자 열 / 숫자 열 가르기   1) value_counts (빈 칸 주의)
#    2) pd.cut 과 crosstab                   3) groupby - 쪼개고 계산하고 붙이기
#    4) agg - 여러 통계, 이름 붙이기         5) 두 기준으로 묶기 - unstack / pivot_table
#    6) transform - 그룹 통계를 원래 줄에    7) corr - 상관계수
#    8) 심슨의 역설 - 쪼개면 부호가 뒤집혀   9) 통합 리포트 만들어 저장 (연습문제용)
#    끝) 자주 하는 실수 / 치트시트 / 연습문제 길잡이 / 한 줄 정리
#  데이터: 유압 설비 (UCI Hydraulic Systems 에서 일부)
#    14_hydraulic.csv      120행 8열 (주 데이터 hyd)
#    14_hydraulic_qc.csv   200행 11열 (품질검사 표 qc, 실습용)
#    14_hydraulic_std.csv  4행 5열 (냉각기상태 기준표 std_tbl)
# =====================================================================

import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))   # 이 파일이 있는 폴더
DATA = os.path.join(HERE, "..", "..", "data")         # 저장소 맨 위의 data 폴더
os.chdir(DATA)   # 이제 pd.read_csv("17_열처리.csv") 처럼 파일 이름만 써도 돼

OUT = os.path.join(HERE, "outputs", "결과", "06")
os.makedirs(OUT, exist_ok=True)

STATE = "냉각기상태"   # 제일 많이 쓰는 그룹 기준. 정상·저하·고장
LOAD = "운전부하"      # 두 번째 기준. 고부하·저부하


# =====================================================================
# 0. 표 읽기 - 글자 열과 숫자 열을 먼저 가른다
# =====================================================================
# 묶는 기준은 글자 열(범주), 계산 대상은 숫자 열. 그래서 먼저 둘을 갈라 둬.
hyd = pd.read_csv("14_hydraulic.csv", encoding="utf-8-sig")
qc = pd.read_csv("14_hydraulic_qc.csv", encoding="utf-8-sig")
std_tbl = pd.read_csv("14_hydraulic_std.csv", encoding="utf-8-sig")
print("hyd", hyd.shape, "/ qc", qc.shape, "/ std_tbl", std_tbl.shape)
print("숫자 열:", hyd.select_dtypes("number").columns.tolist())
print("글자 열:", [c for c in hyd.columns if c not in hyd.select_dtypes("number").columns])
print(hyd.head(3).to_string())
# [실제 화면]
#    hyd (120, 8) / qc (200, 11) / std_tbl (4, 5)
#    숫자 열: ['온도', '진동', '압력', '냉각효율']
#    글자 열: ['냉각기상태', '운전부하', '밸브상태', 'result']
#      냉각기상태 운전부하 밸브상태    온도     진동      압력  냉각효율 result
#    0    고장  고부하   정상  35.6  0.577  160.67  39.6     정상
#    1    고장  저부하   정상  47.5  0.604  158.65  17.6     정상
#    2    고장  저부하   정상  50.7  0.640  157.76  18.7     정상
# [읽는 법] select_dtypes("number") 는 숫자 자료형 열만 고른 표. 숫자 4개, 글자 4개야.


# =====================================================================
# 1. value_counts - 글자 열 세기 (빈 칸 주의)
# =====================================================================
# 값마다 몇 줄인지 세. normalize=True 면 비율. ascending=True 면 적은 것부터
# (불량·고장은 보통 적은 쪽), sort=False 면 처음 나온 순서대로.
print(hyd[STATE].value_counts().to_string())
print(hyd["밸브상태"].value_counts(normalize=True).round(3).to_string())
print(hyd["밸브상태"].value_counts(ascending=True).to_dict())
print(hyd["밸브상태"].value_counts(sort=False).to_dict())
# [실제 화면]
#    냉각기상태
#    고장    40
#    저하    40
#    정상    40
#    밸브상태
#    정상    0.508
#    지연    0.167
#    경미    0.167
#    심각    0.158
#    {'심각': 19, '지연': 20, '경미': 20, '정상': 61}
#    {'정상': 61, '지연': 20, '경미': 20, '심각': 19}
# [읽는 법] 비율만 쓰지 말고 개수도 같이 적어. 0.483 이 120줄 중인지 12줄 중인지 모르잖아.

# 1-1. 함정: value_counts 는 기본으로 빈 칸을 버려
valve_gap = hyd["밸브상태"].copy()
valve_gap.iloc[[2, 5, 9]] = None          # 연습용으로 3칸을 일부러 비움
print("그냥 합계:", int(valve_gap.value_counts().sum()))
print(valve_gap.value_counts(dropna=False).to_string())
print("정상 비율 - 그냥 %.1f%% / dropna=False %.1f%%" % (
    valve_gap.value_counts(normalize=True)["정상"] * 100,
    valve_gap.value_counts(normalize=True, dropna=False)["정상"] * 100))
# [실제 화면]
#    그냥 합계: 117
#    밸브상태
#    정상     58
#    지연     20
#    경미     20
#    심각     19
#    NaN     3
#    정상 비율 - 그냥 49.6% / dropna=False 48.3%
# [읽는 법] 그냥 세면 합계 117, dropna=False 면 NaN 3 까지 세서 120.
#   비율도 분모가 117 이냐 120 이냐에 따라 49.6% vs 48.3%. 세기 전에 dropna=False 로 한 번 돌려 봐.


# =====================================================================
# 2. pd.cut 과 crosstab - 숫자는 구간으로, 두 범주는 가로세로로
# =====================================================================
# 온도처럼 값이 제각각인 숫자 열은 그냥 세면 종류가 너무 많아 쓸모없어.
# pd.cut 으로 구간(bin, 숫자를 자른 칸)에 담아서 세. 범위 밖 값은 NaN 이 돼.
print("온도 종류 수:", hyd["온도"].nunique())
print(pd.cut(hyd["온도"], bins=[30, 40, 50, 60]).value_counts().sort_index().to_string())
temp_label = pd.cut(hyd["온도"], bins=[30, 40, 50, 60], labels=["낮음", "보통", "높음"])
print(temp_label.value_counts().sort_index().to_string())
# [실제 화면]
#    온도 종류 수: 62
#    온도
#    (30, 40]    41
#    (40, 50]    40
#    (50, 60]    39
#    온도
#    낮음    41
#    보통    40
#    높음    39
# [읽는 법] (30, 40] 은 30 초과 40 이하. sort_index() 는 개수 순이 아니라 구간(이름) 순으로 세우기.

# crosstab = 두 범주 열의 조합을 세는 교차표. 괄호엔 열 이름 글자가 아니라 열 자체를 넣어.
print(pd.crosstab(hyd[STATE], hyd[LOAD], margins=True, margins_name="합계").to_string())
print(pd.crosstab(hyd[STATE], hyd["result"], normalize="index").round(3).to_string())
# [실제 화면]
#    운전부하   고부하  저부하   합계
#    냉각기상태
#    고장      17   23   40
#    저하       3   37   40
#    정상      40    0   40
#    합계      60   60  120
#    result     고장     정상
#    냉각기상태
#    고장      0.450  0.550
#    저하      0.425  0.575
#    정상      0.450  0.550
# pd.crosstab("냉각기상태", "운전부하")   <- 이러면 에러
#    -> ValueError: If using all scalar values, you must pass an index
# [읽는 법] 저하 x 고부하 = 3, 정상 x 저부하 = 0. 이런 칸이 나중에(5번) 문제가 돼.
#   normalize="index" 는 행마다 비율(가로 합 1), "columns" 면 세로로.


# =====================================================================
# 3. groupby - 쪼개고, 계산하고, 붙이기
# =====================================================================
# for 문으로 하던 "그룹 값마다 줄 고르기 -> 평균 -> 이름과 짝짓기" 를 한 줄로.
# 이걸 split-apply-combine(쪼개기-계산하기-붙이기)이라고 해. 결과는 그룹 이름이 인덱스인 표.
for name in ["고장", "저하", "정상"]:                 # 손으로 하면 이렇고
    print(name, round(hyd.loc[hyd[STATE] == name, "온도"].mean(), 3))
state_temp = hyd.groupby(STATE)["온도"].mean()       # 한 줄이면 이래
print(state_temp.round(3).to_string())
print("고장만:", round(state_temp["고장"], 3))
# [실제 화면]
#    고장 54.668
#    저하 45.465
#    정상 35.885
#    냉각기상태
#    고장    54.668
#    저하    45.465
#    정상    35.885
#    고장만: 54.668
# [읽는 법] 고장 54.668 / 저하 45.465 / 정상 35.885. 그룹 이름으로 꺼낼 수도 있어.

two = hyd.groupby(STATE)[["온도", "진동"]].mean()      # 열 목록 -> DataFrame
print(type(state_temp).__name__, "/", type(two).__name__, two.shape)
g = hyd.groupby(STATE)
print(str(g).split(" at ")[0] + ">")   # print(g) 그대로면 끝에 메모리 주소(at 0x...)가 붙어, 돌릴 때마다 달라
print("ngroups:", g.ngroups, "/ groups:", list(g.groups), "/ get_group('고장'):", g.get_group("고장").shape)
# [실제 화면]
#    Series / DataFrame (3, 2)
#    <pandas.api.typing.DataFrameGroupBy object>
#    ngroups: 3 / groups: ['고장', '저하', '정상'] / get_group('고장'): (40, 8)
# [읽는 법] groupby(...) 만 쓰고 계산을 안 붙이면 숫자 대신 <...GroupBy object at 0x...> 가 찍혀.
#   (0x 뒤 주소는 돌릴 때마다 달라.) 열 하나면 Series, 열 목록이면 DataFrame.

# 3-1. size vs count - 줄 수 vs 값 있는 칸 수
gap = hyd.copy()
gap.loc[[0, 1, 2], "온도"] = None                    # 맨 앞 세 줄(전부 고장) 온도를 비움
print(pd.DataFrame({"size": gap.groupby(STATE).size(),
                    "count": gap.groupby(STATE)["온도"].count()}).to_string())
# [실제 화면]
#           size  count
#    냉각기상태
#    고장       40     37
#    저하       40     40
#    정상       40     40
# [읽는 법] 고장 그룹이 size 40, count 37 로 갈려. 평균 옆에 적을 분모는 count 야.


# =====================================================================
# 4. agg - 여러 통계 한 번에, 이름 붙이기
# =====================================================================
# agg 에 통계 이름을 리스트로 주면 한 번에 계산 (따옴표 필수).
# 보고서용으로는 이름=("열", "통계") 모양으로 결과 열에 이름을 붙여.
print(hyd.groupby(STATE)["온도"].agg(["count", "mean", "std", "min", "max"]).round(3).to_string())
print(hyd.groupby(STATE).agg({"온도": ["mean", "max"], "진동": ["mean"]}).round(3).to_string())
# [실제 화면]
#           count    mean    std   min   max
#    냉각기상태
#    고장        40  54.668  3.760  35.6  57.8
#    저하        40  45.465  1.465  44.0  51.2
#    정상        40  35.885  0.356  35.3  36.4
#               온도           진동
#             mean   max   mean
#    냉각기상태
#    고장     54.668  57.8  0.688
#    저하     45.465  51.2  0.610
#    정상     35.885  36.4  0.549
# [읽는 법] 열마다 다른 통계({"열": [...]})를 주면 열 머리가 2층이 돼.

state_report = hyd.groupby(STATE).agg(
    줄수=("온도", "count"), 온도평균=("온도", "mean"), 온도퍼짐=("온도", "std")).round(3)
print(state_report.to_string())
print("퍼짐 배수 고장/정상: %.2f" % (hyd.groupby(STATE)["온도"].std()["고장"] / hyd.groupby(STATE)["온도"].std()["정상"]))
print("온도평균 1등:", state_report["온도평균"].idxmax(), "/ 꼴등:", state_report["온도평균"].idxmin())
print(state_report.sort_values("온도퍼짐", ascending=False).index.tolist())
print(state_report.nlargest(1, "온도평균").index.tolist())
# [실제 화면]
#           줄수    온도평균   온도퍼짐
#    냉각기상태
#    고장     40  54.668  3.760
#    저하     40  45.465  1.465
#    정상     40  35.885  0.356
#    퍼짐 배수 고장/정상: 10.57
#    온도평균 1등: 고장 / 꼴등: 정상
#    ['고장', '저하', '정상']
#    ['고장']
# [읽는 법] 퍼짐(std, 평균에서 얼마나 흩어졌나)은 정상 0.356 -> 고장 3.760, 10.57배 들쭉날쭉해.
#   집계 결과도 그냥 표라서 sort_values·nlargest 를 쓰고, idxmax 는 1등의 "이름" 을 줘 (max 는 값).

# 4-1. 함정: 평균만 보고 "두 그룹은 같다"
print(hyd.groupby(LOAD)["진동"].agg(["count", "mean", "std", "min", "max"]).round(3).to_string())
s = hyd.groupby(LOAD)["진동"].std()
print("퍼짐의 비: %.2f 배" % (s["고부하"] / s["저부하"]))
# [실제 화면]
#          count   mean    std    min    max
#    운전부하
#    고부하      60  0.602  0.083  0.530  0.779
#    저부하      60  0.629  0.031  0.592  0.741
#    퍼짐의 비: 2.68 배
# [읽는 법] 평균은 0.602 vs 0.629 로 거의 같은데 퍼짐은 2.68배, 최댓값도 0.779 vs 0.741.
#   평균 옆에 count·std 를 꼭 같이 적어.


# =====================================================================
# 5. 두 기준으로 묶기 - unstack / pivot_table
# =====================================================================
# groupby 에 열 두 개를 주면 조합마다 한 줄이 세로로 나와(없는 조합은 줄이 안 생겨).
# unstack() 으로 뒤쪽 기준을 가로로 펼치거나, pivot_table 로 한 번에 가로세로 표를 만들어.
# crosstab 은 "세기", pivot_table 은 숫자 열의 "통계 내기" 가 기본이야.
print(hyd.groupby([STATE, LOAD])["온도"].mean().round(2).to_string())
print(hyd.groupby([STATE, LOAD])["온도"].mean().unstack().round(2).to_string())
print(hyd.pivot_table(index=STATE, columns=LOAD, values="온도", aggfunc="mean",
                      margins=True, margins_name="전체").round(2).to_string())
# [실제 화면]
#    냉각기상태  운전부하
#    고장     고부하     55.51
#           저부하     54.05
#    저하     고부하     44.07
#           저부하     45.58
#    정상     고부하     35.89
#    운전부하     고부하    저부하
#    냉각기상태
#    고장     55.51  54.05
#    저하     44.07  45.58
#    정상     35.89    NaN
#    운전부하     고부하    저부하     전체
#    냉각기상태
#    고장     55.51  54.05  54.67
#    저하     44.07  45.58  45.46
#    정상     35.89    NaN  35.89
#    전체     41.85  48.82  45.34
# [읽는 법] 정상 x 저부하 칸은 NaN. 그 조합 줄이 아예 없어서야. NaN 을 0 으로 바꾸면 안 돼
#   ("평균 온도 0" 은 틀린 말).

# 5-1. 함정: 줄 수가 적은 칸의 평균
cell3 = hyd.pivot_table(index=STATE, columns=LOAD, values="온도", aggfunc=["count", "mean", "std"])
print(cell3.round(3).to_string())
cell = hyd.loc[(hyd[STATE] == "저하") & (hyd[LOAD] == "고부하"), "온도"]
print("저하 x 고부하 세 값:", cell.tolist())
mean_cell = hyd.pivot_table(index=STATE, columns=LOAD, values="온도", aggfunc="mean").round(2)
cnt_cell = hyd.pivot_table(index=STATE, columns=LOAD, values="온도", aggfunc="count")
print(mean_cell.where(cnt_cell >= 10).to_string())       # 10줄 미만 칸은 가리기
# [실제 화면]
#          count          mean            std
#    운전부하    고부하   저부하     고부하     저부하    고부하    저부하
#    냉각기상태
#    고장     17.0  23.0  55.506  54.048  5.195  2.117
#    저하      3.0  37.0  44.067  45.578  0.058  1.466
#    정상     40.0   NaN  35.885     NaN  0.356    NaN
#    저하 x 고부하 세 값: [44.1, 44.1, 44.0]
#    운전부하     고부하    저부하
#    냉각기상태
#    고장     55.51  54.05
#    저하       NaN  45.58
#    정상     35.89    NaN
# [읽는 법] 저하 x 고부하 평균 44.07 은 겨우 3줄짜리. 퍼짐 0.058 은 "아주 안정적" 이 아니라
#   세 값이 비슷했을 뿐. aggfunc 에 리스트를 주면 count 를 같은 표에 넣을 수 있고,
#   where(조건) 은 조건 맞는 칸만 남기고 나머지는 NaN 으로 가려.


# =====================================================================
# 6. transform - 그룹 통계를 원래 줄에 붙이기
# =====================================================================
# mean() 은 그룹마다 한 줄(3줄), transform("mean") 은 원래 줄마다 한 칸(120줄).
# 원래 표에 "내 그룹 평균" 열을 붙여서 "내 값 - 그룹 평균" 을 계산할 때 써.
print("mean() 길이:", len(hyd.groupby(STATE)["온도"].mean()),
      "/ transform 길이:", len(hyd.groupby(STATE)["온도"].transform("mean")))
with_mean = hyd[[STATE, "온도"]].copy()
with_mean["상태평균"] = hyd.groupby(STATE)["온도"].transform("mean").round(3)
with_mean["평균과의차"] = (with_mean["온도"] - with_mean["상태평균"]).round(3)
print(with_mean.head(3).to_string())
print("그룹 평균에서 제일 먼 줄:", with_mean["평균과의차"].abs().nlargest(3).index.tolist())
# [실제 화면]
#    mean() 길이: 3 / transform 길이: 120
#      냉각기상태    온도    상태평균   평균과의차
#    0    고장  35.6  54.668 -19.068
#    1    고장  47.5  54.668  -7.168
#    2    고장  50.7  54.668  -3.968
#    그룹 평균에서 제일 먼 줄: [0, 1, 40]
# [읽는 법] 0번 줄: 온도 35.6, 고장 평균 54.668, 차이 -19.068. abs() 는 절댓값(부호 떼기).

# 6-1. 미리보기: 빈 칸을 그룹 평균으로 채우기 (07단원에서 이 모양을 그대로 써)
filled = gap["온도"].fillna(gap.groupby(STATE)["온도"].transform("mean"))
print("채우기 전 빈 칸:", int(gap["온도"].isna().sum()), "/ 후:", int(filled.isna().sum()),
      "/ 채운 값:", filled.iloc[:3].round(3).tolist())
# [실제 화면]
#    채우기 전 빈 칸: 3 / 후: 0 / 채운 값: [55.484, 55.484, 55.484]
# [읽는 법] fillna(열) 은 빈 칸마다 같은 줄의 값을 넣어. 그래서 transform 결과(120줄)가 딱 맞아.


# =====================================================================
# 7. corr - 상관계수 (두 열이 직선으로 같이 움직이는 정도)
# =====================================================================
# -1 ~ +1 사이 숫자 하나. 부호는 방향(+ 같이 오름, - 반대로), 절댓값은 강도.
# 괄호 안엔 열 이름 글자가 아니라 열 자체를 넣어.
def strength(r):
    """상관계수 크기를 말로. 경계 0.2·0.4·0.7 은 연습용 기준 (분야마다 달라)"""
    a = abs(r)
    if a >= 0.7:
        return "강함"
    if a >= 0.4:
        return "중간"
    if a >= 0.2:
        return "약함"
    return "거의 없음"


for col in ["진동", "냉각효율", "압력"]:
    r = hyd["온도"].corr(hyd[col])
    print("온도-%s %+.4f %s" % (col, r, strength(r)))
# [실제 화면]
#    온도-진동 +0.9308 강함
#    온도-냉각효율 -0.9511 강함
#    온도-압력 +0.2843 약함
# hyd["온도"].corr("진동")   <- 이러면 에러
#    -> TypeError: unsupported type: <class 'str'>
# [읽는 법] 온도-진동 0.9308 강함(같이 오름), 온도-냉각효율 -0.9511 강함(반대로).
#   상관은 인과(원인-결과)가 아니야. +0.93 이어도 "온도가 진동을 일으킨다" 고 쓰면 안 돼.

# 7-1. 상관 행렬
hyd_corr = hyd.corr(numeric_only=True)
print(hyd_corr.round(3).to_string())
print("열 수:", hyd.shape[1], "-> 행렬 크기:", hyd_corr.shape)
print("대각선 전부 1:", bool((hyd_corr.to_numpy().diagonal() == 1).all()),
      "/ 대칭:", hyd_corr.equals(hyd_corr.T))
# [실제 화면]
#             온도     진동     압력   냉각효율
#    온도    1.000  0.931  0.284 -0.951
#    진동    0.931  1.000  0.524 -0.862
#    압력    0.284  0.524  1.000 -0.131
#    냉각효율 -0.951 -0.862 -0.131  1.000
#    열 수: 8 -> 행렬 크기: (4, 4)
#    대각선 전부 1: True / 대칭: True
# hyd.corr()   <- 이러면 에러
#    -> ValueError: could not convert string to float: '고장'
# [읽는 법] numeric_only=True 를 주면 글자 열 4개가 경고 없이 빠져(8열 -> 4x4). 열 수와 행렬 크기를
#   같이 찍어서 비교해. 대각선은 전부 1(자기 자신), .T(행·열 맞바꾸기, 전치)해도 같으니 대칭.
#   그래서 오른쪽 위 삼각형만 읽으면 돼.

# 7-2. 강한 쌍 자동으로 찾기 + 반올림에 속지 않기
qc_corr = qc.corr(numeric_only=True)
pairs = []
for i in range(len(qc_corr.columns)):
    for j in range(i + 1, len(qc_corr.columns)):       # i+1 부터 = 같은 쌍 두 번 안 세기
        pairs.append((qc_corr.columns[i], qc_corr.columns[j], float(qc_corr.iloc[i, j])))
strong_pair = sorted(pairs, key=lambda t: -abs(t[2]))   # lambda = 즉석 함수. 절댓값 큰 순
print("쌍의 수:", len(pairs))
for a, b, r in strong_pair[:3]:
    print("  %s - %s %+.4f" % (a, b, r))
r = qc_corr.loc["온도", "배유온도"]
print("round(2):", round(float(r), 2), "/ round(6):", round(float(r), 6), "/ 정확히 1:", float(r) == 1.0)
# [실제 화면]
#    쌍의 수: 45
#      온도 - 배유온도 +0.9992
#      유량 - 효율지수 +0.9989
#      압력 - 보조압력 +0.9931
#    round(2): 1.0 / round(6): 0.999241 / 정확히 1: False
# [읽는 법] 반올림 1.0 이 진짜 1 은 아니야 (온도-배유온도는 0.999241).

# 7-3. 함정: 상관 0 이면 관계 없다?
x = pd.Series([-3, -2, -1, 0, 1, 2, 3])
y = x ** 2
print("y = x² 인데 상관:", float(x.corr(y)))
# [실제 화면]
#    y = x² 인데 상관: 0.0
# [읽는 법] 완벽한 규칙인데 0.0. V자라서 두 방향이 서로 지워져. 상관계수는 직선 관계만 재.
#   "직선 관계는 보이지 않는다" 까지만 말하고 그림으로 확인해.


# =====================================================================
# 8. 심슨의 역설 - 쪼개면 부호가 뒤집혀
# =====================================================================
# 전체로 보면 나오는 경향이 그룹별로 나누면 사라지거나 뒤집히는 현상.
# 숨은 변수(두 열 모두에 영향을 주는 제3의 열, 여기선 냉각기상태)가 만든 착시야.
whole_r = float(hyd["온도"].corr(hyd["진동"]).round(4))
print("온도-진동 전체:", whole_r)
for name, part in hyd.groupby(STATE):                    # (그룹 이름, 그 그룹 표) 를 하나씩
    r = float(part["온도"].corr(part["진동"]).round(4))
    print("  %s (%d줄) %+.4f %s" % (name, len(part), r, "뒤집힘" if r * whole_r < 0 else ""))
print(hyd.groupby(STATE)[["온도", "진동"]].mean().round(3).to_string())
# [실제 화면]
#    온도-진동 전체: 0.9308
#      고장 (40줄) +0.7012
#      저하 (40줄) -0.3897 뒤집힘
#      정상 (40줄) -0.5530 뒤집힘
#               온도     진동
#    냉각기상태
#    고장     54.668  0.688
#    저하     45.465  0.610
#    정상     35.885  0.549
# [읽는 법] 전체 +0.9308 인데 고장 +0.7012 / 저하 -0.3897 / 정상 -0.5530. 그룹 평균이 사다리처럼
#   같이 올라가서(정상 -> 저하 -> 고장) 전체로 재면 강한 + 가 나온 거야. 부호가 다른지는 곱이 0 보다 작은지로 봐.

# 8-1. 거꾸로 - 전체로는 약한데 쪼개면 둘 다 강함
print("온도-압력 전체: %+.4f" % hyd["온도"].corr(hyd["압력"]))
for name, part in hyd.groupby(LOAD):
    print("  %s %+.4f" % (name, part["온도"].corr(part["압력"])))
# [실제 화면]
#    온도-압력 전체: +0.2843
#      고부하 +0.8958
#      저부하 -0.9543
# [읽는 법] 전체 +0.2843(약함)인데 고부하 +0.8958, 저부하 -0.9543 로 둘 다 강해.
#   그래서 상관계수를 재면 범주 열로 쪼개서 한 번 더 재.


# =====================================================================
# 9. 통합 리포트 - 집계 + 그룹별 상관 + 기준표, CSV 로 저장  (실습 ③ 이 이 모양을 써)
# =====================================================================
# 기준표 붙이기: 05단원 merge 그대로. 붙인 뒤엔 줄 수부터 세.
hyd_ref = hyd.merge(std_tbl, on=STATE, how="left")
print("붙이기 전", hyd.shape, "-> 뒤", hyd_ref.shape, "/ 줄 수 그대로:", len(hyd) == len(hyd_ref))
print(hyd_ref[[STATE, "담당팀"]].drop_duplicates().to_string(index=False))   # 똑같은 줄은 한 번만
# [실제 화면]
#    붙이기 전 (120, 8) -> 뒤 (120, 12) / 줄 수 그대로: True
#    냉각기상태  담당팀
#       고장 보전2팀
#       저하 보전1팀
#       정상 보전1팀

state_sum = hyd.groupby(STATE).agg(
    줄수=("온도", "count"), 온도평균=("온도", "mean"), 온도퍼짐=("온도", "std")).round(3)
state_sum["온도진동상관"] = [
    float(hyd.loc[hyd[STATE] == n, "온도"].corr(hyd.loc[hyd[STATE] == n, "진동"]).round(4))
    for n in state_sum.index]
state_sum["전체상관"] = whole_r
state_sum["부호뒤집힘"] = state_sum["온도진동상관"] * whole_r < 0


def verdict(row):
    """리포트 한 줄 -> 검토의견. 위에서부터 처음 맞는 조건 하나. 기준(20줄·퍼짐 2.0)은 연습용"""
    if row["줄수"] < 20:
        return "표본 부족 - 해석 보류"
    if row["부호뒤집힘"]:
        return "전체 상관과 부호 반대 - 그룹별로 해석"
    if row["온도퍼짐"] >= 2.0:
        return "퍼짐 큼 - 평균만으로 판단 금지"
    return "안정 - 평균으로 요약 가능"


state_sum["검토의견"] = [verdict(row) for _, row in state_sum.iterrows()]   # iterrows = (인덱스, 줄) 하나씩
print(state_sum.to_string())
state_sum.to_csv(os.path.join(OUT, "상태별_집계.csv"), encoding="utf-8-sig")   # 상태가 인덱스라 index 같이 저장
check = pd.read_csv(os.path.join(OUT, "상태별_집계.csv"), encoding="utf-8-sig")
print("다시 읽은 크기:", check.shape, "/ 첫 열:", check.columns[0])
# [실제 화면]
#           줄수    온도평균   온도퍼짐  온도진동상관    전체상관  부호뒤집힘                    검토의견
#    냉각기상태
#    고장     40  54.668  3.760  0.7012  0.9308  False      퍼짐 큼 - 평균만으로 판단 금지
#    저하     40  45.465  1.465 -0.3897  0.9308   True  전체 상관과 부호 반대 - 그룹별로 해석
#    정상     40  35.885  0.356 -0.5530  0.9308   True  전체 상관과 부호 반대 - 그룹별로 해석
#    다시 읽은 크기: (3, 8) / 첫 열: 냉각기상태
# [읽는 법] 검토의견 열이 "이 숫자를 어떻게 다뤄야 하나" 를 한 줄로 적어 줘. 열 이름(줄수·온도퍼짐)이
#   verdict 안의 이름과 다르면 KeyError 가 나.
#   상태가 인덱스라서 index=False 를 주면 그룹 이름이 사라져. 다시 읽으면 열이 하나 늘어
#   보이는 건(7열 -> 8열) 인덱스였던 냉각기상태가 보통 열로 돌아온 거야.


# =====================================================================
# 자주 하는 실수 - 정리
# =====================================================================
# - value_counts 를 빈 칸 확인 없이 -> 합계 117, 비율도 117 로 나눈 값 (1-1). 먼저 dropna=False.
# - 평균만 보고 "두 그룹은 같다" -> 진동 평균 0.602 vs 0.629 인데 퍼짐 2.68배 (4-1). count·std 같이.
# - 줄 수 적은 칸의 평균 믿기 -> 저하 x 고부하 44.07 은 3줄짜리 (5-1). count 를 같은 표에, where 로 가리기.
# - 상관 0 이면 관계 없다고 쓰기 -> y = x² 도 0.0 (7-3). 그림으로 확인.
# - 글자 열 섞인 표에 corr -> ValueError, numeric_only=True 면 글자 열이 조용히 빠짐 (7-1).
# - 그 밖에: crosstab 괄호에 열 이름 글자 -> ValueError (2번), corr 괄호에 글자 -> TypeError (7번).
#   둘 다 hyd["열"] 처럼 열 자체를 넣어. 반올림 1.0 이 진짜 1 은 아니야 (7-2).


# =====================================================================
# 명령어 치트시트
# =====================================================================
#  df.select_dtypes("number")               숫자 열만 고른 표 (.columns.tolist() 로 이름 목록)
#  s.value_counts()                         값마다 개수 (빈 칸 안 셈)
#    normalize=True / ascending=True        비율로 / 적은 것부터
#    sort=False / dropna=False              처음 나온 순서 / 빈 칸까지 세기
#  .sort_index()                            인덱스(이름) 순으로
#  pd.cut(s, bins=[...], labels=[...])      숫자를 구간으로 (범위 밖은 NaN)
#  pd.crosstab(a, b)                        두 범주 교차표 (열 자체를 넣기)
#    margins=True, margins_name="합계"      합계 줄·열 (기본 이름 All)
#    normalize="index"                      행마다 비율 ("columns" 면 세로)
#  df.groupby(키)[열].mean()                그룹별 평균 (계산 붙여야 숫자 나옴)
#  df.groupby(키).size()                    그룹 줄 수
#  df.groupby(키)[열].count()               값 있는 칸 수 (평균의 분모)
#  .ngroups / .groups / .get_group("고장")  그룹 수 / 그룹 이름 / 한 그룹만
#  .agg(["count", "mean", "std"])           여러 통계 한 번에
#  .agg({"열": [...]})                      열마다 다른 통계 (머리 2층)
#  .agg(이름=("열", "통계"))                이름 붙인 집계 (보고서용)
#  .idxmax() / .idxmin()                    최대 / 최소 값의 이름
#  groupby([키1, 키2]) + .unstack()         두 기준 묶기 -> 뒤쪽 기준을 가로로
#  df.pivot_table(index=, columns=, values=, aggfunc=)   가로세로 통계표 (aggfunc 리스트도 돼)
#  .where(조건)                             조건 맞는 칸만 남김, 나머지 NaN
#  .transform("mean")                       그룹 통계를 줄마다 (길이가 원래 표와 같아)
#  .fillna(값 또는 열)                      빈 칸 채우기 (07단원)
#  .abs()                                   절댓값
#  a.corr(b)                                두 열의 상관계수 (괄호에 열 자체)
#  df.corr(numeric_only=True)               상관 행렬 (글자 열은 조용히 빠짐)
#  .T / .to_numpy().diagonal() / .all()     전치 / 대각선 값 / 전부 참인가
#  df.drop_duplicates()                     똑같은 줄은 한 번만 (08단원)
#  df.iterrows()                            한 줄씩 (인덱스, 줄). for _, row in ...
#  sorted(..., key=lambda t: -abs(t[2]))    절댓값 큰 순 정렬


# =====================================================================
# 연습문제 길잡이
# =====================================================================
# 이 단원 문제: 실습\데이터분석_문제\문제\06_그룹집계와_상관관계_문제.py
#
# 실습 ① 검사 표로 빈도표와 그룹 집계표 만들기
#   검사 표(qc, 200줄)로 검사결과 빈도·비율, 온도 구간 x 검사결과 교차표, 검사결과별 이름 붙인 집계표,
#   줄 수 20 미만인 그룹 찾기, 두 그룹 온도평균 차이.
#   - 힌트: 유압 표로 한 걸 표와 묶는 열만 바꿔서 다시 하는 거야. 비율은 value_counts 손잡이,
#     집계표는 4번의 이름 붙이는 모양.
#   - 힌트: 집계표도 그냥 표라서 .loc[조건] 으로 거를 수 있어. 걸린 그룹 숫자를 그대로
#     보고서에 써도 될지는 3-1·5-1 을 떠올려.
#
# 실습 ② 검사 표에서 그룹별 상관 비교하기
#   압력-냉각출력, 온도-압력 두 쌍의 상관을 전체로 한 번, 검사결과별로 한 번 재고 부호가 뒤집히는 그룹 찾기.
#   - 힌트: 8번의 for 문을 표(qc)와 기준("검사결과")만 바꿔서. 쌍이 두 개라 for 문을 한 겹 더.
#   - 힌트: "부호가 다르다" 는 두 수를 곱해서 0 보다 작은지. 12줄로 잰 상관을 믿어도 될지도 생각해 봐.
#
# 실습 ③ 검사 표로 통합 리포트 만들어 저장하기
#   검사결과별 집계 + 그룹별 압력-냉각출력 상관 + 전체상관 + 부호뒤집힘 + verdict 검토의견을 한 표로,
#   CSV 저장 후 다시 읽어 확인.
#   - 힌트: 9번 코드와 같은데 표·기준·상관 쌍·파일 이름만 달라. 기준표 merge 는 없어.
#     열 이름(줄수·온도퍼짐)을 문제대로 맞춰야 verdict 가 KeyError 를 안 내.
#   - 힌트: 검사결과가 인덱스라서 index=False 를 주면 그룹 이름이 사라져. 다시 읽었을 때
#     열이 하나 늘어나는 이유도 이거야.


# =====================================================================
# 한 줄 정리
# =====================================================================
# - 묶어서 낸 숫자는 분모(count)와 퍼짐(std)을 같이 읽어. 줄 수 적은 칸은 가려.
# - 상관계수는 직선 관계만 재고, 인과가 아니야. 0 이어도 관계가 있을 수 있어.
# - 상관을 재면 범주 열로 쪼개서 한 번 더 재. 같은 120줄도 +0.9308 이 -0.5530 이 돼.
