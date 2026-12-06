# =====================================================================
#  10단원 시각화 리포트 5문제 -- 그리는 법이 결론을 바꾸는 함정을 숫자로 잡기
# =====================================================================
#  푸는 법)
#   1. TODO 아래에 코드를 쓰고 저장한 뒤, 데이터분석_문제 폴더에서 돌립니다.
#        맥      python3 문제/10_시각화_리포트_문제.py
#        윈도우  py 문제\10_시각화_리포트_문제.py
#   2. 「이렇게 나오면 맞습니다」 칸과 글자 하나까지 같으면 맞습니다.
#      칸 안의 ( ) 줄은 설명입니다. 화면에는 안 나옵니다.
#   3. 도화지(fig, axes)·칸 제목·축 이름·저장 줄은 이미 써 뒀습니다.
#      여러분은 TODO 칸에 「숫자 구하기」 와 「어느 칸에 어떤 그래프를 그릴지」 만 씁니다.
#   4. 막히면 「★ 막히면」 에 적힌 가이드 부분을 다시 보세요. 가이드에 없는 도구가
#      필요한 문제에만 힌트가 한 줄 있습니다.
#   5. 그래프는 창으로 뜨지 않습니다. 실습/데이터분석_문제/outputs/ 에 png 로 저장됩니다.
#      (TODO 를 비운 채 돌리면 빈 그림이 저장되고 범례 경고가 뜰 수 있습니다. 정상입니다)
# =====================================================================

import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data"))
# 위 두 줄은 이미 써 뒀습니다. 지우지 마세요.

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # 창을 띄우지 않고 파일로만 저장
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")  # set_theme 가 글꼴을 되돌리므로 글꼴은 그 뒤에
plt.rcParams["font.family"] = "Malgun Gothic"  # 맥은 'AppleGothic'
plt.rcParams["axes.unicode_minus"] = False

OUT = "../실습/데이터분석_문제/outputs/"
os.makedirs(OUT, exist_ok=True)

heat = pd.read_csv("18_열처리.csv", encoding="utf-8-sig")
# 여기까지도 이미 써 뒀습니다. 10-1 ~ 10-4 는 이 heat 를 씁니다.
# data/18_열처리.csv : 머리줄 「라인,소입로온도,제어출력,건조출력,세정기,CP값,판정」, 297줄
#                      라인은 주간·야간·특근, 판정은 정상·이상


# =====================================================================
# [10-1] (1/5) bins 를 바꾸면 봉우리가 바뀐다
# =====================================================================
#  [요청] 소입로온도 분포가 「산 하나」 라는 보고가 올라왔는데, 칸 수를 바꿔도 그런지 봐 주세요.
#
#  새로 쓰는 것)  np.sqrt · np.histogram(값, bins=) · axes[i].hist / axes[i].set_title
#  이미 써 둔 것)  peaks(막대 높이 목록) -> 봉우리 개수
#                 봉우리 = 왼쪽·오른쪽 이웃 막대보다 높은 막대 (양 끝은 바깥쪽을 이긴 것으로 침)
#  할 일)  TODO 칸에
#    1. 줄 수와 그 제곱근을 출력 (제곱근이 bins 의 출발점)
#    2. bins 8 · 17 · 24 를 차례로 돌며, np.histogram 으로 센 개수를 peaks 에 넣어 봉우리 개수를 출력
#    3. 같은 반복 안에서 axes[i] 칸에 히스토그램을 그리고, 칸 제목을 「bins=8 / 봉우리 1개」 처럼 단다
#  규칙)  제곱근은 소수 둘째 자리 · hist 옵션 edgecolor="white"
#
#  ★ 막히면 가이드 10 의 핵심 개념 2·8 을 다시 보세요.
#  ── 힌트 ── np.histogram(값, bins=b) 은 (개수, 경계) 둘을 돌려줍니다. 개수.tolist() 를 peaks 에 넣습니다.
#             번호 i 와 bins 값 b 를 같이 돌리려면 for i, b in enumerate([8, 17, 24]): 입니다.
#
def peaks(values):
    found = 0
    for i in range(len(values)):
        left = values[i - 1] if i > 0 else -1
        right = values[i + 1] if i < len(values) - 1 else -1
        if values[i] > left and values[i] > right and values[i] > 0:
            found += 1
    return found

