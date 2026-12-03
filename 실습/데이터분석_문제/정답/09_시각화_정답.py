# =====================================================================
#  09단원 시각화 5문제 -- 정답 (TODO 칸을 채운 모습)
# =====================================================================
#  푸는 법)
#   1. TODO 아래에 코드를 쓰고 저장한 뒤, 데이터분석_문제 폴더에서 돌립니다.
#        맥      python3 문제/09_시각화_문제.py
#        윈도우  py 문제\09_시각화_문제.py
#   2. 「이렇게 나오면 맞습니다」 칸과 글자 하나까지 같으면 맞습니다.
#      칸 안의 ( ) 줄은 설명입니다. 화면에는 안 나옵니다.
#   3. 그래프의 도화지·제목·축 이름·범례·저장 줄은 이미 써 뒀습니다.
#      여러분은 TODO 칸에 「무엇을 어떤 그래프로 그릴지」 와 「숫자 출력」 만 씁니다.
#   4. 막히면 「★ 막히면」 에 적힌 가이드 부분을 다시 보세요. 가이드에 없는 도구가
#      필요한 문제에만 힌트가 한 줄 있습니다.
#   5. 그래프는 창으로 뜨지 않습니다. 실습/데이터분석_문제/outputs/ 에 png 로 저장되니
#      다 돌린 뒤 그 폴더에서 열어 보세요.
#      (TODO 를 비운 채 돌리면 빈 그림이 저장되고 범례 경고가 뜰 수 있습니다. 정상입니다)
# =====================================================================

import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data"))
# 위 두 줄은 이미 써 뒀습니다. 지우지 마세요.
# 저장소의 data 폴더를 작업 폴더로 잡아 줍니다.

import pandas as pd
import matplotlib
matplotlib.use("Agg")  # 창을 띄우지 않고 파일로만 저장
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "Malgun Gothic"  # 맥은 'AppleGothic'
plt.rcParams["axes.unicode_minus"] = False

OUT = "../실습/데이터분석_문제/outputs/"
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv("17_열처리.csv", encoding="utf-8-sig")
# 여기까지도 이미 써 뒀습니다. 다섯 문제 모두 이 df 를 씁니다.
# data/17_열처리.csv : 머리줄 「측정시각,배치,온도,OP값,CP값,상태」, 44줄 (로트A 15 · 로트B 15 · 로트C 14)
# 창을 띄우지 않으니 「찍고 > 보여준다」 의 show 자리에는 plt.close() 가 들어가 있습니다.


# =====================================================================
# [9-1] (1/5) 로트B 온도 선 그래프
# =====================================================================
#  [요청] 로트B 온도가 시간 따라 어떻게 갔는지 선 그래프 한 장 주세요. 언제 제일 높았는지도요.
#
#  새로 쓰는 것)  plt.plot(x, y) · color= / linestyle= / marker= · label=
#  할 일)  TODO 칸에
#    1. 로트B 줄만 고른다
#    2. 측정시각-온도 선을 그린다
#    3. 줄 수, 최고 온도와 그때 측정시각을 한 줄로 출력
#  규칙)  plot 옵션  color="tab:orange", linestyle="--", marker="o", label="로트B"
#         최고 온도는 파일에 적힌 그대로
#
#  ★ 막히면 가이드 09 의 핵심 개념 2·3 을 다시 보세요.
#  ── 힌트 ── 가장 큰 값의 「줄 이름」 은 idxmax() 가 줍니다(06단원). 그 이름을 .loc[이름, "열"] 에 넣습니다.
#
path = OUT + "9-1_로트B_온도.png"
plt.figure(figsize=(10, 4))                 # 펴고 (이미 써 뒀습니다)

lot_b = df[df["배치"] == "로트B"]
plt.plot(lot_b["측정시각"], lot_b["온도"], color="tab:orange", linestyle="--", marker="o", label="로트B")
top = lot_b["온도"].idxmax()
print(f"로트B {len(lot_b)}줄 / 최고 {lot_b.loc[top, '온도']}℃ ({lot_b.loc[top, '측정시각']})")

