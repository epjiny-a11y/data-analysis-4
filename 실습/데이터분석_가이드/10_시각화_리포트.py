# =====================================================================
#  10. 시각화 리포트 - 분포·범주·관계를 한 장으로  (교재 18단원)
# =====================================================================
#  한 줄 요약: 그림 여러 장을 한 장(2x2)에 모아 리포트를 만들고, 그리는 방법 때문에
#              결론이 바뀌는 함정 다섯 개를 직접 확인하는 단원이야.
#  왜 배워?: 열처리 공정 297줄의 소입로온도를 bins=8 로 그리면 "산 하나, 정상"으로 보여.
#            그런데 bins=24 로 그리면 양 끝에 따로 떨어진 무리가 보이고, 그 12줄이 바로 '이상' 판정 전부야.
#            그림은 빨리 읽히지만 그리는 법에 따라 결론이 달라져서, 함정을 알고 그려야 해.
#  보는 법: 위에서부터 읽으면서 py 10_시각화_리포트.py 로 돌려 봐. 섹션마다 [실제 화면] 이랑 비교해.
#           그림은 outputs\데이터분석_가이드\그림\10_*.png 로 저장돼.
#  이 파일에서 할 것:
#    1) 밀도(density)        2) 함정 1 - bins       3) KDE           4) 박스플롯
#    5) 함정 2 - 평균 막대   6) 개수와 비율(교차표) 7) 상관계수 행렬·히트맵 (함정 3·4)
#    8) subplots 리포트 한 장 (함정 5 tight_layout)  9) seaborn 으로 짧게
#    10) 치트시트·실수·연습문제·한 줄 정리
# =====================================================================

import os

import matplotlib

matplotlib.use("Agg")  # 창 대신 파일로만 그리는 모드 (끝까지 멈추지 않고 돌게)
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))   # 이 파일이 있는 폴더
DATA = os.path.join(HERE, "..", "..", "data")         # 저장소 맨 위의 data 폴더
os.chdir(DATA)  # 이제 pd.read_csv("18_열처리.csv") 처럼 파일 이름만 써도 돼

OUT = os.path.join(HERE, "outputs", "그림")
os.makedirs(OUT, exist_ok=True)
plt.rcParams["font.family"] = "Malgun Gothic"  # 한글 네모 방지
plt.rcParams["axes.unicode_minus"] = False


def snap(fname, fig=None):
    """수업에선 plt.show(). 여기선 그 자리에서 파일로 찍고 치운다."""
    (fig or plt.gcf()).savefig(os.path.join(OUT, fname), dpi=100)
    plt.close("all")


df = pd.read_csv("18_열처리.csv", encoding="utf-8-sig")  # 297행 7열
temp = df["소입로온도"]  # 851.4 ~ 869.3
ctrl = df["제어출력"]  # 0.6 ~ 100.0
dry = df["건조출력"]
wash = df["세정기"]
lines = ["주간", "야간", "특근"]  # 모든 그림을 이 순서로 (value_counts 순서는 그림마다 달라질 수 있어)
verdicts = ["정상", "이상"]
print("표:", df.shape, list(df.columns))
print("판정:", df["판정"].value_counts().to_dict(), "/ 라인:", df["라인"].value_counts().reindex(lines).to_dict())
# [실제 화면]
#    표: (297, 7) ['라인', '소입로온도', '제어출력', '건조출력', '세정기', 'CP값', '판정']
#    판정: {'정상': 285, '이상': 12} / 라인: {'주간': 100, '야간': 99, '특근': 98}
# [읽는 법] 숫자 열 5개(소입로온도·제어출력·건조출력·세정기·CP값) + 글자 열 2개(라인·판정).
#   정상 285 vs 이상 12 로 크기가 아주 달라. 이게 1번 '밀도'가 필요한 이유야.


# =====================================================================
# 1. 밀도(density) - 개수 대신 '비율'로 그리기
# =====================================================================
# 밀도 = 개수 / (전체 개수 x 칸 폭). 이렇게 나누면 막대 넓이를 다 더한 게 1 이 돼.
# 그래서 줄 수가 크게 다른 두 집단을 한 그림에 겹쳐 '모양'을 비교할 수 있어.
# np.histogram 은 그림 없이 숫자만 세 줘. (개수, 경계) 둘을 돌려줘.
counts, edges = np.histogram(temp, bins=10)
dens, edges2 = np.histogram(temp, bins=10, density=True)
print("[1] 가장 높은 칸 - 개수:", int(counts.max()), "/ 밀도:", round(float(dens.max()), 4))
print("    밀도 막대 넓이 합:", round(float((dens * np.diff(edges2)).sum()), 4))
plt.hist(temp, bins=10, density=True, edgecolor="white")  # edgecolor: 막대 사이 흰 선
plt.xlabel("소입로온도(℃)")
plt.ylabel("밀도")
snap("10_01_밀도.png")