temp = heat["소입로온도"]
path = OUT + "10-1_bins_비교.png"
fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharex=True)

# TODO: 여기에 코드를 쓰세요 (6줄쯤)
print()
print("실습 10-1")
print(f"줄 수 {len(temp)} / 제곱근 {np.sqrt(len(temp)):.2f}")  # √줄수 = bins 출발점
for i, b in enumerate([8, 17, 24]):  # i = 칸 번호(0,1,2), b = bins 값
    counts, edges = np.histogram(temp, bins=b)  # 그림 없이 칸별 개수·경계만 계산
    n_peak = peaks(counts.tolist())  # 양옆보다 높은 막대 수 = 봉우리
    print(f"bins={b} / 봉우리 {n_peak}개")
    axes[i].hist(temp, bins=b, edgecolor="white")  # i번 칸에 히스토그램, 막대 테두리 흰색
    axes[i].set_title(f"bins={b} / 봉우리 {n_peak}개")  # i번 칸 제목

for ax in axes:
    ax.set_xlabel("소입로온도(℃)")
axes[0].set_ylabel("줄 수")
fig.suptitle("같은 소입로온도, bins 만 다르게")
fig.tight_layout()
fig.savefig(path)
plt.close(fig)
print("저장:", os.path.basename(path), os.path.exists(path))

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    줄 수 297 / 제곱근 17.23
#    bins=8 / 봉우리 1개
#    bins=17 / 봉우리 3개
#    bins=24 / 봉우리 7개
#    저장: 10-1_bins_비교.png True
#  (같은 데이터인데 봉우리가 1 · 3 · 7 개입니다. 「산 하나」 는 bins=8 일 때만의 결론입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [10-2] (2/5) 제어출력 박스플롯을 손으로 검산
# =====================================================================
#  [요청] 제어출력 박스플롯 한 장 주세요. 그림이 점으로 찍은 개수가 손계산과 맞는지도요.
#
#  새로 쓰는 것)  plt.boxplot([값], patch_artist=True) · box["fliers"]
#  할 일)  TODO 칸에
#    1. Q1·Q3·IQR 과 아래 한계(Q1 - 1.5×IQR)를 구한다 (08단원)
#    2. Q1·중앙값·Q3 를 출력하고, 아래 한계와 그보다 작은 값의 개수를 출력
#    3. 박스플롯을 그려 box 로 받고, 그림이 찍은 점 개수를 출력
#  규칙)  Q1·중앙값·Q3 는 소수 첫째 자리 · 아래 한계는 소수 둘째 자리
#
#  ★ 막히면 가이드 10 의 핵심 개념 4 를 다시 보세요.
#  ── 힌트 ── box = plt.boxplot(...) 으로 받으면 len(box["fliers"][0].get_ydata()) 가 그림이 찍은 점 개수입니다.
#
ctrl = heat["제어출력"]
path = OUT + "10-2_제어출력_박스플롯.png"
plt.figure(figsize=(5, 5))

# TODO: 여기에 코드를 쓰세요 (8줄쯤)
print()
print("실습 10-2")
q1 = ctrl.quantile(0.25)  # 25% 지점 값
q3 = ctrl.quantile(0.75)  # 75% 지점 값
low = q1 - 1.5 * (q3 - q1)  # 아래 한계 = Q1 - 1.5 x IQR (08단원)
print(f"Q1 {q1:.1f} / 중앙값 {ctrl.median():.1f} / Q3 {q3:.1f}")
print(f"아래 한계 {low:.2f} 보다 작은 값 {(ctrl < low).sum()}개")  # 손계산으로 센 이상치
box = plt.boxplot([ctrl], patch_artist=True)  # 박스플롯을 그리고 그린 조각들을 box 로 받음
print(f"그림이 찍은 점 {len(box['fliers'][0].get_ydata())}개")  # 그림이 이상치로 찍은 점의 개수

