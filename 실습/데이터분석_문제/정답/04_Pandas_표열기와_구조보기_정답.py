# =====================================================================
#  04단원 Pandas 표 열기와 구조 보기 5문제 -- 정답
# =====================================================================
#  문제마다 「# [4-N]」 머리줄 아래가 그 문제의 정답입니다.
#  변수 이름은 한 예입니다. 출력이 칸과 같으면 이름은 달라도 됩니다.
# =====================================================================

import os
import pandas as pd

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data"))
# 위 줄은 문제 파일과 같습니다. 저장소 맨 위 data 폴더를 작업 폴더로 잡아 줍니다.


# [4-1] (1/5) 다이캐스팅 샷 기록 첫인상
shot = pd.read_csv("13_diecasting_shot.csv", encoding="utf-8-sig")
print("모양:", shot.shape)
print("열 이름:", list(shot.columns))
print()


# [4-2] (2/5) 세미콜론 파일 제대로 읽기
wrong = pd.read_csv("12_metro_compressor_semicolon.csv", encoding="utf-8-sig")
print("그냥 읽은 모양:", wrong.shape)
semi = pd.read_csv("12_metro_compressor_semicolon.csv", encoding="utf-8-sig", sep=";",
                   usecols=["측정시각", "오일온도", "가동상태"], index_col="측정시각")
print("고쳐 읽은 모양:", semi.shape)
print("열 이름:", list(semi.columns))
print()


# [4-3] (3/5) 측정시각을 날짜로 읽고 구조 보기
comp = pd.read_csv("12_metro_compressor.csv", encoding="utf-8-sig",
                   usecols=["측정시각", "오일온도", "가동상태"], parse_dates=["측정시각"])
print("기간:", comp["측정시각"].max() - comp["측정시각"].min())
comp.info()
print()


# [4-4] (4/5) 모터전류 평균이 중앙값의 51배
comp = pd.read_csv("12_metro_compressor.csv", encoding="utf-8-sig")
amp = comp["모터전류"]
print("평균:", round(amp.mean(), 4), "/ 중앙값:", amp.median())
print("가동 평균:", round(amp[comp["가동상태"] == "가동"].mean(), 4))
print("정지 평균:", round(amp[comp["가동상태"] == "정지"].mean(), 4))
print(comp["가동상태"].value_counts())
print()


# [4-5] (5/5) 작은 표 30줄로 미리 점검 -- 종합
small = pd.read_csv("12_metro_small.csv", encoding="utf-8-sig", parse_dates=["측정시각"])
print("모양:", small.shape)
print("기간:", small["측정시각"].max() - small["측정시각"].min())
print("모터전류 평균:", round(small["모터전류"].mean(), 4), "/ 중앙값:", small["모터전류"].median())
print(small["가동상태"].value_counts())