# 달고 > 찍고 (이미 써 뒀습니다)
plt.title("로트B 측정시각별 온도 변화")
plt.xlabel("측정시각")
plt.ylabel("온도(℃)")
plt.xticks(rotation=45)
plt.legend()                                # label= 을 줬어야 범례가 나옵니다
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(path)
plt.close()
print("저장:", os.path.basename(path), os.path.exists(path))

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    로트B 15줄 / 최고 862.9℃ (10:40)
#    저장: 9-1_로트B_온도.png True
#  (「저장:」 줄은 이미 써 둔 코드가 찍습니다. png 를 열어 10:40 이 가장 높은지 확인하세요)
# ---------------------------------------------------------------------


# =====================================================================
# [9-2] (2/5) 배치별 평균 OP값 막대 그래프
# =====================================================================
#  [요청] 배치마다 OP값 평균을 막대로 비교해 주세요. 막대 위에 숫자도 찍어 주시고요.
#
#  새로 쓰는 것)  plt.bar(항목, 값) · plt.text(x, y, 글자, ha=, va=)
#  할 일)  TODO 칸에
#    1. 배치별 평균 OP값을 구한다 (06단원 groupby)
#    2. 막대를 그린다
#    3. 배치마다 막대 위에 평균을 글자로 얹고, 화면에도 한 줄씩 출력
#  규칙)  bar 옵션  color="tab:blue", width=0.6
#         text 옵션  ha="center", va="bottom" · 평균은 소수 첫째 자리
#
#  ★ 막히면 가이드 09 의 핵심 개념 5 와 연습문제 길잡이 실습 4 를 다시 보세요.
#  ── 힌트 ── 글자 막대에서는 plt.text 의 x 자리에 막대 이름(예: "로트A")을 그대로 넣으면 그 막대 위에 놓입니다.
#
path = OUT + "9-2_배치별_OP값.png"
plt.figure(figsize=(6, 4))

op_mean = df.groupby("배치")["OP값"].mean()
plt.bar(op_mean.index, op_mean.values, color="tab:blue", width=0.6)
for name in op_mean.index:
    plt.text(name, op_mean[name], f"{op_mean[name]:.1f}", ha="center", va="bottom")
    print(f"{name} 평균 OP값 {op_mean[name]:.1f}")

plt.title("배치별 평균 OP값")
plt.xlabel("배치")
plt.ylabel("평균 OP값(%)")
plt.tight_layout()
plt.savefig(path)
plt.close()
print("저장:", os.path.basename(path), os.path.exists(path))

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    로트A 평균 OP값 81.9
#    로트B 평균 OP값 75.8
#    로트C 평균 OP값 69.6
#    저장: 9-2_배치별_OP값.png True
# ---------------------------------------------------------------------


# =====================================================================
# [9-3] (3/5) 온도 히스토그램과 벗어난 줄
# =====================================================================
#  [요청] 온도가 어디쯤 몰려 있는지 분포 그림 주세요. 평균에서 표준편차 2배 넘게 벗어난
#         자리에 선을 긋고, 그 밖으로 나간 줄이 몇 개인지 세어 주세요.
#
#  새로 쓰는 것)  plt.hist(값, bins=) · counts, edges, _ = plt.hist(...) · plt.axvline(x=)
#  할 일)  TODO 칸에
#    1. 온도 히스토그램을 그리면서 칸별 개수를 받아, 정수 목록과 합을 출력
#    2. 아래 끝(평균 - 2×표준편차)·위 끝(평균 + 2×표준편차)을 구해 세로선 두 개를 긋는다
#    3. 두 끝과, 그 밖으로 나간 줄 수를 한 줄로 출력
#  규칙)  bins=8 · 세로선 color="red", linestyle="--" · 끝은 소수 둘째 자리
#
#  ★ 막히면 가이드 09 의 핵심 개념 6 과 연습문제 길잡이 실습 5 를 다시 보세요.
#  ── 힌트 ── counts 는 소수(8.0 같은)로 나옵니다. [int(c) for c in counts] 로 정수 목록을 만듭니다.
#
path = OUT + "9-3_온도_분포.png"
plt.figure(figsize=(7, 4))

