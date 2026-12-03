# =====================================================================
#  09. 시각화 - 그래프 읽고 그리기  (교재 17단원)
# =====================================================================
#  한 줄 요약: 숫자표로는 안 보이던 걸 그래프(선·막대·히스토그램·산점도)로 찾고,
#              찾은 걸 다시 숫자로 확인하는 단원이야.
#  왜 배워?: 배치별 평균 온도는 858.42 · 859.81 · 860.42 로 셋 다 비슷해.
#            그런데 선 그래프를 그리면 로트A 가 10:10 과 11:00 에 푹 꺼지고, 로트C 는 09:30 에
#            혼자 솟는 게 바로 보여. 평균이 비슷해도 지나온 길은 다르고, 그 길을 보여 주는 게 그래프야.
#  보는 법: 위에서부터 읽으면서 py 09_시각화.py 로 돌려 봐. 섹션마다 [실제 화면] 이랑 비교해.
#           그림은 창 대신 그림 폴더(outputs\데이터분석_가이드\그림)에 09_*.png 로 저장돼. 열어서 같이 봐.
#  이 파일에서 할 것:
#    1) 숫자표의 한계          2) 그래프 4단계와 한글 글꼴    3) plot 은 짝지어 잇기
#    4) 선 꾸미기              5) 여러 선 겹치기(label·legend) 6) 글자 x축 함정
#    7) 읽히는 그래프(figure·title·savefig)  8) 막대 그래프   9) 히스토그램
#    10) 산점도                11) subplot                     12) 치트시트·실수·연습문제·한 줄 정리
# =====================================================================

import os
import warnings

import matplotlib

matplotlib.use("Agg")  # 창을 안 띄우고 파일로만 그리는 모드. 이 파일은 끝까지 멈추지 않고 돌게 하려고 써
import matplotlib.pyplot as plt  # 그래프 도구. 모두가 plt 라고 불러
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))   # 이 파일이 있는 폴더
DATA = os.path.join(HERE, "..", "..", "data")         # 저장소 맨 위의 data 폴더
os.chdir(DATA)  # 이제 pd.read_csv("17_열처리.csv") 처럼 파일 이름만 써도 돼

OUT = os.path.join(HERE, "outputs", "그림")
os.makedirs(OUT, exist_ok=True)  # exist_ok 가 없으면 두 번째 실행부터 FileExistsError

# 한글 글꼴: 이걸 안 하면 제목·축 이름의 한글이 네모(□)로 나와. 맥이면 "AppleGothic"
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False  # 음수 빼기 기호(-)가 네모로 깨지는 것 방지


def snap(fname):
    """수업에선 plt.show() 로 창을 띄워. 여기선 그 자리에서 파일로 찍고 치운다."""
    plt.savefig(os.path.join(OUT, fname), dpi=100)  # 찍고
    plt.close()  # 창을 닫은 것과 같은 상태. 안 치우면 다음 그림이 같은 도화지에 겹쳐


df = pd.read_csv("17_열처리.csv", encoding="utf-8-sig")  # 44행 6열 열처리 로그
lot_a = df[df["배치"] == "로트A"]
lot_b = df[df["배치"] == "로트B"]
lot_c = df[df["배치"] == "로트C"]


# =====================================================================
# 1. 숫자표로는 어디까지 보이나
# =====================================================================
# 그래프 전에 표부터 봐. 평균은 셋 다 858~860 으로 비슷한데 min·max 는 꽤 달라.
# "무슨 일이 있었다"는 건 알겠는데 "언제" 있었는지는 이 표로 몰라. 그걸 그래프가 보여 줘.
print("[1] 표 크기:", df.shape)
print(df.groupby("배치")["온도"].agg(["min", "max", "mean"]).round(2).to_string())
print("로트C 앞 두 시각:", lot_c["측정시각"].head(2).tolist())
# [실제 화면]
#    [1] 표 크기: (44, 6)
#           min    max    mean
#    배치
#    로트A  852.1  861.9  858.42
#    로트B  857.6  862.9  859.81
#    로트C  857.1  865.6  860.42
#    로트C 앞 두 시각: ['09:10', '09:20']
# [읽는 법] 평균 차이는 최대 2도인데 로트A 는 852.1 까지 내려갔고 로트C 는 865.6 까지 올랐어.
#   로트C 는 09:00 측정이 없어서 14줄이야. 이 한 줄 차이가 6번 섹션에서 그래프를 망가뜨려.