normal = df[df["판정"] == "정상"]["소입로온도"]
bad = df[df["판정"] == "이상"]["소입로온도"]
plt.hist(normal, bins=17, density=True, alpha=0.5, label="정상 (" + str(len(normal)) + "줄)")
plt.hist(bad, bins=17, density=True, alpha=0.5, label="이상 (" + str(len(bad)) + "줄)")
plt.legend()
plt.title("판정별 소입로온도 - 밀도로 겹치기")
snap("10_01_판정별밀도.png")
print("    정상 온도 범위:", normal.min(), "~", normal.max(), "/ 이상 온도:", sorted(bad.tolist()))
# [실제 화면]
#    [1] 가장 높은 칸 - 개수: 174 / 밀도: 0.3273
#        밀도 막대 넓이 합: 1.0
#        정상 온도 범위: 855.3 ~ 865.4 / 이상 온도: [851.4, 851.9, 852.3, 852.6, 852.7, 853.9, 854.1, 854.3, 854.8, 866.5, 868.7, 869.3]
# [읽는 법] 174 와 0.3273 - 모양은 같고 y축 숫자만 달라. 넓이 합이 1 이라 크기가 다른 집단을 겹칠 수 있어.
#   이상 12줄은 전부 정상 범위 바깥 양 끝에 있어. 개수로 겹치면 12줄은 바닥에 깔려서 안 보여.


# =====================================================================
# 2. 함정 1 - bins 를 바꾸면 결론이 바뀐다
# =====================================================================
# 봉우리 = 주변(왼쪽·오른쪽)보다 높이 솟은 막대. 눈으로 세면 사람마다 다르니 함수로 세.
def peaks(values):
    """막대 높이 목록에서 봉우리 개수를 센다. 양 끝은 바깥 이웃을 -1 로 쳐서 항상 이긴다."""
    found = 0
    for i in range(len(values)):
        left = values[i - 1] if i > 0 else -1
        right = values[i + 1] if i < len(values) - 1 else -1
        if values[i] > left and values[i] > right and values[i] > 0:
            found += 1
    return found


print("[2] 같은 데이터, 다른 bins")
for b in (8, 10, 24):
    counts_b, edges_b = np.histogram(temp, bins=b)
    print("    bins =", b, "/ 봉우리", peaks(counts_b.tolist()), "개")
print("    출발점 = 줄 수의 제곱근:", round(float(np.sqrt(297)), 2))
fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharey=False)
for ax, b in zip(axes, (8, 17, 24)):
    ax.hist(temp, bins=b, edgecolor="white")
    ax.set_title("bins=" + str(b))
fig.tight_layout()
snap("10_02_bins비교.png", fig)
# [실제 화면]
#    [2] 같은 데이터, 다른 bins
#        bins = 8 / 봉우리 1 개
#        bins = 10 / 봉우리 3 개
#        bins = 24 / 봉우리 7 개
#        출발점 = 줄 수의 제곱근: 17.23
# [읽는 법] bins 만 바꿨는데 봉우리가 1 · 3 · 7 개. 칸이 크면 작은 무리가 묻히고, 작으면 들쭉날쭉이 봉우리처럼 보여.
#   출발점은 17.23 → bins=17. 그 절반·두 배로도 그려서 세 장 모두에서 보이는 모양만 믿어.


# =====================================================================
# 3. KDE - 히스토그램의 매끄러운 형제
# =====================================================================
# KDE(커널 밀도 추정) = 점마다 작은 종을 세우고 다 더해 만든 곡선. 칸 경계가 없어.
# 대신 밴드폭(종 하나의 너비)이라는 선택이 생겨. bins 와 같은 역할이야.
# 수식은 외우지 말고 한 문장만: "자리마다 종들의 높이를 다 더하고, 넓이가 1 이 되게 나눈다."
def kde_curve(values, band):
    grid = np.linspace(values.min() - 2, values.max() + 2, 200)  # x축에 찍을 200개 자리
    dens = []
    for g in grid:
        bell = np.exp(-0.5 * ((g - values) / band) ** 2)  # 점마다 종 하나의 높이
        dens.append(bell.sum() / (len(values) * band * np.sqrt(2 * np.pi)))
    return grid, np.array(dens)


