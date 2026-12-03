# =====================================================================
#  07단원 결측치 5문제 -- 정답
# =====================================================================
#  문제마다 「# [7-N]」 머리줄 아래가 그 문제의 정답입니다.
#  함수 이름·인자는 지문대로입니다. 다른 변수 이름은 한 예입니다.
#  7-5 를 돌리면 실습/데이터분석_문제/outputs 폴더에 csv 파일이 하나 생깁니다.
# =====================================================================

import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data"))
# 위 두 줄은 문제 파일과 같습니다. 저장소의 data 폴더를 작업 폴더로 잡아 줍니다.

import pandas as pd

OUT = "../실습/데이터분석_문제/outputs/"
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv("15_사출성형_공정.csv", encoding="utf-8-sig")
RULES = {"배럴온도": [999], "사출압력": [0], "스크루속도": [-999]}
# 여기까지 문제 파일에 이미 써 둔 것입니다.


# [7-1] (1/5) 공정 표 빈 칸 세기
gaps = df.isna().sum()
print(f"표 크기 {df.shape} / 전체 빈 칸 {int(gaps.sum())}개")
print(gaps[gaps >= 60])
bad_rows = int(df.isna().any(axis=1).sum())
print(f"빈 칸이 하나라도 있는 줄 {bad_rows} / {len(df)}")
print()


# [7-2] (2/5) 숨은 빈 칸과 평균의 분모
raw = pd.read_csv("15_사출성형_로그.csv", encoding="utf-8-sig")
log = pd.read_csv("15_사출성형_로그.csv", encoding="utf-8-sig", na_values=RULES)
print(f"빈 칸 {int(raw.isna().sum().sum())}개 -> 규칙 넣고 {int(log.isna().sum().sum())}개")
print(f"스크루속도 줄 수 {len(log)} / 값 든 칸 {raw['스크루속도'].count()} -> {log['스크루속도'].count()}")
print(f"스크루속도 평균 {raw['스크루속도'].mean():.2f} -> {log['스크루속도'].mean():.2f}")
print(f"mean(skipna=False) {log['스크루속도'].mean(skipna=False)}")
print()


# [7-3] (3/5) dropna 로 지우면 무엇이 남나
print(f"dropna()          {df.dropna().shape}")
print(f"dropna(thresh=20) {df.dropna(thresh=20).shape}")
print(f"dropna(subset)    {df.dropna(subset=['감압시간']).shape}")
print(f"불량 비율 {df['불량여부'].mean() * 100:.1f}% -> dropna() 뒤 {df.dropna()['불량여부'].mean() * 100:.1f}%")
print()


# [7-4] (4/5) 무엇으로 채우나 -- 최대사출압
press = df["최대사출압"]
mask = press.isna()
print(f"빈 칸 {mask.sum()}개 / 표준편차 {press.std():.3f}")
print(f"평균으로 채움   -> 표준편차 {press.fillna(press.mean()).std():.3f}")
print(f"중앙값으로 채움 -> 표준편차 {press.fillna(press.median()).std():.3f}")
print(f"ffill(limit=1) 뒤 남은 빈 칸 {press.ffill(limit=1).isna().sum()}개")
print()


# [7-5] (5/5) 로그 표 정리 기록 -- 종합
NUMS = ["배럴온도", "사출압력", "스크루속도"]
log = pd.read_csv("15_사출성형_로그.csv", encoding="utf-8-sig", na_values=RULES)
print(f"규칙 넣고 읽은 빈 칸 {int(log.isna().sum().sum())}개")
rows = log.dropna(subset=["사출기"])
print(f"사출기 빈 줄 삭제 {len(log)}줄 -> {len(rows)}줄")
clean = rows.copy()
filled = 0
for col in NUMS:
    filled += int(clean[col].isna().sum())
    clean[col] = clean[col].fillna(clean[col].median())
print(f"중앙값으로 채운 칸 {filled}개 / 남은 빈 칸 {int(clean.isna().sum().sum())}개")
clean.to_csv(OUT + "7-5_로그_정리.csv", encoding="utf-8-sig", index=False)
back = pd.read_csv(OUT + "7-5_로그_정리.csv", encoding="utf-8-sig")
print(f"저장한 파일 {back.shape}")
