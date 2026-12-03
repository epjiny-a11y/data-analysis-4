# =====================================================================
#  06단원 그룹 집계와 상관관계 5문제 -- 정답
# =====================================================================
#  문제마다 「# [6-N]」 머리줄 아래가 그 문제의 정답입니다.
#  변수 이름은 한 예입니다. 출력이 칸과 같으면 이름은 달라도 됩니다.
# =====================================================================

import os
import pandas as pd

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data"))
# 위 줄은 문제 파일과 같습니다. 저장소 맨 위 data 폴더를 작업 폴더로 잡아 줍니다.


# [6-1] (1/5) 온도를 구간으로 잘라 상태와 교차표 만들기
hyd = pd.read_csv("14_hydraulic.csv", encoding="utf-8-sig")
temp_label = pd.cut(hyd["온도"], bins=[30, 40, 50, 60], labels=["낮음", "보통", "높음"])
print(pd.crosstab(temp_label, hyd["냉각기상태"]))
print()


# [6-2] (2/5) 냉각기 상태별 온도 평균
hyd = pd.read_csv("14_hydraulic.csv", encoding="utf-8-sig")
state_temp = hyd.groupby("냉각기상태")["온도"].mean().round(3)
print(state_temp)
print("고장 - 정상:", round(state_temp["고장"] - state_temp["정상"], 3))
print()


# [6-3] (3/5) 보고서용 집계표
hyd = pd.read_csv("14_hydraulic.csv", encoding="utf-8-sig")
report = hyd.groupby("냉각기상태").agg(
    줄수=("온도", "count"), 온도평균=("온도", "mean"), 온도퍼짐=("온도", "std")).round(3)
print(report)
print("온도 퍼짐이 가장 큰 상태:", report["온도퍼짐"].idxmax())
print()


# [6-4] (4/5) 온도와 진동, 쪼개면 부호가 뒤집힌다
hyd = pd.read_csv("14_hydraulic.csv", encoding="utf-8-sig")
print("전체:", round(hyd["온도"].corr(hyd["진동"]), 4))
for name, part in hyd.groupby("냉각기상태"):
    print(name, round(part["온도"].corr(part["진동"]), 4))
print()


# [6-5] (5/5) 검사결과별로 묶고 상관 다시 재기 -- 종합
qc = pd.read_csv("14_hydraulic_qc.csv", encoding="utf-8-sig")
qc_report = qc.groupby("검사결과").agg(줄수=("온도", "count"), 온도평균=("온도", "mean")).round(3)
print(qc_report)
print("전체:", round(qc["압력"].corr(qc["냉각출력"]), 4))
for name, part in qc.groupby("검사결과"):
    print(name, round(part["압력"].corr(part["냉각출력"]), 4))