plt.xticks([1], ["제어출력"])
plt.title("제어출력 박스플롯")
plt.ylabel("제어출력")
plt.tight_layout()
plt.savefig(path)
plt.close()
print("저장:", os.path.basename(path), os.path.exists(path))

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    Q1 72.9 / 중앙값 81.2 / Q3 90.4
#    아래 한계 46.65 보다 작은 값 16개
#    그림이 찍은 점 16개
#    저장: 10-2_제어출력_박스플롯.png True
#  (위 한계는 116.65 라 100 을 못 넘는 제어출력에선 위쪽 점이 없습니다. 16개 점은 전부 아래쪽입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [10-3] (3/5) 평균 막대는 흩어짐을 숨긴다 -- 라인별 세정기
# =====================================================================
#  [요청] 세 라인 세정기 값이 평균으로는 비슷하다던데, 흩어진 정도도 같은지 봐 주세요.
#         평균 막대(오차범위 포함)와 박스플롯을 나란히요.
#
#  새로 쓰는 것)  .reindex(목록) · bar(..., yerr=, capsize=) · sns.boxplot(data=, x=, y=, order=, ax=)
#  할 일)  TODO 칸에
#    1. 라인별 세정기 평균·표준편차를 구해 order 순서로 맞춘다
#    2. 왼쪽 칸(axes[0])에 평균 막대 + 표준편차 오차범위, 오른쪽 칸(axes[1])에 seaborn 박스플롯
#    3. 라인마다 평균·표준편차를 출력하고, 평균의 (최대 - 최소) 와 표준편차의 (최대 / 최소) 를 출력
#  규칙)  capsize=8 · 평균·평균 차이는 소수 둘째 자리 · 표준편차는 셋째 자리 · 배수는 첫째 자리
#
#  ★ 막히면 가이드 10 의 핵심 개념 5 와 치트시트의 sns.boxplot 줄을 다시 보세요.
#  ── 힌트 ── seaborn 함수에 ax=axes[1] 을 넘기면 그 칸에 그립니다.
#
order = ["주간", "야간", "특근"]
path = OUT + "10-3_라인별_세정기.png"
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

# TODO: 여기에 코드를 쓰세요 (7줄쯤)
print()
print("실습 10-3")
wash_mean = heat.groupby("라인")["세정기"].mean().reindex(order)  # 라인별 평균을 주간·야간·특근 순서로
wash_std = heat.groupby("라인")["세정기"].std().reindex(order)  # 라인별 표준편차도 같은 순서로
axes[0].bar(order, wash_mean, yerr=wash_std, capsize=8)  # 왼쪽 칸: 평균 막대 + 위아래로 표준편차만큼 수염
sns.boxplot(data=heat, x="라인", y="세정기", order=order, ax=axes[1])  # 오른쪽 칸: 라인별 박스플롯
for line in order:
    print(f"{line} 평균 {wash_mean[line]:.2f} / 표준편차 {wash_std[line]:.3f}")
# 평균은 '차이(빼기)', 표준편차는 '배수(나누기)'로 비교
print(f"평균 차이 {wash_mean.max() - wash_mean.min():.2f} / 표준편차 차이 {wash_std.max() / wash_std.min():.1f}배")