print("[3] 밴드폭별 KDE 봉우리")
for band in (0.2, 0.5, 1.0, 2.0):
    grid, dens = kde_curve(temp.values, band)
    print("    밴드폭", band, "/ 봉우리", peaks(dens.tolist()), "개")
grid, dens = kde_curve(temp.values, 0.5)
plt.hist(temp, bins=17, density=True, alpha=0.6)  # KDE 와 겹칠 땐 density=True 필수
plt.plot(grid, dens, color="crimson", linewidth=2)
plt.title("히스토그램(bins=17) + KDE(밴드폭 0.5)")
snap("10_03_KDE.png")
# [실제 화면]
#    [3] 밴드폭별 KDE 봉우리
#        밴드폭 0.2 / 봉우리 14 개
#        밴드폭 0.5 / 봉우리 4 개
#        밴드폭 1.0 / 봉우리 2 개
#        밴드폭 2.0 / 봉우리 1 개
# [읽는 법] 14 · 4 · 2 · 1 개. "곡선이라서 더 믿을 만한 게 아니야. 선택을 숨겼을 뿐이야."
#   히스토그램을 density=True 로 안 하면 y축이 개수(수십)라서 곡선(0.x)이 바닥에 깔려.


# =====================================================================
# 4. 박스플롯 - 다섯 숫자로 요약
# =====================================================================
# 네모 아래 = Q1(25% 자리), 네모 안 선 = 중앙값, 네모 위 = Q3(75% 자리).
# 수염은 'Q1 - 1.5xIQR ~ Q3 + 1.5xIQR' 한계 안에서 "실제로 가장 먼 값"까지. 한계 자체가 아니야.
# 그 밖은 점(이상치 후보). 폭을 한 칸만 차지해서 여러 그룹을 나란히 놓기 좋아.
q1 = ctrl.quantile(0.25)
q3 = ctrl.quantile(0.75)
iqr = q3 - q1
lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
inside = ctrl[(ctrl >= lo) & (ctrl <= hi)]
print("[4] 손계산  Q1", round(q1, 1), "/ 중앙값", round(ctrl.median(), 1), "/ Q3", round(q3, 1))
print("    한계", round(lo, 2), "~", round(hi, 2), "/ 수염 끝", inside.min(), "~", inside.max())

box = plt.boxplot([ctrl.values], patch_artist=True)  # 하나여도 목록에 담아
plt.xticks([1], ["제어출력"])  # 칸 이름은 xticks 로 (labels= 는 에러, 아래 '자주 하는 실수')
plt.ylabel("제어출력(%)")
snap("10_04_박스플롯.png")
print("    그림이 그린 값  중앙값", box["medians"][0].get_ydata()[0],
      "/ 수염 끝", box["whiskers"][0].get_ydata()[1], box["whiskers"][1].get_ydata()[1],
      "/ 점", len(box["fliers"][0].get_ydata()), "개, 가장 큰 점", box["fliers"][0].get_ydata().max())
# [실제 화면]
#    [4] 손계산  Q1 72.9 / 중앙값 81.2 / Q3 90.4
#        한계 46.65 ~ 116.65 / 수염 끝 49.5 ~ 100.0
#        그림이 그린 값  중앙값 81.2 / 수염 끝 49.5 100.0 / 점 16 개, 가장 큰 점 46.5
# [읽는 법] 손계산과 그림이 같아. 수염 끝은 한계(46.65)가 아니라 그 안의 실제 값 49.5 야.
#   점 16개가 전부 아래쪽(가장 큰 점도 49.5 아래)이야. 제어출력이 확 떨어진 줄들이 있다는 뜻.


