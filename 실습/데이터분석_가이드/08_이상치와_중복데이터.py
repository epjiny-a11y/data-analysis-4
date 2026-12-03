# =====================================================================
#  08. 이상치와 중복 데이터  (교재 16단원)
# =====================================================================
#  한 줄 요약: IQR 경계로 '멀리 있는 값'(이상치 후보)을 찾고,
#             처리 방법 네 가지와 중복 제거를 숫자로 비교하는 단원이야.
#  왜 배워?: 주조 표의 사이클타임은 대부분 20~37인데 한 줄이 6170이야. 이 값 하나 때문에
#            평균이 64.75로 뛰어. 그런데 6170을 그냥 지웠다간 정작 찾고 싶던 '이상' 라벨 줄까지 날아가.
#            기억할 문장: "이상치는 틀린 값이 아니라 멀리 있는 값이다."
#            고장 신호인지 측정 오류인지는 숫자만으로 몰라. 그래서 경계 밖 값은 '불량' 이 아니라 '확인할 후보'.
#  보는 법: 위에서부터 읽으면서 py 08_이상치와_중복데이터.py 로 돌려 봐. 섹션마다 [실제 화면] 이랑 비교해.
#  이 파일에서 할 것:
#    1) 빈 칸 · 센티넬 · 이상치는 다르다   2) 사분위수(Q1·Q2·Q3)
#    3) 분모가 조용히 줄어든다            4) IQR 과 경계 두 개
#    5) 경계 밖 != 불량 (가장 중요)       6) Z-score 는 큰 값 하나에 흔들린다
#    7) 처리 방법 네 가지                 8) 중복 - duplicated 와 drop_duplicates
#    끝) 명령어 치트시트 / 연습문제 길잡이 / 한 줄 정리
# =====================================================================

import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))   # 이 파일이 있는 폴더
DATA = os.path.join(HERE, "..", "..", "data")         # 저장소 맨 위의 data 폴더
os.chdir(DATA)   # 이제 pd.read_csv("17_열처리.csv") 처럼 파일 이름만 써도 돼

# 결과 CSV 저장 폴더 (원본 data 폴더는 읽기만 해)
OUT = os.path.join(HERE, "outputs", "결과")
os.makedirs(OUT, exist_ok=True)

MEAS = ["실린더압력", "주조압력", "사이클타임", "비스킷두께", "형체력"]   # 주조 표 측정 5열
WELD_MEAS = ["용접전압", "용접전류", "통전전압", "통전전류", "가압력"]    # 용접 표 측정 5열
LABEL = "상태"        # 주조 라벨: 0=정상 1=이상. 고치지 않는 열
WELD_LABEL = "판정"   # 용접 라벨: 1=정상 0=불량. 뜻이 반대야!

cast = pd.read_csv("16_diecasting.csv", encoding="utf-8-sig")   # 주조(다이캐스팅) 표
weld = pd.read_csv("16_welding.csv", encoding="utf-8-sig")      # 용접 표 (빈 칸 없음)
print("주조", cast.shape, " 용접", weld.shape)
print("주조 빈 칸:", int(cast.isna().sum().sum()), " 용접 빈 칸:", int(weld.isna().sum().sum()))
print("샷 번호 종류:", cast["샷"].nunique(), "/ 줄 수:", len(cast))
print(f"사이클타임 평균: {cast['사이클타임'].mean():.2f}")
# [실제 화면]
#    주조 (202, 7)  용접 (162, 6)
#    주조 빈 칸: 70  용접 빈 칸: 0
#    샷 번호 종류: 200 / 줄 수: 202
#    사이클타임 평균: 64.75
# [읽는 법] 샷 번호는 200종류인데 줄은 202. nunique() 가 줄 수보다 작으면 중복을 의심해(8번에서 확인).
# ^^ 여기까지 치고 실행


# =====================================================================
# 1. 빈 칸 · 센티넬 · 이상치는 다르다
# =====================================================================
#   빈 칸(결측) : 아무것도 안 적혀 있음                   -> isna()
#   센티넬      : '모름' 을 999 같은 숫자로 적어 둔 것     -> 약속값을 알아야 셈
#   이상치      : 진짜 측정값인데 다른 값들에서 멂          -> 경계로 셈
# 순서는 센티넬 먼저, 이상치는 그다음. 먼저 양 끝을 눈으로 봐.
print(cast.nlargest(5, "사이클타임")[["샷", "사이클타임", LABEL]].to_string(index=False))
print()
print(cast.nsmallest(3, "사이클타임")[["샷", "사이클타임", LABEL]].to_string(index=False))
print()
for suspect in (999, -999, 0):
    hit = int((cast[MEAS] == suspect).sum().sum())
    print(f"측정 5열에 {suspect} 이 적힌 칸: {hit} 개")