# =====================================================================
# 2. 그래프 4단계 - 그리고 나서 show
# =====================================================================
# 순서는 늘 같아. 준비 → 그리기(plot) → 꾸미기(title 등) → 보여주기(show).
# 수업 컴퓨터에선 이렇게 쳐.
#   import matplotlib.pyplot as plt
#   plt.plot([1, 2, 3], [862, 865, 872])  # 그리기 - 아직 창 안 뜸
#   plt.show()                            # 이 줄에서 창이 뜸. 창을 닫아야 다음 줄이 실행돼
# 이 파일은 plt.show() 자리에 snap("파일.png") 를 써서 창 대신 그림 파일로 남겨.
# 한글이 네모로 나오면 글꼴 문제야. 파일 맨 위 plt.rcParams["font.family"] 줄을 봐.
plt.plot([1, 2, 3], [862, 865, 872])
print("[2] 그린 선 개수:", len(plt.gca().get_lines()))  # gca = 지금 그리고 있는 칸
snap("09_02_첫그래프.png")
# [실제 화면]
#    [2] 그린 선 개수: 1
# [읽는 법] plot 줄에선 겉으로 아무 일도 안 일어나. 선은 이미 칸 안에 1개 들어가 있고,
#   show(여기선 snap)를 만나야 눈에 보여.


# =====================================================================
# 3. plot 은 "짝지어 잇기"
# =====================================================================
# plt.plot(x, y) 는 x·y 를 같은 순서끼리 짝지어 점을 만들고, 순서대로 이어.
# 그래서 시간처럼 이어지는 변화에 어울려.
# x 를 빼면 x축은 0 부터 세. 판다스 열(Series)만 넣으면 그 열의 번호(인덱스)가 x 가 돼.
print("[3] 로트C 의 인덱스(번호):", lot_c.index.min(), "~", lot_c.index.max())
plt.plot(lot_c["온도"])  # x 를 안 줬어 → 가로축이 30~43
print("    가로축 범위:", [round(v) for v in plt.gca().get_xlim()])
snap("09_03_x없이.png")
# 두 리스트 길이가 다르면 짝이 안 맞아서 에러가 나.
#   plt.plot([1, 2, 3], [1, 2])   <- ValueError: x and y must have same first dimension, but have shapes (3,) and (2,)
# [실제 화면]
#    [3] 로트C 의 인덱스(번호): 30 ~ 43
#        가로축 범위: [29, 44]
# [읽는 법] 로트C 는 원래 표의 30~43번 줄이라 가로축도 30 근처에서 시작해(여백 때문에 29~44).
#   0 부터 시작하는 게 아니라는 거, 처음 보면 헷갈려.


# =====================================================================
# 4. 선 꾸미기 - color · linestyle · marker
# =====================================================================
# 옵션은 옷만 바꿔. 데이터는 그대로야.
# marker 는 "여기가 실제로 잰 자리"라는 표시. 점 사이 선은 그냥 이어 놓은 거야.
plt.plot([1, 2, 3, 4, 5], [855, 857, 860, 862, 865], color="red", linestyle="--", marker="o")
line = plt.gca().get_lines()[0]
print("[4] 색:", line.get_color(), "/ 선 모양:", line.get_linestyle(), "/ 점:", line.get_marker())
snap("09_04_꾸미기.png")
# [실제 화면]
#    [4] 색: red / 선 모양: -- / 점: o
# [읽는 법] 넣은 옵션이 그대로 선에 붙어 있어. "#1f77b4" 같은 16진수 색 코드도 color 에 넣을 수 있어.