# =====================================================================
# 5. 함정 2 - 평균 막대는 흩어짐을 숨긴다
# =====================================================================
# 평균만 보면 세 라인이 같아 보여. 표준편차를 같이 봐.
wash_mean = df.groupby("라인")["세정기"].mean().reindex(lines)  # reindex: 순서 고정
wash_std = df.groupby("라인")["세정기"].std().reindex(lines)
print("[5] 세정기 평균:", wash_mean.round(2).to_dict())
print("    세정기 표준편차:", wash_std.round(3).to_dict())

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
plt.sca(axes[0])  # 왼쪽 칸을 '지금 칸'으로 → 아래 plt. 명령이 이 칸에 들어가
plt.bar(lines, wash_mean.values, yerr=wash_std.values, capsize=8)  # capsize: 수염 끝 가로선
plt.ylim(55, 75)
plt.title("같은 막대 + 오차범위(수염은 표준편차)")  # 수염이 뭔지 꼭 적어
axes[1].boxplot([df[df["라인"] == name]["세정기"].values for name in lines],
                tick_labels=lines, patch_artist=True)  # tick_labels 는 3.9 부터 (전엔 labels)
axes[1].set_title("라인별 세정기 박스플롯")
fig.tight_layout()
snap("10_05_평균막대_박스.png", fig)

# 나란히 비교할 칸은 자(축)를 맞춰: sharex·sharey
fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharex=True, sharey=True)
for ax, name in zip(axes, lines):
    ax.hist(df[df["라인"] == name]["세정기"], bins=17, edgecolor="white")
    ax.set_title(name)
fig.tight_layout()
print("    세 칸의 x범위가 같은가:", len({tuple(np.round(ax.get_xlim(), 2)) for ax in axes}) == 1)
snap("10_05_라인별_축맞춤.png", fig)
# [실제 화면]
#    [5] 세정기 평균: {'주간': 67.03, '야간': 66.28, '특근': 67.63}
#        세정기 표준편차: {'주간': 1.57, '야간': 0.687, '특근': 2.06}
#        세 칸의 x범위가 같은가: True
# [읽는 법] 평균은 주간 67.03 · 야간 66.28 · 특근 67.63 으로 거의 같은데 표준편차는 1.570 · 0.687 · 2.060 으로 3배 차이.
#   범주별로 숫자를 비교할 땐 박스플롯부터 그려.


# =====================================================================
# 6. 개수와 비율은 다른 질문 - 교차표
# =====================================================================
# 교차표 = 두 범주를 가로·세로로 교차해 센 표. 한 줄짜리를 왼쪽부터 읽어:
#   groupby 로 두 범주 묶기 → size 로 세기 → unstack 으로 가로 펴기(비는 칸 0) → reindex·[...] 로 순서 고정
cross = (
    df.groupby(["라인", "판정"]).size().unstack(fill_value=0).reindex(lines)[verdicts]
)
ratio = cross["이상"] / cross.sum(axis=1) * 100
print("[6] 교차표")
print(cross.to_string())
print("    이상 비율(%):", ratio.round(1).to_dict())

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
axes[0].bar(lines, cross["정상"].values, label="정상")
axes[0].bar(lines, cross["이상"].values, bottom=cross["정상"].values, label="이상")  # 쌓기
axes[0].set_title("개수로 쌓기 - 이상이 너무 작아 안 보여")
axes[0].legend()
axes[1].bar(lines, ratio.values, color="tab:orange")
for i, name in enumerate(lines):  # i = 0·1·2 (막대 자리), name = 라인 이름
    axes[1].text(i, ratio.loc[name] + 0.15, str(round(ratio.loc[name], 1)) + "%", ha="center")
axes[1].set_title("이상 비율만 따로 - 차이가 보여")
fig.tight_layout()
snap("10_06_개수와비율.png", fig)
# [실제 화면]
#    [6] 교차표
#    판정  정상  이상
#    라인
#    주간  93   7
#    야간  96   3
#    특근  96   2
#        이상 비율(%): {'주간': 7.0, '야간': 3.0, '특근': 2.0}
# [읽는 법] 이상 건수 7 · 3 · 2 → 비율 7.0% · 3.0% · 2.0%. 여긴 라인별 줄 수가 비슷해서 순서가 같지만,
#   줄 수가 크게 다르면 개수 대신 비율로 비교해야 해. 12건뿐이라 우연일 수도 있다는 것도 같이 적어.


# =====================================================================
# 7. 상관계수 행렬과 히트맵 (함정 3·4)
# =====================================================================
# 상관계수 행렬 = 숫자 열 모든 짝의 상관계수 표. 글자 열이 있으면 그냥은 안 돼.
#   df.corr()   <- ValueError: could not convert string to float: '주간'
cm = df.corr(numeric_only=True)
print("[7] 들어간 열:", list(cm.columns))
print("    빠진 열  :", [c for c in df.columns if c not in cm.columns])  # 습관으로 붙여
cols = list(cm.columns)
pairs = []
for i in range(len(cols)):
    for j in range(i + 1, len(cols)):  # 대각선 위쪽만 (아래는 거울)
        pairs.append((cols[i], cols[j], float(cm.iloc[i, j])))