print("측정 5열의 빈 칸:", int(cast[MEAS].isna().sum().sum()), "개")
# [실제 화면]
#      샷  사이클타임  상태
#    200 6170.0   1
#    181  652.3   1
#    147  125.9   0
#    182   93.1   1
#    191   91.2   1
#
#     샷  사이클타임  상태
#     4   20.6   0
#     5   20.6   0
#     6   20.6   0
#
#    측정 5열에 999 이 적힌 칸: 0 개
#    측정 5열에 -999 이 적힌 칸: 0 개
#    측정 5열에 0 이 적힌 칸: 0 개
#    측정 5열의 빈 칸: 70 개
# [읽는 법] 999 · -999 · 0 모두 0개. 그러니까 6170 은 센티넬이 아니라 '그렇게 기록된 값' 이야.
# ^^ 여기까지 치고 실행


# =====================================================================
# 2. 사분위수 (Q1 · Q2 · Q3)
# =====================================================================
# 사분위수(quartile) = 값을 작은 순으로 세우고 네 토막 낸 세 지점.
# Q1 = 25% 자리, Q2 = 50% 자리(= 중앙값), Q3 = 75% 자리. describe() 의 25%·50%·75% 줄이 바로 이거야.
cycle = cast["사이클타임"]
print(cycle.describe().round(3).to_string())
print()
print(cycle.quantile([0.25, 0.50, 0.75]).to_string())
print()
# 사분위수는 '자리' 로 계산해서 데이터에 없는 숫자일 수 있어.
press = cast["실린더압력"].dropna().sort_values(kind="stable").reset_index(drop=True)
q1p = cast["실린더압력"].quantile(0.25)
print("실린더압력 Q1:", q1p, " 이 값이 적힌 칸:", int((cast["실린더압력"] == q1p).sum()))
print("작은 순 46번째·47번째 값(0부터):", press.iloc[46], press.iloc[47])
# [실제 화면]
#    count     188.000
#    mean       64.750
#    std       450.131
#    min        20.600
#    25%        20.800
#    50%        22.600
#    75%        35.925
#    max      6170.000
#
#    0.25    20.800
#    0.50    22.600
#    0.75    35.925
#
#    실린더압력 Q1: 215.75  이 값이 적힌 칸: 0
#    작은 순 46번째·47번째 값(0부터): 215.0 216.0
# [읽는 법] 평균(64.75)과 중앙값(22.6)이 세 배 가까이 달라. 큰 값 하나가 평균만 끌고 간 거야.
#   215.75 는 215.0 과 216.0 사이를 계산한 값이라 표에는 한 칸도 없어.
#   sort_values(kind="stable") = 같은 값은 원래 순서 유지, reset_index(drop=True) = 줄 번호를 0부터 새로.
# ^^ 여기까지 치고 실행


# =====================================================================
# 3. 분모가 조용히 줄어든다
# =====================================================================
# 빈 칸이 있으면 판다스는 경고 없이 빼고 계산해 (07단원이랑 같은 얘기).
print("줄 수:", len(cast), " 사이클타임 유효:", int(cycle.count()), " 빈 칸:", int(cycle.isna().sum()))
wrong = cycle.fillna(0)   # 일부러 틀리게: 빈 칸을 0으로
print("중앙값:", cycle.quantile(0.50), "-> 0으로 채우면", wrong.quantile(0.50))
# [실제 화면]
#    줄 수: 202  사이클타임 유효: 188  빈 칸: 14
#    중앙값: 22.6 -> 0으로 채우면 21.35
# [읽는 법] 202줄인데 사분위수는 188개로 계산됐어. 0으로 채우면 중앙값이 22.6 -> 21.35 로 밀려.
#   빈 칸을 0 이나 999 로 채우고 계산하면 안 돼.
# ^^ 여기까지 치고 실행