# =====================================================================
# 5. 여러 선 겹치기 - label 과 legend 는 짝
# =====================================================================
# show 전까지 plot 을 여러 번 쓰면 한 그래프에 겹쳐.
# label 은 선에 이름표 붙이기, legend(범례)는 그 이름표를 보여 주는 상자야.
plt.plot(lot_a["측정시각"], lot_a["온도"], label="로트A")
plt.plot(lot_b["측정시각"], lot_b["온도"], label="로트B")
plt.legend(loc="lower left")  # 이 줄이 있어야 범례가 떠. loc 로 자리를 고를 수 있어
snap("09_05_두배치.png")
print("[5] 로트A 가 푹 꺼진 두 줄")
print(lot_a[lot_a["온도"] < 855][["측정시각", "온도", "OP값", "상태"]].to_string(index=False))
# [실제 화면]
#    [5] 로트A 가 푹 꺼진 두 줄
#     측정시각    온도   OP값 상태
#    10:10 852.1  92.0 승온
#    11:00 854.3 100.0 승온
# [읽는 법] 그림에서 파란 선(로트A)만 10:10 과 11:00 에 꺼져. 표로 확인하면 둘 다 '승온'이고
#   OP값이 92.0, 100.0 으로 높아. 온도가 떨어지자 출력을 올려 다시 데우는 중으로 읽혀.

# legend 만 쓰고 label 을 안 주면 범례 대신 경고가 떠. 경고 문구를 잡아서 찍어 볼게.
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    plt.plot([1, 2, 3])
    plt.legend()
plt.close()
print("[5-1] label 없이 legend:", caught[0].message)
# 반대로 label 만 쓰고 legend 를 빼먹으면? 오류도 경고도 없이 범례만 안 나와. 그래서 더 잘 놓쳐.
# [실제 화면]
#    [5-1] label 없이 legend: No artists with labels found to put in legend.  Note that artists whose label start with an underscore are ignored when legend() is called with no argument.
# [읽는 법] 그래서 label 과 legend 는 늘 짝으로 써.

# 단위가 크게 다른 열을 한 그래프에 올리면 작은 쪽이 바닥에 눌려 평평한 선이 돼.
print("[5-2] 로트C 범위  온도:", lot_c["온도"].min(), "~", lot_c["온도"].max(),
      "/ CP값:", lot_c["CP값"].min(), "~", lot_c["CP값"].max())
plt.plot(lot_c["측정시각"], lot_c["온도"], label="온도")
plt.plot(lot_c["측정시각"], lot_c["CP값"], label="CP값")
plt.legend()
snap("09_05_단위다른선.png")
# [실제 화면]
#    [5-2] 로트C 범위  온도: 857.1 ~ 865.6 / CP값: 0.446 ~ 0.482
# [읽는 법] 세로축이 0 근처부터 866 까지 잡히니까 0.45~0.48 짜리 CP값은 바닥에 붙은 일자선이 돼.
#   보정하려면 빼기·곱하기 계산식을 plot 에 바로 넣고(예: (CP값 - 0.4) * 1000), 그 사실을 범례에 적어.


# =====================================================================
# 6. 함정 - 글자 x축은 "나온 순서"대로 칸이 생긴다
# =====================================================================
# 측정시각은 숫자가 아니라 글자야. 글자 축은 크기순이 아니라 먼저 나온 순서로 칸을 만들어.
# 09:00 이 없는 로트C 를 먼저 그리면 09:00 칸이 맨 뒤로 밀려. 오류는 안 나.
plt.plot(lot_c["측정시각"], lot_c["온도"], marker="s", color="red", label="로트C")
plt.plot(lot_a["측정시각"], lot_a["온도"], marker="o", color="blue", label="로트A")
plt.legend()
order = [t.get_text() for t in plt.gca().get_xticklabels()]  # 가로축 글자 딱지를 읽어 와
print("[6] 로트C 먼저 그렸을 때 끝 두 칸:", order[-2:])
snap("09_06_함정_로트C먼저.png")

plt.plot(lot_a["측정시각"], lot_a["온도"], marker="o", color="blue", label="로트A")
plt.plot(lot_c["측정시각"], lot_c["온도"], marker="s", color="red", label="로트C")
plt.legend()
order = [t.get_text() for t in plt.gca().get_xticklabels()]
print("    로트A 먼저 그렸을 때 앞 두 칸:", order[:2])
snap("09_06_고침_로트A먼저.png")
# [실제 화면]
#    [6] 로트C 먼저 그렸을 때 끝 두 칸: ['11:20', '09:00']
#        로트A 먼저 그렸을 때 앞 두 칸: ['09:00', '09:10']
# [읽는 법] 로트C 먼저면 11:20 다음에 09:00 이 붙어서 파란 선이 왼쪽으로 되돌아가는 망가진 그림이 돼.
#   고치는 법: 모든 시각이 있는 로트A 를 먼저 그려(또는 pd.to_datetime 으로 시간 자료형으로 바꿔).