axes[0].set_ylim(60, 72)
axes[0].set_title("평균 막대 + 오차범위(수염은 표준편차, 축 60 부터)")
axes[0].set_xlabel("라인")
axes[0].set_ylabel("세정기")
axes[1].set_title("라인별 세정기 박스플롯")
fig.suptitle("라인별 세정기: 평균 막대 vs 박스플롯")
fig.tight_layout()
fig.savefig(path)
plt.close(fig)
print("저장:", os.path.basename(path), os.path.exists(path))

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    주간 평균 67.03 / 표준편차 1.570
#    야간 평균 66.28 / 표준편차 0.687
#    특근 평균 67.63 / 표준편차 2.060
#    평균 차이 1.35 / 표준편차 차이 3.0배
#    저장: 10-3_라인별_세정기.png True
#  (평균은 1.35 차이로 비슷한데 흩어짐은 3배입니다. png 오른쪽의 주간 상자 아래 점들은 평균 막대에선 안 보입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [10-4] (4/5) 개수와 비율은 다른 질문 -- 라인 x 판정
# =====================================================================
#  [요청] 라인별 판정 건수를 쌓은 막대 하나, 이상 비율 막대 하나로 그려 주세요.
#         쌓은 막대에선 이상이 너무 작아서 안 보인다는 말이 있어서요.
#
#  새로 쓰는 것)  groupby([...]).size().unstack(fill_value=0) · bar(..., bottom=)
#  할 일)  TODO 칸에
#    1. 라인 x 판정 교차표를 만들고 lines 순서로 맞춘다
#    2. 이상 비율 = 이상 / 그 라인 합 × 100
#    3. 왼쪽 칸에 정상 막대, 그 위에 이상 막대를 쌓는다 (label 은 "정상"·"이상")
#    4. 오른쪽 칸에 이상 비율 막대 (color="tab:red")
#    5. 라인마다 「이상 건수/줄 수」 와 비율을 출력
#  규칙)  비율은 소수 첫째 자리
#
#  ★ 막히면 가이드 10 의 핵심 개념 6 을 다시 보세요.
#  ── 힌트 ── 줄마다(라인마다) 합은 cross.sum(axis=1), 한 라인의 합은 cross.loc[라인].sum() 입니다.
#
lines = ["주간", "야간", "특근"]
path = OUT + "10-4_라인별_판정.png"
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

# TODO: 여기에 코드를 쓰세요 (7줄쯤)
print()
print("실습 10-4")
# (라인, 판정) 짝마다 줄 수 -> 판정을 열로 펼침, 없는 짝은 0 -> 라인 순서 맞추기
cross = heat.groupby(["라인", "판정"]).size().unstack(fill_value=0).reindex(lines)
rate = cross["이상"] / cross.sum(axis=1) * 100  # 라인마다 이상 / 그 라인 합 x 100
axes[0].bar(lines, cross["정상"], label="정상")  # 왼쪽 칸: 아래층 정상 막대
axes[0].bar(lines, cross["이상"], bottom=cross["정상"], label="이상")  # 정상 막대 꼭대기에서 시작해 이상을 쌓음
axes[1].bar(lines, rate, color="tab:red")  # 오른쪽 칸: 이상 비율 막대
for line in lines:
    print(f"{line} 이상 {cross.loc[line, '이상']}/{cross.loc[line].sum()}건 ({rate[line]:.1f}%)")

axes[0].set_title("라인별 판정 건수 (쌓은 막대)")
axes[0].set_xlabel("라인")
axes[0].set_ylabel("건수")
axes[0].legend()
axes[1].set_title("라인별 이상 비율")
axes[1].set_xlabel("라인")
axes[1].set_ylabel("이상 비율(%)")
fig.tight_layout()
fig.savefig(path)
plt.close(fig)
print("저장:", os.path.basename(path), os.path.exists(path))

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    주간 이상 7/100건 (7.0%)
#    야간 이상 3/99건 (3.0%)
#    특근 이상 2/98건 (2.0%)
#    저장: 10-4_라인별_판정.png True
#  (png 왼쪽에선 이상이 막대 꼭대기에 얇게 붙어 거의 안 보이고, 오른쪽에선 7.0 · 3.0 · 2.0% 차이가 보입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [10-5] (5/5) 공정 리포트 한 장 (2x2) -- 마무리
# =====================================================================
#  [요청] 열처리 공정 기록으로 리포트 한 장 만들어 주세요. 빈 칸은 열 평균으로 채우고,
#         분포·라인별 이상 비율·관계·라인별 OP값을 네 칸에 넣어 주세요.
#
#  새로 쓰는 것)  plt.subplots(2, 2) 의 axes[행][열]
#                (나머지는 앞 문제 것: hist(10-1) · 교차표와 비율(10-4) · map 과 scatter(9-4) · sns.boxplot(10-3)
#                 · 빈 칸 평균 채우기는 가이드 09 실습 7)
#  받는 것)  data/17_열처리_공정.csv (이미 proc 로 읽어 뒀습니다. 120줄, 빈 칸 25개, result 는 정상·이상)
#  할 일)  TODO 칸에
#    1. 숫자 열의 빈 칸을 그 열 평균으로 채운 filled 를 만들고, 채우기 전후 빈 칸 수를 출력
#    2. [0][0] 소입로온도1존 히스토그램 (bins=11, edgecolor="white")
#    3. [0][1] 라인별 이상 비율 막대 (color="tab:red") -- 10-4 처럼 교차표에서 비율을 구함
#    4. [1][0] 소입로온도1존(가로)-OP값(세로) 산점도, result 로 색 (alpha=0.6)
#    5. [1][1] sns.boxplot 라인별 OP값 (order=lines)
#    6. 라인마다 이상 비율, 그리고 소입로온도1존-OP값 상관계수를 출력
#  규칙)  색 {"정상": "tab:blue", "이상": "tab:red"} · 비율은 소수 첫째 자리 · 상관계수는 round(, 3)
#
#  ★ 막히면 가이드 10 의 핵심 개념 8 과 연습문제 길잡이 실습 ② 를 다시 보세요.
#  ── 힌트 ── 빈 칸 채우기는 proc.fillna(proc.mean(numeric_only=True)) 입니다. 글자 열(라인·result)은 그대로 남습니다.
#
proc = pd.read_csv("17_열처리_공정.csv", encoding="utf-8-sig")
lines = ["주간", "야간"]
path = OUT + "10-5_공정_리포트.png"
fig, axes = plt.subplots(2, 2, figsize=(12, 8.5))