# =====================================================================
# 4. IQR 과 경계 두 개
# =====================================================================
# IQR(Inter Quartile Range) = Q3 - Q1, '가운데 절반의 폭'. 여기서 경계 두 개를 만들고 그 밖이 후보야.
# 1.5 는 증명된 숫자가 아니라 관례야. 보고서에 "IQR 1.5배 기준" 처럼 배수를 꼭 적어.
q1 = cycle.quantile(0.25)
q3 = cycle.quantile(0.75)
iqr = q3 - q1
low = q1 - 1.5 * iqr
high = q3 + 1.5 * iqr
far = (cycle < low) | (cycle > high)   # 경계 밖 참거짓. 빈 칸은 비교가 전부 False 라 False
print("IQR:", round(iqr, 4), " 경계:", round(low, 4), "~", round(high, 4))
print("경계 밖:", int(far.sum()), "개  (위쪽", int((cycle > high).sum()), "/ 아래쪽", int((cycle < low).sum()), ")")
print()
print(cast.loc[far, ["샷", "사이클타임", LABEL]].to_string(index=False))
print("경계 안 값의 범위:", cycle[~far].min(), "~", cycle[~far].max())   # ~far = 경계 안 + 빈 칸
# [실제 화면]
#    IQR: 15.125  경계: -1.8875 ~ 58.6125
#    경계 밖: 6 개  (위쪽 6 / 아래쪽 0 )
#
#      샷  사이클타임  상태
#    147  125.9   0
#    181  652.3   1
#    182   93.1   1
#    191   91.2   1
#    196   76.3   1
#    200 6170.0   1
#    경계 안 값의 범위: 20.6 ~ 37.0
# [읽는 법] 개수만 보지 말고 줄을 꺼내 봐. 76.3 은 경계를 겨우 넘었고 6170 은 100배가 넘는데,
#   둘 다 같은 '경계 밖' 이야.
# ^^ 여기까지 치고 실행

# --- 자주 하는 실수: Q1·Q3 을 먼저 반올림하고 경계 계산 ---
rq1, rq3 = round(q1, 2), round(q3, 2)   # 35.925 -> 35.92
print("반올림 먼저:", round(rq3 + 1.5 * (rq3 - rq1), 4), "  원래 숫자로:", round(high, 4))
# [실제 화면]
#    반올림 먼저: 58.6   원래 숫자로: 58.6125
# [읽는 법] 위 경계가 58.6125 가 아니라 58.6 이 돼. 경계 근처 값이 있으면 판정이 바뀌어.
#   계산은 원래 숫자로, 반올림은 보여 줄 때만.
# ^^ 여기까지 치고 실행


# =====================================================================
# 5. 경계 밖 != 불량  (이 단원에서 가장 중요)
# =====================================================================
# 교차표(crosstab) = 두 분류를 가로·세로로 놓고 겹치는 칸마다 줄 수를 센 표.
# 빈 칸 줄은 '미측정' 으로 따로 둬. '경계 안' 에 섞으면 정상처럼 보여.
zone = pd.Series("경계 안", index=cast.index, name="IQR분류")
zone[cycle.isna()] = "미측정"
zone[far] = "경계 밖"
print(pd.crosstab(zone, cast[LABEL]))
print()
print("상태 1 전체", int((cast[LABEL] == 1).sum()), "줄 중 경계 밖:", int((far & (cast[LABEL] == 1)).sum()), "줄")
print("경계 밖인데 상태 0:", cast.loc[far & (cast[LABEL] == 0), "샷"].tolist())
# [실제 화면]
#    상태       0   1
#    IQR분류         
#    경계 밖     1   5
#    경계 안   170  12
#    미측정     11   3
#
#    상태 1 전체 20 줄 중 경계 밖: 5 줄
#    경계 밖인데 상태 0: [147]
# [읽는 법] 상태 1(이상) 20줄 중 경계 밖은 5줄뿐. 경계 밖인데 정상인 줄(샷 147)도 1줄 있어.
#   IQR 은 '먼 값' 을 찾는 계산이지 불량을 찾는 계산이 아니야.
#   말할 수 있는 건 "샷 147은 경계 밖이고 상태 0으로 기록됨. 확인 필요" 까지.
#   "라벨이 틀렸다", "이 6줄이 불량이다" 는 말하면 안 돼. (자주 하는 실수)
# ^^ 여기까지 치고 실행