# =====================================================================
# 7. 읽히는 그래프 - 펴고 > 그리고 > 달고 > 찍고 > 보여준다
# =====================================================================
# 자리가 정해진 건 셋뿐이야. figure(도화지 크기, 인치)는 맨 앞, savefig 는 show 바로 앞, show 는 맨 뒤.
# 제목·축 이름에는 단위까지 적어. 예: '온도(℃)'.
# 수업 코드 모양:
#   plt.figure(figsize=(10, 4))                          # 펴고
#   plt.plot(lot_c["측정시각"], lot_c["온도"], marker="o")  # 그리고
#   plt.title("로트C 측정시각별 온도 변화")                  # 달고
#   plt.savefig(os.path.join(OUT, fname))                # 찍고
#   plt.show()                                           # 보여준다
# 아래는 세 배치를 반복문으로 한 장에 그린 완성형. figure 와 legend 는 반복문 밖이야.
lots = [("로트A", "blue"), ("로트B", "green"), ("로트C", "red")]  # A 를 먼저 (6번 함정)
plt.figure(figsize=(10, 4))  # 펴고
for name, color in lots:  # 그리고
    part = df[df["배치"] == name]
    plt.plot(part["측정시각"], part["온도"], color=color, marker="o", label=name)
plt.title("배치별 측정시각에 따른 온도 변화")  # 달고
plt.xlabel("측정시각")
plt.ylabel("온도(℃)")
plt.grid(True, alpha=0.3)  # 배경 격자는 흐리게
pos = list(range(0, 15, 3))  # 눈금 위치(칸 번호)
labels = [lot_a["측정시각"].iloc[p] for p in pos]  # 그 자리에 쓸 글자. 위치와 개수가 같아야 해
plt.xticks(pos, labels, rotation=45)  # 15칸 중 5칸만, 45도 기울여서
plt.legend(loc="upper left")
fname = "09_07_완성형.png"
print("[7] 도화지 크기(인치):", plt.gcf().get_size_inches().tolist(), "/ 눈금 글자:", labels)
plt.savefig(os.path.join(OUT, fname))  # 찍고 - show 보다 먼저
plt.close()  # 보여준다(창 닫기) 대신
print("    저장됨:", os.path.exists(os.path.join(OUT, fname)))
# [실제 화면]
#    [7] 도화지 크기(인치): [10.0, 4.0] / 눈금 글자: ['09:00', '09:30', '10:00', '10:30', '11:00']
#        저장됨: True
# [읽는 법] gcf = 지금 도화지. 10x4 인치로 펴졌고, 눈금은 09:00 부터 30분 간격 다섯 개만 남았어.
#   그림을 열면 로트C(빨강)가 09:30 에 혼자 솟는 게 보여.

# 실수 1) figure 를 plot 뒤에 쓰면? 크기가 바뀌는 게 아니라 빈 도화지가 한 장 더 생겨.
plt.plot(lot_c["측정시각"], lot_c["온도"])
plt.figure(figsize=(10, 4))  # <- 늦었어
print("[7-1] 열린 도화지 번호:", plt.get_fignums(), "/ 지금 도화지의 선:", len(plt.gca().get_lines()), "개")
plt.close("all")  # 남은 도화지를 전부 치우기
# [실제 화면]
#    [7-1] 열린 도화지 번호: [1, 2] / 지금 도화지의 선: 0 개
# [읽는 법] 도화지가 [1, 2] 두 장이고, 지금 칸(2번)엔 선이 0개야. 그대로 저장하면 빈 그림이 나와.

# 실수 2) show 뒤에 savefig. 창을 닫으면 그림이 치워져서 백지 png 가 저장돼. 오류도 경고도 없어.
plt.plot(lot_c["측정시각"], lot_c["온도"])
plt.close()  # 창을 닫은 상태를 흉내
plt.savefig(os.path.join(OUT, "09_07_백지_나쁜예.png"))  # 치워진 뒤에 찍으면
plt.close()
print("[7-2] 백지 파일이 완성형보다 작은가:",
      os.path.getsize(os.path.join(OUT, "09_07_백지_나쁜예.png")) < os.path.getsize(os.path.join(OUT, fname)))
