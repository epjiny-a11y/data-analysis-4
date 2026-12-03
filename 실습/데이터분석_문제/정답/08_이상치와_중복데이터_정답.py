# =====================================================================
#  08단원 이상치와 중복데이터 5문제 -- 정답
# =====================================================================
#  문제마다 「# [8-N]」 머리줄 아래가 그 문제의 정답입니다.
#  함수 이름·인자는 지문대로입니다. 다른 변수 이름은 한 예입니다.
#  8-5 를 돌리면 실습/데이터분석_문제/outputs 폴더에 csv 파일이 하나 생깁니다.
# =====================================================================

import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data"))
# 위 두 줄은 문제 파일과 같습니다. 저장소의 data 폴더를 작업 폴더로 잡아 줍니다.

import pandas as pd

OUT = "../실습/데이터분석_문제/outputs/"
os.makedirs(OUT, exist_ok=True)

cast = pd.read_csv("16_diecasting.csv", encoding="utf-8-sig")
cyl = cast["실린더압력"]
# 여기까지 문제 파일에 이미 써 둔 것입니다.


# [8-1] (1/5) 실린더압력의 IQR 경계
q1 = cyl.quantile(0.25)
q3 = cyl.quantile(0.75)
iqr = q3 - q1
low = q1 - 1.5 * iqr
high = q3 + 1.5 * iqr
far = (cyl < low) | (cyl > high)
print(f"Q1 {q1} / Q3 {q3} / IQR {iqr}")
print(f"경계 {low} ~ {high}")
print(f"경계 밖 {far.sum()}개 (값 든 칸 {cyl.count()}개 중)")
print()


# 문제 파일에 이미 써 둔 함수입니다 (8-1 계산을 함수로 묶은 것).
def iqr_far(s):
    q1 = s.quantile(0.25)
    q3 = s.quantile(0.75)
    iqr = q3 - q1
    return (s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)


# [8-2] (2/5) Z-score 와 IQR 이 엇갈리는 비스킷두께
bis = cast["비스킷두께"]
z = (bis - bis.mean()) / bis.std()
far_z = z.abs() > 3
print(f"평균 {bis.mean():.2f} / 표준편차 {bis.std():.2f}")
print(f"Z밖 {far_z.sum()}개: {bis[far_z].tolist()}")
print(f"IQR밖 {iqr_far(bis).sum()}개: {bis[iqr_far(bis)].tolist()}")
print()


# [8-3] (3/5) 경계 밖 실린더압력 -- 처리 방법 비교
far = iqr_far(cyl)
print(pd.crosstab(far, cast["상태"]))
kept = cast.loc[~far]
print(f"지우기: 상태 1 {(cast['상태'] == 1).sum()}줄 -> {(kept['상태'] == 1).sum()}줄")
squeezed = cyl.clip(lower=low, upper=high)
changed = (cyl != squeezed) & cyl.notna()
print(f"clip: 바뀐 칸 {changed.sum()}개 / 평균 {cyl.mean():.2f} -> {squeezed.mean():.2f}")
blanked = cyl.mask(far)
print(f"빈 칸으로: 빈 칸 {cyl.isna().sum()}개 -> {blanked.isna().sum()}개")
print()


# [8-4] (4/5) 중복은 무엇을 기준으로 세나
MEAS = ["실린더압력", "주조압력", "사이클타임", "비스킷두께", "형체력"]
print(f"duplicated() {cast.duplicated().sum()}줄 / keep=False {cast.duplicated(keep=False).sum()}줄")
print(f"drop_duplicates() 뒤 {cast.drop_duplicates().shape}")
print(f"subset=['샷'] {cast.duplicated(subset=['샷']).sum()}줄 / subset=MEAS {cast.duplicated(subset=MEAS).sum()}줄")
for k in ["first", "last"]:
    left = cast.drop_duplicates(subset=MEAS, keep=k)
    print(f"keep='{k}': {len(left)}줄 / 상태 1 {(left['상태'] == 1).sum()}줄")
print()


# [8-5] (5/5) 용접 표 이상치 후보 표시 -- 종합
WELD_MEAS = ["용접전압", "용접전류", "통전전압", "통전전류", "가압력"]
weld = pd.read_csv("16_welding.csv", encoding="utf-8-sig")
uniq = weld.drop_duplicates()
print(f"원본 {len(weld)}줄 -> 중복 제거 {len(uniq)}줄")
any_far = pd.Series(False, index=uniq.index)
for col in WELD_MEAS:
    any_far = any_far | iqr_far(uniq[col])
print(f"한 열이라도 경계 밖 {any_far.sum()}줄")
flagged = uniq.copy()
flagged["경계밖"] = any_far
print(pd.crosstab(flagged["경계밖"], flagged["판정"]))
flagged.to_csv(OUT + "8-5_용접_후보표시.csv", encoding="utf-8-sig", index=False)
back = pd.read_csv(OUT + "8-5_용접_후보표시.csv", encoding="utf-8-sig")
print(f"저장한 파일 {back.shape}")