# 같은 규칙을 용접 표 통전전류에. (용접은 판정 0 이 불량)
wcur = weld["통전전류"]
wq1, wq3 = wcur.quantile(0.25), wcur.quantile(0.75)
wfar = (wcur < wq1 - 1.5 * (wq3 - wq1)) | (wcur > wq3 + 1.5 * (wq3 - wq1))
wzone = pd.Series("경계 안", index=weld.index, name="IQR분류")
wzone[wfar] = "경계 밖"
print(pd.crosstab(wzone, weld[WELD_LABEL]))
print("불량 값 범위:", wcur[weld[WELD_LABEL] == 0].min(), "~", wcur[weld[WELD_LABEL] == 0].max(),
      " 정상 값 범위:", wcur[weld[WELD_LABEL] == 1].min(), "~", wcur[weld[WELD_LABEL] == 1].max())
# [실제 화면]
#    판정      0    1
#    IQR분류         
#    경계 밖   20    4
#    경계 안    0  138
#    불량 값 범위: 3800 ~ 4500  정상 값 범위: 5948 ~ 6283
# [읽는 법] 용접에서는 불량 20줄이 전부 경계 밖이야. 불량 값이 정상 값과 안 겹치는 구간에 모여 있어서.
#   같은 규칙도 데이터에 따라 결과가 달라.
# ^^ 여기까지 치고 실행


# =====================================================================
# 6. Z-score 는 큰 값 하나에 흔들린다
# =====================================================================
# Z-score(표준점수) = (값 - 평균) / 표준편차. 보통 절댓값이 3 을 넘으면 멀다고 봐.
# 로버스트(robust) = 극단값에 잘 안 흔들리는 성질.
#   중앙값·사분위수·IQR 은 로버스트, 평균·표준편차·Z-score 는 아니야.
zscore = (cycle - cycle.mean()) / cycle.std()
print("표준편차:", round(cycle.std(), 2))
print("|Z| > 3:", int((zscore.abs() > 3).sum()), "개   IQR 경계 밖:", int(far.sum()), "개")
compare = cast.loc[far, ["샷", "사이클타임"]].copy()
compare["Z"] = zscore[far].round(3)
print(compare.to_string(index=False))
# [실제 화면]
#    표준편차: 450.13
#    |Z| > 3: 1 개   IQR 경계 밖: 6 개
#      샷  사이클타임      Z
#    147  125.9  0.136
#    181  652.3  1.305
#    182   93.1  0.063
#    191   91.2  0.059
#    196   76.3  0.026
#    200 6170.0 13.563
# [읽는 법] 6170 하나가 표준편차를 450 으로 키워서, 652.3 도 Z 가 1.3 밖에 안 나와. Z 는 1개만 잡았어.
# ^^ 여기까지 치고 실행


# =====================================================================
# 7. 처리 방법 네 가지 - 어느 쪽도 공짜가 아니야
# =====================================================================
marked = cast.copy()                           # ① 표시만 (사본에 열 추가)
marked["IQR분류"] = zone
kept = cast.loc[~far].copy()                   # ② 지우기 (라벨도 같이 사라짐)
squeezed = cycle.clip(lower=low, upper=high)   # ③ clip: 경계값으로 눌러 담기
blanked = cycle.mask(far)                      # ④ 빈 칸으로 바꾸기 (mask: 참인 자리를 NaN)
refilled = blanked.fillna(blanked.median())    #    그리고 채우기 -> 07단원 문제가 돌아옴

print("상태 1 남은 줄: ① 표시", int((marked[LABEL] == 1).sum()), " ② 지우기", int((kept[LABEL] == 1).sum()),
      " ③ clip", int((cast[LABEL] == 1).sum()), " ④ 빈칸후채움", int((cast[LABEL] == 1).sum()))