# [실제 화면]
#    [7-2] 백지 파일이 완성형보다 작은가: True
# [읽는 법] 백지_나쁜예.png 를 열어 보면 진짜 빈 칸이야. 그래서 savefig 는 항상 show 바로 앞.


# =====================================================================
# 8. 막대 그래프(bar) - 선이냐 막대냐
# =====================================================================
# 판단은 한 줄: "가로축 두 칸 사이에 중간값이 있나?" 있으면 선, 없으면 막대.
# 09:00 과 09:10 사이엔 09:05 가 있지만, 로트A 와 로트B 사이엔 아무것도 없어.
# plt.bar(항목, 값) 은 둘 다 줘야 해.
#   plt.bar(["a", "b"])   <- TypeError: bar() missing 1 required positional argument: 'height'
temp_mean = df.groupby("배치")["온도"].mean()
print("[8] 배치별 평균 온도:", temp_mean.round(2).to_dict())
plt.bar(temp_mean.index, temp_mean.values, width=0.5)  # width 기본은 0.8
for i, v in enumerate(temp_mean.values):
    plt.text(i, v, format(v, ".2f"), ha="center", va="bottom")  # 막대 머리에 값 얹기
plt.ylabel("평균 온도(℃)")
snap("09_08_막대.png")
# [실제 화면]
#    [8] 배치별 평균 온도: {'로트A': 858.42, '로트B': 859.81, '로트C': 860.42}
# [읽는 법] 0 부터 그리면 세 막대 키가 거의 같아. 실제로도 거의 같은 값이야.

# 축 자르기 함정: 세로축을 858 부터 자르면 차이가 부풀려 보여.
plt.bar(temp_mean.index, temp_mean.values)
plt.ylim(858, 861)  # 세로축 자르기
plt.title("배치별 평균 온도 (세로축 858 부터)")  # 자를 거면 밝혀
snap("09_08_축자르기.png")
bar_len = (temp_mean - 858).round(2)
print("[8-1] 858 위로 보이는 막대 길이:", bar_len.to_dict())
print("      로트C / 로트A 겉보기 배수:", round(bar_len["로트C"] / bar_len["로트A"], 1))
print("      실제 차이(%):", round((temp_mean.max() / temp_mean.min() - 1) * 100, 2))
# [실제 화면]
#    [8-1] 858 위로 보이는 막대 길이: {'로트A': 0.42, '로트B': 1.81, '로트C': 2.42}
#          로트C / 로트A 겉보기 배수: 5.8
#          실제 차이(%): 0.23
# [읽는 법] 그림에선 로트C 가 로트A 의 약 6배로 보이지만 실제 차이는 0.23% 야. 그 6배는 축이 만든 거야.

# 범주 개수 세기는 value_counts → bar. 이름이 길거나 많으면 가로 막대 barh.
state_count = df["상태"].value_counts()
print("[8-2] 상태별 개수:", state_count.to_dict(), "/ 합계:", state_count.sum())
plt.barh(state_count.index, state_count.values)
plt.xlabel("줄 수")
snap("09_08_가로막대.png")
# [실제 화면]
#    [8-2] 상태별 개수: {'정상': 42, '승온': 2} / 합계: 44
# [읽는 법] 센 그래프는 합계가 전체 줄 수(44)와 맞는지 검산해.