counts, edges, _ = plt.hist(df["온도"], bins=8)
print("칸별 줄 수:", [int(c) for c in counts], "합", int(counts.sum()))
low = df["온도"].mean() - 2 * df["온도"].std()
high = df["온도"].mean() + 2 * df["온도"].std()
plt.axvline(x=low, color="red", linestyle="--")
plt.axvline(x=high, color="red", linestyle="--")
out = df[(df["온도"] < low) | (df["온도"] > high)]
print(f"아래 끝 {low:.2f} / 위 끝 {high:.2f} / 벗어난 줄 {len(out)}개")

plt.title("온도 분포 (bins=8, 빨간 선은 평균 ± 2×표준편차)")
plt.xlabel("온도(℃)")
plt.ylabel("줄 수")
plt.tight_layout()
plt.savefig(path)
plt.close()
print("저장:", os.path.basename(path), os.path.exists(path))

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    칸별 줄 수: [1, 1, 2, 8, 21, 9, 1, 1] 합 44
#    아래 끝 855.32 / 위 끝 863.74 / 벗어난 줄 3개
#    저장: 9-3_온도_분포.png True
#  (합 44 가 전체 줄 수와 같아야 빠짐없이 센 것입니다. png 의 빨간 선 밖 막대가 그 3줄입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [9-4] (4/5) 상태별 색을 입힌 산점도
# =====================================================================
#  [요청] 온도랑 OP값이 같이 움직이는지 산점도로 봐 주세요. 승온 줄은 색을 달리 해 주시고요.
#
#  새로 쓰는 것)  df["상태"].map({...}) · plt.scatter(x, y, c=, alpha=)
#  할 일)  TODO 칸에
#    1. 상태를 색 이름으로 바꾼 colors 를 만들고, 색 개수와 빈 칸 수를 출력
#    2. 온도(가로)-OP값(세로) 산점도를 colors 로 칠해 그린다
#    3. OP값이 90 보다 큰 줄 수, 온도-OP값 상관계수를 출력
#  규칙)  색  {"정상": "tab:blue", "승온": "tab:orange"} · alpha=0.6 · 상관계수는 round(, 3)
#         OP값 90 기준선은 이미 써 뒀습니다
#
#  ★ 막히면 가이드 09 의 핵심 개념 7 과 연습문제 길잡이 실습 6 을 다시 보세요.
#  ── 힌트 ── 점마다 색을 따로 주려면 plt.scatter(x, y, c=색목록) 처럼 c= 에 줄 수만큼의 색을 넘깁니다.
#
path = OUT + "9-4_온도_OP값.png"
plt.figure(figsize=(7, 5))

colors = df["상태"].map({"정상": "tab:blue", "승온": "tab:orange"})
print(f"색 {len(colors)}개 / 빈 칸 {colors.isna().sum()}개")
plt.scatter(df["온도"], df["OP값"], c=colors, alpha=0.6)
print(f"OP값 90 넘는 줄 {(df['OP값'] > 90).sum()}개")
print("온도-OP값 상관계수", round(df["온도"].corr(df["OP값"]), 3))