print("원본 cast 에 IQR분류 열이 생겼나:", "IQR분류" in cast.columns)
print()
print("clip 후 바뀐 칸을 != 로만 세면:", int((cycle != squeezed).sum()))
changed = (cycle != squeezed) & cycle.notna()   # 빈 칸은 빼고 세야 해
print("빈 칸을 빼고 세면           :", int(changed.sum()))
print("바뀐 값 (전 -> 후):", [(a, round(b, 4)) for a, b in zip(cycle[changed].tolist(), squeezed[changed].tolist())])
print("clip 이 만든 새 값:", [round(float(v), 4) for v in squeezed[changed].unique()])
print("where 는 mask 의 반대:", cycle.where(~far).equals(blanked))
# [실제 화면]
#    상태 1 남은 줄: ① 표시 20  ② 지우기 15  ③ clip 20  ④ 빈칸후채움 20
#    원본 cast 에 IQR분류 열이 생겼나: False
#
#    clip 후 바뀐 칸을 != 로만 세면: 20
#    빈 칸을 빼고 세면           : 6
#    바뀐 값 (전 -> 후): [(125.9, 58.6125), (652.3, 58.6125), (93.1, 58.6125), (91.2, 58.6125), (76.3, 58.6125), (6170.0, 58.6125)]
#    clip 이 만든 새 값: [58.6125]
#    where 는 mask 의 반대: True
# [읽는 법] != 로만 세면 20개 - NaN != NaN 이 True 라서 빈 칸 14개까지 세어 버려. 진짜 바뀐 건 6개.
#   clip 은 원래 없던 값 58.6125 를 6칸이나 만들고 원래 값(6170 등)을 잃어.
#   where(조건)은 조건이 거짓인 자리를 비워. 헷갈리면 mask 하나만 써.
# ^^ 여기까지 치고 실행

# 네 길을 한 표로. 딕셔너리 -> DataFrame 을 만들면 길이 열로 서니까 .T 로 행과 열을 바꿔.
ways = {"원본": cycle, "제거": cycle[~far], "clip": squeezed, "빈칸후채움": refilled}
summary = pd.DataFrame({
    name: {"유효": int(s.count()), "평균": round(s.mean(), 2), "중앙값": round(s.median(), 2),
           "표준편차": round(s.std(), 2), "최댓값": round(s.max(), 2)}
    for name, s in ways.items()
}).T
print(summary.to_string())
# [실제 화면]
#              유효     평균   중앙값    표준편차      최댓값
#    원본     188.0  64.75  22.6  450.13  6170.00
#    제거     182.0  27.28  22.5    7.15    37.00
#    clip   188.0  28.28  22.6    8.95    58.61
#    빈칸후채움  202.0  26.80  22.5    6.94    37.00
# [읽는 법] 중앙값은 네 길 모두 거의 그대로, 평균·표준편차·최댓값만 크게 움직여 (로버스트의 차이).
#   이 데이터에서는 ① 표시만 을 골라. 6줄이 오류인지 확인할 수 없고, 1줄은 라벨이 정상이라 판단이 안 돼.
# ^^ 여기까지 치고 실행

# 지우고 다시 경계를 계산하면 경계가 또 움직여. 반복 제거는 끝이 없어.
step = cycle.dropna()
for i in range(3):
    a, b = step.quantile(0.25), step.quantile(0.75)
    lo2, hi2 = a - 1.5 * (b - a), b + 1.5 * (b - a)
    out = (step < lo2) | (step > hi2)
    print(f"{i + 1}회차: 유효 {len(step)}  위 경계 {hi2:.4f}  경계 밖 {int(out.sum())}")
    step = step[~out]
# [실제 화면]
#    1회차: 유효 188  위 경계 58.6125  경계 밖 6
#    2회차: 유효 182  위 경계 58.4875  경계 밖 0
#    3회차: 유효 182  위 경계 58.4875  경계 밖 0
# [읽는 법] 지울 때마다 새 '경계 밖' 이 생기거나 경계가 바뀌어. 경계는 한 번 긋고 그 숫자를 적어 둬.
# ^^ 여기까지 치고 실행

# --- 자주 하는 실수: .copy() 없이 '사본' 만들기 ---
alias = cast                       # 이름만 하나 더 붙인 것. 같은 표야
alias["임시"] = 1
print("cast 에도 생겼나:", "임시" in cast.columns)
cast = cast.drop(columns="임시")    # 되돌려 놓기
# [실제 화면]
#    cast 에도 생겼나: True
# [읽는 법] marked = cast 처럼 쓰면 사본에 붙인 열이 원본에도 붙어. 경고도 안 나. 사본이 필요하면 .copy().
# ^^ 여기까지 치고 실행