# TODO: 여기에 코드를 쓰세요 (12줄쯤)
print()
print("실습 10-5")
filled = proc.fillna(proc.mean(numeric_only=True))  # 숫자 열 빈 칸을 그 열 평균으로 (글자 열은 그대로)
print(f"빈 칸 {proc.isna().sum().sum()}개 -> {filled.isna().sum().sum()}개")
axes[0][0].hist(filled["소입로온도1존"], bins=11, edgecolor="white")  # 왼쪽 위: 분포
cross = filled.groupby(["라인", "result"]).size().unstack(fill_value=0).reindex(lines)  # 라인 x 결과 교차표
rate = cross["이상"] / cross.sum(axis=1) * 100  # 라인별 이상 비율(%)
axes[0][1].bar(lines, rate, color="tab:red")  # 오른쪽 위: 이상 비율 막대
colors = filled["result"].map({"정상": "tab:blue", "이상": "tab:red"})  # 결과를 색 이름으로
axes[1][0].scatter(filled["소입로온도1존"], filled["OP값"], c=colors, alpha=0.6)  # 왼쪽 아래: 산점도
sns.boxplot(data=filled, x="라인", y="OP값", order=lines, ax=axes[1][1])  # 오른쪽 아래: 라인별 박스플롯
for line in lines:
    print(f"{line} 이상 비율 {rate[line]:.1f}%")
print("소입로온도1존-OP값 상관계수", round(filled["소입로온도1존"].corr(filled["OP값"]), 3))

axes[0][0].set_title("소입로온도1존 분포 (bins=11)")
axes[0][0].set_xlabel("소입로온도1존(℃)")
axes[0][1].set_title("라인별 이상 비율(%)")
axes[1][0].set_title("소입로온도1존과 OP값 (빨강 = 이상)")
axes[1][0].set_xlabel("소입로온도1존(℃)")
axes[1][0].set_ylabel("OP값")
axes[1][1].set_title("라인별 OP값")
fig.suptitle("열처리 공정 리포트 (빈 칸은 열 평균으로 채움)")
fig.tight_layout()
fig.savefig(path, dpi=120)
plt.close(fig)
print("저장:", os.path.basename(path), os.path.exists(path))

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    빈 칸 25개 -> 0개
#    주간 이상 비율 5.0%
#    야간 이상 비율 13.3%
#    소입로온도1존-OP값 상관계수 -0.764
#    저장: 10-5_공정_리포트.png True
#  (산점도 칸의 빨간 점(이상)이 양 끝에 몰려 있습니다. 상관계수 -0.764 는 그 흘러내리는 모양을 숫자로 쓴 것입니다)
# ---------------------------------------------------------------------