pairs.sort(key=lambda p: abs(p[2]), reverse=True)
print("    가장 센 짝:", pairs[0][0], "-", pairs[0][1], round(pairs[0][2], 3))
print("    나머지 9짝 범위:", round(min(p[2] for p in pairs[1:]), 3), "~", round(max(p[2] for p in pairs[1:]), 3))
# [실제 화면]
#    [7] 들어간 열: ['소입로온도', '제어출력', '건조출력', '세정기', 'CP값']
#        빠진 열  : ['라인', '판정']
#        가장 센 짝: 소입로온도 - 제어출력 -0.736
#        나머지 9짝 범위: -0.095 ~ 0.088
# [읽는 법] 함정 3: numeric_only=True 는 라인·판정을 "조용히" 빼. 안 잰 열을 "상관없다"고 하면 안 돼.
#   센 짝은 소입로온도-제어출력 -0.736 하나뿐이고 나머지는 0 에 가까워.

# 히트맵 = 표의 칸마다 숫자 크기를 색으로. 상관 히트맵은 cmap="coolwarm", vmin=-1, vmax=1 세 개를 묶어 써.
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
for ax, fixed in zip(axes, (False, True)):
    im = ax.imshow(cm.values, cmap="coolwarm", vmin=-1 if fixed else None, vmax=1 if fixed else None)
    for i in range(len(cols)):
        for j in range(len(cols)):
            ax.text(j, i, format(cm.iloc[i, j], ".2f"), ha="center", va="center", fontsize=8)
    ax.set_xticks(range(len(cols)), cols, rotation=30, ha="right")
    ax.set_yticks(range(len(cols)), cols)
    ax.set_title("vmin·vmax 고정 (맞는 그림)" if fixed else "vmin·vmax 없음 (나쁜 예)")
    fig.colorbar(im, ax=ax, label="상관계수")
    print("[7-1]", "고정" if fixed else "없음", "- 색 양 끝:", [round(v, 3) for v in im.get_clim()])
fig.tight_layout()
snap("10_07_히트맵.png", fig)
# [실제 화면]
#    [7-1] 없음 - 색 양 끝: [-0.736, 1.0]
#    [7-1] 고정 - 색 양 끝: [-1.0, 1.0]
# [읽는 법] vmin·vmax 를 안 주면 색 양 끝이 표 안의 최솟값(-0.736)·최댓값(1.0)에 맞춰져서
#   -0.736 이 가장 진한 파랑이 되고, 약한 짝까지 관계가 있어 보여. -1~1 로 고정해야 공정해.

# 함정 4: 상관은 인과(원인과 결과)가 아니야. 방향 정보가 없어.
print("[7-2] temp.corr(ctrl):", round(temp.corr(ctrl), 3), "/ ctrl.corr(temp):", round(ctrl.corr(temp), 3),
      "/ np.corrcoef:", round(float(np.corrcoef(temp, ctrl)[0, 1]), 3))
print("    제어출력-건조출력 전체:", round(ctrl.corr(dry), 3))
for name in lines:
    part = df[df["라인"] == name]
    print("     ", name, ":", round(part["제어출력"].corr(part["건조출력"]), 3))
# [실제 화면]
#    [7-2] temp.corr(ctrl): -0.736 / ctrl.corr(temp): -0.736 / np.corrcoef: -0.736
#        제어출력-건조출력 전체: 0.088
#          주간 : 0.034
#          야간 : 0.29
#          특근 : -0.052
# [읽는 법] 어느 쪽에서 재도 -0.736 이라 "누가 누구를 움직였나"는 상관으로 몰라.
#   전체 0.088 인데 야간만 0.29. 쪼개면 달라질 수 있으니 범주별로도 재 봐.
#   np.corrcoef 는 2x2 표를 돌려줘서 [0, 1] 칸을 꺼내.