# =====================================================================
# 8. 중복 - duplicated 와 drop_duplicates
# =====================================================================
# 중복(duplicate) = 내용이 같은 줄이 두 번 이상. duplicated() 는 '두 번째 줄부터' True 야.
#   subset : 어느 열이 같으면 같은 줄로 볼지   keep : 중복 중 어느 줄을 남길지("first" 기본/"last"/False)
print("duplicated()          :", int(cast.duplicated().sum()))
print("duplicated(keep=False):", int(cast.duplicated(keep=False).sum()))
print(cast[cast.duplicated(keep=False)].to_string())
print("drop_duplicates()     :", cast.drop_duplicates().shape)
print("샷 기준 중복           :", int(cast.duplicated(subset=["샷"]).sum()))
# [실제 화면]
#    duplicated()          : 2
#    duplicated(keep=False): 4
#          샷  실린더압력    주조압력  사이클타임  비스킷두께    형체력  상태
#    7     8  215.0  1038.0   20.9   11.0  258.0   0
#    88   89  235.0  1137.0   22.7   13.0  261.0   0
#    200   8  215.0  1038.0   20.9   11.0  258.0   0
#    201  89  235.0  1137.0   22.7   13.0  261.0   0
#    drop_duplicates()     : (200, 7)
#    샷 기준 중복           : 2
# [읽는 법] 짝이 2쌍이라 keep="first" 면 2줄, keep=False 면 짝까지 4줄. 지우면 200줄 = 샷 번호 종류 수.
#   샷(식별자, 줄을 구별하는 열)으로 세도 같은 2줄이야.
# ^^ 여기까지 치고 실행

# subset 을 측정 5열로 바꾸면?
goes = cast.duplicated(subset=MEAS)
blank_rows = cast[MEAS].isna().all(axis=1)    # 측정 5열이 전부 빈 줄
print("측정 5열 기준 중복:", int(goes.sum()))
print("  그중 빈 칸만 있는 줄:", int((goes & blank_rows).sum()))
print("  그중 샷까지 같은 진짜 중복:", int((goes & cast.duplicated(subset=["샷"])).sum()))
first_kept = cast.drop_duplicates(subset=MEAS, keep="first")
last_kept = cast.drop_duplicates(subset=MEAS, keep="last")
print("keep='first'", first_kept.shape, "상태1", int((first_kept[LABEL] == 1).sum()),
      "/ keep='last'", last_kept.shape, "상태1", int((last_kept[LABEL] == 1).sum()))
print("first 에만 남은 샷:", sorted(set(first_kept["샷"]) - set(last_kept["샷"])))
print("두 결과가 같은 표?:", first_kept.equals(last_kept))
# [실제 화면]
#    측정 5열 기준 중복: 18
#      그중 빈 칸만 있는 줄: 13
#      그중 샷까지 같은 진짜 중복: 2
#    keep='first' (184, 7) 상태1 17 / keep='last' (184, 7) 상태1 18
#    first 에만 남은 샷: [2, 95, 137, 169]
#    두 결과가 같은 표?: False
# [읽는 법] 2줄이 18줄로 늘었어. 그중 13줄은 빈 칸만 있는 줄이야(duplicated 는 NaN 끼리 '같다' 고 봐).
#   진짜 중복은 2줄뿐. keep 에 따라 남는 상태 1 이 17 대 18 로 달라져.
#   그래서 subset 은 식별자로 정하고(없으면 전체 열), keep 은 항상 적어. 지운 뒤엔 줄 수·라벨 분포 확인.
# ^^ 여기까지 치고 실행

# 실무 순서: 중복을 먼저 지우고 나서 경계를 계산해. 용접 표로 확인.
def iqr_report(frame, cols, label):
    """열마다 Q1·Q3·IQR·경계·경계밖 개수를 한 표로. label 은 '경계 밖 & 라벨 0' 을 세려고 받아."""
    rows = []
    for c in cols:
        s = frame[c]
        a, b = s.quantile(0.25), s.quantile(0.75)
        lo, hi = a - 1.5 * (b - a), b + 1.5 * (b - a)
        mark = (s < lo) | (s > hi)
        rows.append({"유효": int(s.count()), "빈칸": int(s.isna().sum()), "Q1": a, "Q3": b, "IQR": b - a,
                     "아래경계": lo, "위경계": hi, "경계밖": int(mark.sum()),
                     "경계밖_라벨0": int((mark & (frame[label] == 0)).sum())})
    return pd.DataFrame(rows, index=cols)