# =====================================================================
# 9. 히스토그램(hist) - 한 열이 어디에 몰렸나
# =====================================================================
# 히스토그램 = 값을 구간으로 나눠 구간마다 몇 개인지 막대로 세운 그래프. 숫자 목록 하나만 넣어.
# bins 는 칸의 "개수"야(폭 아님). 기본 10칸. 데이터 개수의 제곱근쯤으로 시작해(44개면 6~7칸).
# plt.hist 는 (구간별 개수, 구간 경계, 막대들) 셋을 돌려줘. 그림을 숫자로 확인할 때 써.
counts, edges, _ = plt.hist(df["온도"])
plt.close()
print("[9] 구간별 개수:", [int(c) for c in counts], "/ 합:", int(counts.sum()))
print("    경계 처음·끝:", round(edges[0], 2), round(edges[-1], 2), "/ 경계 개수:", len(edges))
counts, edges, _ = plt.hist(df["온도"], bins=8, edgecolor="white")
plt.xlabel("온도(℃)")
plt.ylabel("개수")
snap("09_09_히스토그램.png")
print("    bins=8 개수:", [int(c) for c in counts])
# [실제 화면]
#    [9] 구간별 개수: [1, 1, 0, 3, 7, 19, 9, 2, 1, 1] / 합: 44
#        경계 처음·끝: 852.1 865.6 / 경계 개수: 11
#        bins=8 개수: [1, 1, 2, 8, 21, 9, 1, 1]
# [읽는 법] 합이 44 로 전체 줄 수와 같아. 가운데(860 근처)에 몰리고 양 끝에 한두 개씩 떨어져 있어.
#   칸 10개면 경계는 11개야(칸 양쪽 끝).

# 실수: 글자 열을 hist 에 넣으면 오류 없이 엉터리 그림이 나와.
counts_cat, _, _ = plt.hist(df["배치"])
plt.close()
print("[9-1] 글자 열을 hist 에:", [int(c) for c in counts_cat])
print("      맞는 길:", df["배치"].value_counts().to_dict())
# [실제 화면]
#    [9-1] 글자 열을 hist 에: [15, 0, 0, 0, 0, 15, 0, 0, 0, 14]
#          맞는 길: {'로트A': 15, '로트B': 15, '로트C': 14}
# [읽는 법] 세 배치를 10칸에 억지로 나눠서 빈 칸 7개가 생겼어. 범주 열은 value_counts 로 세고 bar 로 그려.


# =====================================================================
# 10. 산점도(scatter) - 두 값이 같이 움직이나
# =====================================================================
# 한 줄마다 점 하나(44줄이면 점 44개). 점이 만든 모양을 봐.
# 오른쪽 위로 오르면 양의 관계, 오른쪽 아래로 내려가면 음의 관계, 둥근 구름이면 관계 없음.
# alpha(투명도)를 낮추면 겹친 자리가 진하게 보여. s 는 점 크기.
# axhline 은 가로 기준선, axvline 은 세로 기준선. 기준값은 데이터가 아니라 사람이 정해.
plt.scatter(df["온도"], df["OP값"], s=40, alpha=0.6)
plt.axhline(y=90, color="red", linestyle="--")
plt.axvline(x=855, color="gray", linestyle=":")
plt.xlabel("온도(℃)")
plt.ylabel("OP값")
snap("09_10_산점도.png")
print("[10] 점 개수:", len(df), "/ 온도-OP값 상관:", round(df["온도"].corr(df["OP값"]), 3))
print("     온도-CP값 상관:", round(df["온도"].corr(df["CP값"]), 3))
# [실제 화면]
#    [10] 점 개수: 44 / 온도-OP값 상관: -0.783
#         온도-CP값 상관: 0.022
# [읽는 법] -0.783 은 오른쪽 아래로 흘러내리는 모양을 숫자 하나로 나타낸 거야(온도 낮으면 출력 높음).
#   온도-CP값은 0 에 가까워. 그 산점도는 둥근 구름이야.

# 상태를 색으로: map 으로 값 → 색 이름. 사전에 없는 값은 빈 칸(NaN)이 돼.
color_map = df["상태"].map({"정상": "blue", "승온": "red"})
print("[10-1] 색 개수:", color_map.value_counts().to_dict(), "/ 상태 개수:", df["상태"].value_counts().to_dict())
plt.scatter(df["온도"], df["OP값"], color=color_map, alpha=0.6)
plt.axhline(y=90, color="red", linestyle="--")
snap("09_10_색산점도.png")
# 사전에 '승온' 을 빼먹으면 빈 칸이 섞여서 이렇게 터져.
#   plt.scatter(df["온도"], df["OP값"], color=df["상태"].map({"정상": "blue"}))
#   <- ValueError: 'color' kwarg must be a color or sequence of color specs.  For a sequence of values to be color-mapped, use the 'c' argument instead.
# [실제 화면]
#    [10-1] 색 개수: {'blue': 42, 'red': 2} / 상태 개수: {'정상': 42, '승온': 2}
# [읽는 법] 색 개수와 상태 개수가 같아야 map 이 빠짐없이 됐다는 뜻이야. 빨간 점 두 개가 5번의 꺼진 두 줄이야.