# =====================================================================
# 8. subplots 로 리포트 한 장 - 함정 5 tight_layout
# =====================================================================
# fig, axes = plt.subplots(2, 2) 는 네 칸을 한 번에 받아. 칸에 그릴 땐 이름이 바뀌어:
#   그리는 명령(hist·bar·scatter)   그대로           axes[0][0].hist(...)
#   값을 정하는 명령(제목·축·범위·눈금) set_ 이 붙음  set_title · set_xlabel · set_ylim · set_xticks
#   그림 전체 일                     fig 가 함        fig.suptitle · fig.tight_layout · fig.savefig
#   axes[0][0].title("...")   <- TypeError: 'Text' object is not callable
def count_label_clash(fig):
    """서로 다른 칸의 제목·x축 이름 네모끼리 포개진 쌍을 센다 (겹쳐 보이는 걸 숫자로)."""
    fig.canvas.draw()
    boxes = []
    for n, ax in enumerate(fig.axes):
        boxes.append((n, ax.title.get_window_extent()))
        boxes.append((n, ax.xaxis.label.get_window_extent()))
    clash = 0
    for a in range(len(boxes)):
        for b in range(a + 1, len(boxes)):
            if boxes[a][0] != boxes[b][0] and boxes[a][1].overlaps(boxes[b][1]):
                clash += 1
    return clash


def build_report(fig, axes):
    axes[0][0].hist(temp, bins=17, edgecolor="white")
    axes[0][0].axvline(x=temp.mean(), color="red", linestyle="--")  # 세로 기준선 (평균)
    axes[0][0].set_title("소입로온도 분포 (bins=17)")
    axes[0][0].set_xlabel("소입로온도(℃)")
    axes[0][1].boxplot([df[df["라인"] == name]["세정기"].values for name in lines], patch_artist=True)
    axes[0][1].set_xticks([1, 2, 3], lines)
    axes[0][1].set_title("라인별 세정기 박스플롯")
    axes[0][1].set_xlabel("라인")
    for name, color, size in (("정상", "tab:blue", 16), ("이상", "crimson", 55)):
        part = df[df["판정"] == name]
        axes[1][0].scatter(part["소입로온도"], part["제어출력"], s=size, alpha=0.5, color=color, label=name)
    axes[1][0].text(0.05, 0.1, "r = " + format(pairs[0][2], ".2f"),
                    transform=axes[1][0].transAxes)  # 칸 안 비율 좌표: (0.05, 0.1) 왼쪽 아래, (0.05, 0.88) 이면 왼쪽 위
    axes[1][0].set_ylim(-5, 110)
    axes[1][0].set_title("판정별 소입로온도-제어출력")
    axes[1][0].set_xlabel("소입로온도(℃)")
    axes[1][0].legend()
    im = axes[1][1].imshow(cm.values, cmap="coolwarm", vmin=-1, vmax=1)
    axes[1][1].set_xticks(range(len(cols)), cols, rotation=30, ha="right")
    axes[1][1].set_yticks(range(len(cols)), cols)
    axes[1][1].set_title("센서 상관계수")
    axes[1][1].set_xlabel("센서 열")
    fig.colorbar(im, ax=axes[1][1])
    fig.suptitle("열처리 공정 시각화 리포트")


fig, axes = plt.subplots(2, 2, figsize=(11, 8))
build_report(fig, axes)
print("[8] tight_layout 없이 겹친 쌍:", count_label_clash(fig), "쌍")
plt.close(fig)

fig, axes = plt.subplots(2, 2, figsize=(12, 8.5))
build_report(fig, axes)
fig.tight_layout()  # savefig·show 앞
print("    tight_layout 후 겹친 쌍:", count_label_clash(fig), "쌍")
fname = os.path.join(OUT, "10_08_리포트.png")
fig.savefig(fname, dpi=120)  # 저장은 show 보다 먼저
plt.close(fig)
print("    저장됨:", os.path.exists(fname))
# [실제 화면]
#    [8] tight_layout 없이 겹친 쌍: 2 쌍
#        tight_layout 후 겹친 쌍: 0 쌍
#        저장됨: True
# [읽는 법] tight_layout 한 줄로 2쌍 → 0쌍. 리포트는 subplots(2, 2) + suptitle + tight_layout + savefig.


# =====================================================================
# 9. seaborn - 같은 그림을 더 짧게 (설치돼 있으면)
# =====================================================================
# seaborn 은 따로 설치해야 해(py -m pip install seaborn). 없으면 안내만 찍고 넘어가(정상).
# 함정: sns.set_theme() 을 글꼴 설정 뒤에 부르면 글꼴이 sans-serif 로 돌아가 한글이 네모가 돼.
#       테마를 먼저 부르고, 그다음 글꼴을 다시 설정해.
try:
    import seaborn as sns

    HAS_SNS = True