def any_far(frame, cols):
    """한 열이라도 경계 밖인 줄 (| 로 쌓음. & 로 쌓으면 '모든 열이 경계 밖' 이 돼)"""
    mark = pd.Series(False, index=frame.index)
    for c in cols:
        s = frame[c]
        a, b = s.quantile(0.25), s.quantile(0.75)
        mark = mark | (s < a - 1.5 * (b - a)) | (s > b + 1.5 * (b - a))
    return mark


weld_clean = weld.drop_duplicates()
print("용접 완전 중복:", int(weld.duplicated().sum()), " 지운 뒤:", weld_clean.shape)
print("한 열이라도 경계 밖: 원본", int(any_far(weld, WELD_MEAS).sum()), "줄 -> 중복 제거 후", int(any_far(weld_clean, WELD_MEAS).sum()), "줄")
print(iqr_report(cast, MEAS, LABEL).round(2).to_string())
log = pd.DataFrame([
    {"기준": "전체 열", "열목록": "모든 열", "중복줄": int(cast.duplicated().sum())},
    {"기준": "측정 5열", "열목록": " · ".join(MEAS), "중복줄": int(cast.duplicated(subset=MEAS).sum())},
])
log.to_csv(os.path.join(OUT, "08_중복검사기록.csv"), index=False, encoding="utf-8-sig")
print(log.to_string(index=False))
print("저장:", sorted(f for f in os.listdir(OUT) if f.startswith("08_")))
# [실제 화면]
#    용접 완전 중복: 3  지운 뒤: (159, 6)
#    한 열이라도 경계 밖: 원본 24 줄 -> 중복 제거 후 23 줄
#            유효  빈칸      Q1       Q3     IQR    아래경계      위경계  경계밖  경계밖_라벨0
#    실린더압력  188  14  215.75   265.00   49.25  141.88   338.88    6        0
#    주조압력   188  14  595.00  1052.00  457.00  -90.50  1737.50    0        0
#    사이클타임  188  14   20.80    35.92   15.12   -1.89    58.61    6        1
#    비스킷두께  188  14   11.00    17.00    6.00    2.00    26.00    1        0
#    형체력    188  14  255.00   363.00  108.00   93.00   525.00    0        0
#       기준                                열목록  중복줄
#     전체 열                               모든 열    2
#    측정 5열 실린더압력 · 주조압력 · 사이클타임 · 비스킷두께 · 형체력   18
#    저장: ['08_중복검사기록.csv']
# [읽는 법] 용접 표는 중복 3줄을 지우니 '한 열이라도 경계 밖' 이 24줄 -> 23줄로 바뀌었어. 경계가 움직인 거야.
#   iqr_report 는 실습 ① 에서 그대로 다시 써. " · ".join(목록) 은 열 이름을 한 칸에 기록하려고.
# ^^ 여기까지 치고 실행


# =====================================================================
# 명령어 치트시트
# =====================================================================
#  s.nunique()                       서로 다른 값 개수            줄 수보다 작으면 중복 의심
#  df.nlargest(5, "열")              그 열이 큰 순서로 5줄        양 끝 눈으로 보기
#  df.nsmallest(3, "열")             그 열이 작은 순서로 3줄
#  s.describe()                      count·mean·std·min·25%·50%·75%·max   25/50/75% 가 사분위수
#  s.quantile(0.25)                  25% 자리 값                  목록 넣으면 여러 개
#  q3 - q1                           IQR                          가운데 절반 폭
#  q1 - 1.5*iqr, q3 + 1.5*iqr        아래·위 경계                 1.5 는 관례
#  (s < lo) | (s > hi)               경계 밖 참거짓               빈 칸은 False
#  ~mark                             참거짓 뒤집기                경계 안 + 빈 칸
#  df[MEAS].isna().all(axis=1)       고른 열이 전부 빈 줄         any 는 하나라도
#  pd.crosstab(a, b)                 교차표                       두 분류 맞대기
#  (s - s.mean()) / s.std()          Z-score                      극단값에 약함
#  zscore.abs() > 3                  절댓값 3 초과
#  s.sort_values(kind="stable")      같은 값은 원래 순서 유지
#  s.reset_index(drop=True)          줄 번호 0부터 새로           옛 번호 버림
#  df.loc[~mark]                     경계 밖 줄 제거              라벨도 같이 사라짐
#  s.clip(lower=, upper=)            경계로 눌러 담기             경계값에 봉우리
#  s.mask(mark)                      참인 자리를 NaN 으로         where 는 반대
#  s.where(조건)                     거짓인 자리를 NaN 으로       헷갈리면 mask 만
#  df.T                              행과 열 바꾸기               값은 그대로
#  zip(A, B)                         두 목록 짝짓기               전후 비교
#  s.unique()                        서로 다른 값만
#  df.duplicated()                   두 번째부터 True             keep="first" 기본
#  df.duplicated(keep=False)         얽힌 줄 전부 True            눈으로 볼 때
#  df.duplicated(subset=[...])       그 열만 비교                 식별자로 정해
#  df.drop_duplicates(subset=, keep=)  중복 실제 제거             keep 을 꼭 적어
#  df1.equals(df2)                   두 표가 완전히 같나          순서까지 봐
#  set(A) - set(B)                   A 에만 있는 것               어느 샷이 다른지
#  " · ".join(목록)                  글자 이어 붙이기             기록용
#  os.listdir(폴더)                  폴더 안 파일 목록            sorted 로 정렬