# =====================================================================
# 11. subplot - 한 화면에 여러 칸
# =====================================================================
# plt.subplot(행, 열, 칸번호) 로 화면을 바둑판으로 나누고 몇 번 칸에 그릴지 골라.
# 칸 번호는 1 부터, 책 읽는 순서(왼→오, 위→아래). 칸 제목은 title(subplot 바로 다음에),
# 화면 전체 제목은 suptitle, 겹침 정리는 tight_layout. show 는 맨 끝에 한 번만.
plt.figure(figsize=(10, 4))
plt.subplot(1, 2, 1)  # 왼쪽 칸
plt.bar(temp_mean.index, temp_mean.values)
plt.title("배치별 평균 온도")
plt.ylabel("온도(℃)")
plt.subplot(1, 2, 2)  # 오른쪽 칸
plt.hist(df["온도"], bins=8)
plt.title("온도 분포")
plt.xlabel("온도(℃)")
plt.suptitle("열처리 온도 요약")
plt.tight_layout()
print("[11] 이 도화지의 칸 수:", len(plt.gcf().axes))
snap("09_11_두칸.png")
# 칸 번호를 0 부터 세면
#   plt.subplot(2, 2, 0)   <- ValueError: num must be an integer with 1 <= num <= 4, not 0
# [실제 화면]
#    [11] 이 도화지의 칸 수: 2
# [읽는 법] 칸 2개가 한 도화지 안에 들어갔어. title 을 끝에 몰아 쓰면 전부 마지막 칸으로 가니까 조심.


# =====================================================================
# 명령어 치트시트
# =====================================================================
#  import matplotlib.pyplot as plt                   그래프 도구 불러오기 (모두가 plt)
#  plt.rcParams["font.family"] = "Malgun Gothic"     기본 글꼴 - 한글 네모 방지
#  plt.rcParams["axes.unicode_minus"] = False        빼기 기호 깨짐 방지
#  plt.plot(x, y)                                    선 그래프 - 이어지는 변화
#  color= · linestyle= · marker=                     색 · 선 모양 · 점 표시 (옷만 바뀜)
#  label= + plt.legend(loc=...)                      이름표 + 범례 - 반드시 짝으로
#  plt.show()                                        창 띄우기 - 맨 뒤에 한 번
#  plt.close() / plt.close("all")                    그림 치우기 - 겹치지 않게
#  plt.figure(figsize=(10, 4))                       도화지 크기(인치) - plot 보다 먼저
#  plt.title · plt.xlabel · plt.ylabel               제목 · 가로축 · 세로축 - 단위까지
#  plt.grid(True, alpha=0.3)                         배경 격자 - 흐리게
#  plt.xticks(위치, 글자) / rotation=45              눈금 글자 바꾸기 / 기울이기 - 개수 같게
#  plt.savefig("파일.png")                           파일로 저장 - show 보다 먼저
#  plt.bar(항목, 값) / plt.barh                      막대 / 가로 막대 - 항목 비교
#  width=                                            막대 굵기 (기본 0.8)
#  plt.text(x, y, 글자, ha=, va=)                    그림 위에 글자 - 막대 위 값
#  plt.ylim(아래, 위)                                세로축 범위 - 자르면 밝히기
#  plt.hist(값, bins=)                               히스토그램 - 숫자 열 하나의 분포
#  counts, edges, _ = plt.hist(...)                  구간별 개수·경계 받기
#  plt.scatter(x, y, s=, alpha=)                     산점도 - 두 열의 관계
#  plt.axhline(y=) / plt.axvline(x=)                 가로 / 세로 기준선 - 기준값은 사람이 정함
#  df["상태"].map({"정상": "blue", ...})              값을 색 이름으로 - 사전에 없으면 빈 칸
#  plt.subplot(행, 열, 번호)                         칸 고르기 - 번호는 1 부터
#  plt.suptitle / plt.tight_layout()                 전체 제목 / 겹침 정리 - show 직전
#  plt.gca() · plt.gcf() · plt.get_fignums()         지금 칸 · 지금 도화지 · 열린 도화지 번호
#  os.makedirs(OUT, exist_ok=True)                   저장 폴더 만들기 - 두 번째 실행 오류 방지