except ModuleNotFoundError:
    HAS_SNS = False
    print("[9] seaborn 이 없어서 건너뛰어 (설치: py -m pip install seaborn)")

if HAS_SNS:
    sns.set_theme(style="whitegrid")
    print("[9] set_theme 뒤 글꼴:", plt.rcParams["font.family"], "<- 이대로면 한글 네모")
    plt.rcParams["font.family"] = "Malgun Gothic"  # 다시 설정
    plt.rcParams["axes.unicode_minus"] = False
    print("    다시 설정한 글꼴:", plt.rcParams["font.family"])

    ax = sns.histplot(data=df, x="소입로온도", bins=17, kde=True)  # 밴드폭이 코드에 안 보여
    print("    histplot 막대", len(ax.patches), "개 / 곡선", len(ax.lines), "개")
    plt.title("seaborn histplot - bins=17, kde=True")
    snap("10_09_sns_hist.png")

    sns.boxplot(data=df, x="라인", y="세정기", order=lines)  # 한 줄로 끝
    plt.title("seaborn boxplot")
    snap("10_09_sns_box.png")

    ax = sns.heatmap(cm, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1)  # vmin·vmax 는 여전히 직접
    print("    heatmap 칸 숫자", len(ax.texts), "개")
    plt.title("seaborn heatmap")
    plt.tight_layout()
    snap("10_09_sns_heatmap.png")

    g = sns.pairplot(df[cols], diag_kind="hist", height=1.6)  # 산점도 행렬 25칸을 한 줄로
    print("    pairplot 칸 모양:", g.axes.shape)
    snap("10_09_sns_pairplot.png", g.figure)
# [실제 화면]
#    [9] set_theme 뒤 글꼴: ['sans-serif'] <- 이대로면 한글 네모
#        다시 설정한 글꼴: ['Malgun Gothic']
#        histplot 막대 17 개 / 곡선 1 개
#        heatmap 칸 숫자 25 개
#        pairplot 칸 모양: (5, 5)
# [읽는 법] set_theme 이 글꼴을 ['sans-serif'] 로 덮어써. "seaborn 쓰면 한글 깨진다"의 정체가 이거야.
#   5x5=25 칸이 한 줄로 나와. 편하지만 bins·밴드폭 같은 선택이 코드에 덜 보인다는 것도 기억해.


# =====================================================================
# 명령어 치트시트
# =====================================================================
#  np.histogram(값, bins=)                         그림 없이 구간별 개수·경계 - (개수, 경계) 둘
#  plt.hist(..., density=True)                     y축을 밀도로 - 넓이 합 = 1
#  edgecolor="white"                               막대 사이 흰 선 - 칸 경계 보이게
#  np.sqrt(297)                                    제곱근 - bins 출발점
#  plt.boxplot([값1, 값2, ...], patch_artist=True)  박스플롯 - 하나여도 목록에 담기
#  box["medians"] · box["whiskers"] · box["fliers"] 그림이 그린 중앙값·수염·점 - 손계산과 대조
#  ctrl.quantile(0.25)                             분위수 - Q1 · Q3
#  .reindex(lines)                                 순서 고정 - 그림마다 순서가 달라지는 것 방지
#  plt.subplots(행, 열, sharex=True, sharey=True)  칸 여러 개 + 축 맞추기
#  ax.set_title · ax.set_xlabel · ax.set_ylim · ax.set_xticks   칸 하나 설정 - set_ 이 붙음
#  fig.suptitle · fig.tight_layout()               전체 제목 · 겹침 정리 - savefig·show 앞
#  plt.axvline(x=)                                 세로 기준선 (axhline 의 세로판)
#  plt.bar(..., yerr=, capsize=)                   오차범위 수염 · 수염 끝 가로선 - 무슨 수염인지 적기
#  plt.bar(..., bottom=)                           막대 쌓기 - 앞 막대 머리부터
#  df.groupby([...]).size().unstack(fill_value=0)  교차표 - 비는 칸은 0
#  enumerate(lines)                                번호와 값을 같이 - 막대 위 글자 자리
#  df.corr(numeric_only=True)                      상관계수 행렬 - 글자 열은 조용히 빠짐
#  [c for c in df.columns if c not in cm.columns]  빠진 열 찍기 - 습관으로
#  ax.imshow(표, cmap=, vmin=, vmax=)              히트맵 - vmin=-1, vmax=1
#  fig.colorbar(im, ax=ax)                         컬러바 - 색이 어떤 숫자인지
#  format(값, ".2f")                               소수 둘째 자리 글자로 - 칸에 숫자 얹기
#  transform=ax.transAxes                          글자 자리를 칸 안의 비율로 - (0.05, 0.88) = 왼쪽 위
#  np.corrcoef(x, y)[0, 1]                         NumPy 상관계수 - 2x2 표의 [0, 1] 칸
#  sns.histplot(..., kde=True)                     seaborn 히스토그램+KDE - 밴드폭이 안 보임
#  sns.boxplot(data=df, x=, y=, order=)            seaborn 박스플롯 - 한 줄로 끝
#  sns.heatmap(cm, annot=True, fmt=".2f", ...)     seaborn 히트맵 - vmin·vmax 는 여전히 직접
#  sns.pairplot(df[cols])                          산점도 행렬 - 25칸을 한 줄로
#  ※ seaborn 은 따로 설치해야 해. 없으면 9번 섹션은 안내만 찍고 넘어가(정상).