plt.axhline(y=90, color="red", linestyle="--")
plt.title("온도와 OP값 (파랑 정상 · 주황 승온, 빨간 선 OP값 90)")
plt.xlabel("온도(℃)")
plt.ylabel("OP값(%)")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(path)
plt.close()
print("저장:", os.path.basename(path), os.path.exists(path))

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    색 44개 / 빈 칸 0개
#    OP값 90 넘는 줄 10개
#    온도-OP값 상관계수 -0.783
#    저장: 9-4_온도_OP값.png True
#  (점이 오른쪽 아래로 흘러내립니다. 그 모양을 숫자 하나로 쓴 게 -0.783 입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [9-5] (5/5) 배치 리포트 한 장 (1x2) -- 마무리
# =====================================================================
#  [요청] 회의에 붙일 리포트 한 장 주세요. 왼쪽엔 세 배치 온도 선, 오른쪽엔 배치별 평균 온도
#         막대요. 평균 차이가 실제로 몇 % 인지도 알려 주세요.
#
#  새로 쓰는 것)  plt.subplot(행, 열, 번호) · plt.ylim(아래, 위)
#                (나머지는 9-1 의 plot·label, 9-2 의 bar 를 다시 씁니다)
#  할 일)
#    TODO ① 왼쪽 칸을 고르고, 세 배치를 로트A·로트B·로트C 순서로 반복하며 선을 그린다
#           배치마다 평균과 최저 온도를 한 줄씩 출력
#    TODO ② 오른쪽 칸을 고르고, 배치별 평균 온도 막대를 그린 뒤 세로축을 855~862 로 자른다
#           평균 차이(최대 - 최소)와 그것이 최소 평균의 몇 % 인지 출력
#  규칙)  선마다 marker="o", label=배치 · 막대 color=["tab:blue", "tab:orange", "tab:green"]
#         평균·차이·% 는 소수 둘째 자리 · 최저 온도는 파일에 적힌 그대로
#
#  ★ 막히면 가이드 09 의 핵심 개념 8 과 「자주 하는 실수」 의 로트C 함정을 다시 보세요.
#  ── 힌트 ── 막대 색을 막대마다 다르게 주려면 color=[색1, 색2, 색3] 처럼 목록을 넘깁니다.
#
path = OUT + "9-5_배치_리포트.png"
plt.figure(figsize=(13, 4.5))

plt.subplot(1, 2, 1)
for lot in ["로트A", "로트B", "로트C"]:
    part = df[df["배치"] == lot]
    plt.plot(part["측정시각"], part["온도"], marker="o", label=lot)
    print(f"{lot} 평균 {part['온도'].mean():.2f}℃ / 최저 {part['온도'].min()}℃")

plt.title("배치별 측정시각별 온도 변화")
plt.xlabel("측정시각")
plt.ylabel("온도(℃)")
plt.xticks(rotation=45)
plt.legend(loc="lower right")
plt.grid(True, alpha=0.3)

plt.subplot(1, 2, 2)
means = df.groupby("배치")["온도"].mean()
plt.bar(means.index, means.values, color=["tab:blue", "tab:orange", "tab:green"])
plt.ylim(855, 862)
print(f"평균 차이 {means.max() - means.min():.2f}℃ = {(means.max() - means.min()) / means.min() * 100:.2f}%")

plt.title("배치별 평균 온도 (세로축 855 부터)")
plt.xlabel("배치")
plt.ylabel("평균 온도(℃)")
plt.suptitle("열처리 배치 리포트")
plt.tight_layout()
plt.savefig(path)
plt.close()
print("저장:", os.path.basename(path), os.path.exists(path))

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    로트A 평균 858.42℃ / 최저 852.1℃
#    로트B 평균 859.81℃ / 최저 857.6℃
#    로트C 평균 860.42℃ / 최저 857.1℃
#    평균 차이 2.00℃ = 0.23%
#    저장: 9-5_배치_리포트.png True
#  (오른쪽 막대에선 로트C 가 로트A 의 몇 배처럼 보이지만 실제 차이는 0.23% 입니다. 그래서 제목에 축을 밝힙니다)
#  (png 왼쪽 가로축이 09:00 부터 11:20 까지 순서대로면 로트A 를 먼저 그린 것입니다)
# ---------------------------------------------------------------------