# =====================================================================
# 자주 하는 실수
# =====================================================================
#  - show 뒤에 savefig      → 백지 png. 오류도 경고도 없어 → savefig 는 show 바로 앞 (7-2)
#  - label 만 쓰고 legend 빼먹기 → 범례만 조용히 안 나와 / legend 만 쓰면
#                              "No artists with labels found" 경고 → 둘은 짝 (5-1)
#  - figure 를 plot 뒤에    → 빈 도화지가 한 장 더 생겨(도화지 [1, 2], 선 0개) → figure 는 맨 앞 (7-1)
#  - 일부 시각이 빠진 배치(로트C)를 먼저 그리기 → 09:00 칸이 맨 뒤로. 오류 없음 → 로트A 먼저 (6)
#  - 글자 열을 hist 에      → [15, 0, 0, 0, 0, 15, 0, 0, 0, 14] 같은 엉터리 → value_counts + bar (9-1)

# =====================================================================
# 연습문제 길잡이
# =====================================================================
#  실습 1 (섹션 9) 리스트와 로트A 선 그래프
#    - 두 리스트 길이가 같아야 해. len() 으로 먼저 확인해 봐.
#    - 로트A 고르기는 df[df["배치"] == "로트A"], 꾸미기는 color · linestyle · marker 를 쉼표로 이어.
#  실습 2 (섹션 10) 완성형 그래프, 반복문, 저장
#    - lots = [("로트A", "blue"), ...] 를 for name, color in lots: 로 돌려. figure 와 legend 는 반복문 밖.
#    - 어느 배치를 먼저 그릴지는 섹션 6-2 함정(이 파일 6번)을 떠올려. 저장은 show 보다 먼저.
#  실습 3 (섹션 11) 단위가 다른 센서 셋을 한 그림에
#    - 먼저 세 열의 min · max 를 찍어 범위를 비교해.
#    - 계산식을 그대로 plot 에 넣을 수 있어(빼기·곱하기). 보정했다는 사실은 범례와 축 이름에 꼭 적어.
#  실습 4 (섹션 14) 막대로 범주 비교
#    - 개수는 value_counts(), 평균은 groupby(...).mean(). 둘 다 Series 라 plt.bar(x.index, x.values) 로 같아.
#    - 센 그래프는 합계가 전체 줄 수와 맞는지 검산해 봐.
#  실습 5 (섹션 16) 분포 읽고 벗어난 줄 꺼내기
#    - mean() 과 std() 로 위 끝·아래 끝을 계산해.
#    - 조건 두 개를 |(또는)로 묶고, 각 조건은 괄호로 감싸.
#  실습 6 (섹션 18) 색과 기준선을 얹은 산점도
#    - map 으로 상태를 색 이름으로 바꾼 뒤, 색 개수와 상태 개수가 같은지 꼭 찍어 봐.
#    - '관계 없음' 모양은 corr 숫자와 짝지어 보면 확실해져.
#  실습 7 (섹션 20) 공정 데이터(17_열처리_공정.csv)로 네 칸 리포트
#    - 채운 뒤 빈 칸이 0 인지 출력해서 확인해. fillna 에 numeric_only=True 평균을 넣어.
#    - bins 는 11(120 의 제곱근). 칸마다 subplot 바로 다음에 title. 결론 문장엔 숫자를 넣어.
#
# 이 단원 문제: 실습\데이터분석_문제\문제\09_시각화_문제.py

# =====================================================================
# 한 줄 정리
# =====================================================================
#  - 알고 싶은 게 그래프를 정해: 변화는 선, 비교는 막대, 분포는 히스토그램, 관계는 산점도.
#  - 순서는 펴고 > 그리고 > 달고 > 찍고 > 보여준다. 제목·두 축·범례는 빠뜨리지 마.
#  - 그림에서 본 건 꼭 숫자로 다시 세. 그림은 어디를 볼지, 숫자는 그게 맞는지 알려 줘.