# =====================================================================
# 자주 하는 실수
# =====================================================================
#  - 칸에 ax.title("...")      → TypeError: 'Text' object is not callable → 칸에서는 ax.set_title
#  - 글자 열이 있는 표에 df.corr() → ValueError: could not convert string to float: '주간'
#                                → numeric_only=True 를 붙이되, 빠진 열(라인·판정)을 꼭 찍어 확인
#  - boxplot 에 labels= 주기    → matplotlib 3.11.2 에서
#                                 TypeError: boxplot() got an unexpected keyword argument 'labels'. Did you mean 'label'?
#                                → 칸 이름은 plt.xticks 로 (또는 tick_labels=)
#      plt.boxplot([ctrl.values], labels=["제어출력"])   <- 위 에러
#  - 히트맵에 vmin·vmax 안 주기 → 최솟값(-0.736)이 가장 진한 파랑, 약한 짝까지 관계 있어 보임 → vmin=-1, vmax=1
#  - sns.set_theme() 을 글꼴 설정 뒤에 → 글꼴이 sans-serif 로 돌아가 한글 네모 → 테마 먼저, 글꼴 다시

# =====================================================================
# 연습문제 길잡이
# =====================================================================
#  실습 1 (섹션 9) 건조출력의 분포를 라인별로 읽기
#    건조출력을 bins 두 가지로 그려 봉우리를 세고, 라인별 평균 막대와 박스플롯을 그려
#    두 그림이 같은 결론을 주는지 보는 문제야.
#    - 봉우리는 이 파일의 peaks() 에 np.histogram(dry, bins=b)[0] 을 넘기면 세 줘.
#      두 칸은 sharex=True, sharey=True 로.
#    - 세정기(섹션 7, 이 파일 5번)와 비교해 봐. 흩어짐(표준편차 배수)이 비슷하면 평균 비교가 통하는지
#      따져 봐. 결론 문장엔 숫자를 넣어.
#  실습 2 (섹션 16) 내 손으로 리포트 한 장
#    리포트에 쓸 숫자를 먼저 구하고, 2x2 네 칸(온도 히스토그램+기준선 / 라인별 이상 비율 /
#    라인별 제어출력 박스플롯 / 판정별 온도 밀도 겹치기)을 채워 저장한 뒤 결론 네 문장을 써.
#    - 이상 비율은 섹션 8 의 교차표 cross(이 파일 6번), 가장 센 짝은 섹션 11 의 pairs[0](이 파일 7번),
#      정상·이상 온도는 섹션 6-3 의 normal·bad(이 파일 1번)를 다시 써.
#    - 칸 안에선 set_ 이 붙어. 마지막에 fig.suptitle · fig.tight_layout, 저장은 show 보다 먼저.
#      결론 3번 문장엔 "건수가 적어 우연일 수 있다" 같은 한계도 적어.
#
# 이 단원 문제: 실습\데이터분석_문제\문제\10_시각화_리포트_문제.py

# =====================================================================
# 한 줄 정리
# =====================================================================
#  - bins · 밴드폭 · vmin/vmax 같은 '선택'이 결론을 바꿔. 여러 번 바꿔 그려 보고 공통으로 보이는 것만 믿어.
#  - 범주별 비교는 평균 막대보다 박스플롯 먼저, 크기가 다르면 개수 대신 비율·밀도로.
#  - 리포트는 subplots(2, 2) + suptitle + tight_layout, 그리고 나란히 놓는 그림은 자(축)를 맞춰.