# =====================================================================
# 자주 하는 실수 (본문에서 직접 돌려 본 것 모음)
# =====================================================================
#  - 경계 밖 = 불량으로 읽기     -> 상태 1 20줄 중 5줄만 경계 밖, 경계 밖인데 정상도 1줄       (5번)
#  - Q1·Q3 먼저 반올림           -> 위 경계 58.6125 가 58.6 으로. 반올림은 보여 줄 때만         (4번)
#  - clip 후 != 로만 세기        -> 20개(빈 칸 14개까지). (cycle != squeezed) & cycle.notna() 로 6개 (7번)
#  - marked = cast (.copy() 없이) -> 사본에 붙인 열이 원본에도 붙음. 경고 없음                 (7번)
#  - 측정값만으로 중복 + keep 생략 -> 빈 칸 줄 13개와 멀쩡한 반복 측정 3줄이 지워지고,
#                                  keep 에 따라 남는 라벨이 달라짐 -> subset 은 식별자, keep 명시 (8번)

# =====================================================================
# 연습문제 길잡이
# =====================================================================
#  실습 ① - 용접 표로 같은 요약표 만들기
#    묻는 것: 8번의 iqr_report 함수로 용접 표 측정 5열의 요약표를 만들고, '한 열이라도 경계 밖인 줄' 과
#            그중 불량 비율을 세서 CSV 로 저장해.
#    힌트 1: 함수에 넘기는 재료만 바뀌어. weld, WELD_MEAS, WELD_LABEL.
#    힌트 2: 라벨 뜻이 반대야(주조는 1 이 이상, 용접은 0 이 불량). '한 열이라도' 니까 | 로 쌓아. & 로 쓰면 0줄.
#    맞으면: 5행 9열, 경계밖 20·20·20·24·20, 한 열이라도 경계 밖인 줄 24줄, 불량 20줄의 100.0%.
#
#  실습 ② - 용접 표의 중복을 처리하면 이상치 후보가 달라진다
#    묻는 것: 용접 표의 완전 중복을 세고 지운 뒤, 통전전류의 IQR 경계와 경계 밖 개수가 바뀌는지 비교해.
#            subset 을 '가압력 뺀 4열' 로 바꿨을 때도 세고, 어느 기준을 쓸지 이유와 함께 적어.
#    힌트 1: 8번 중복 코드에서 표·열·라벨 이름만 바꾸면 돼. 경계 비교는
#            for name, frame in (("원본", weld), ("중복제거", weld_clean)): 로 두 번 계산해.
#    힌트 2: 결정 이유에는 '용접 표에 식별자 열이 없다' 는 사실을 근거로 써.
#    확인: 지운 뒤 크기가 (159, 6) 인지부터 봐. 4열 기준 중복은 9줄이 나와.
#
# 이 단원 문제: 실습\데이터분석_문제\문제\08_이상치와_중복데이터_문제.py

# =====================================================================
# 한 줄 정리
# =====================================================================
#  - 이상치는 틀린 값이 아니라 멀리 있는 값이야. 경계 밖은 '불량' 이 아니라 '확인할 후보' 야.
#  - 지우기·clip·빈 칸 처리는 되돌릴 수 없어. 표시만 하는 것도 선택이야.
#  - 중복은 식별자 기준으로 먼저 지우고, keep 을 적고, 지운 뒤 라벨 분포를 확인해.
