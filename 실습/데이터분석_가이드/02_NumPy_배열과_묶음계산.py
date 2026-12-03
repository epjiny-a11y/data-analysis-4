# =====================================================================
#  02. NumPy - 배열과 묶음 계산  (교재 10단원)
# =====================================================================
#  한 줄 요약: "묶음에 한 번 쓰면 전부에 적용된다" - for 문 없이 숫자 묶음을
#    한 번에 계산하는 NumPy 배열을 익히는 단원이야.
#  왜 배워?: 리스트로는 [1, 2, 3] + 5 가 안 되고, temps * 2 는 목록을 두 번 이어 붙여.
#    공장 데이터는 수만~수백만 개라 for 로 하나씩 돌리면 길고 느려.
#    배열이면 가공기 전류 40개 평균이 cur.mean() 한 줄이야.
#  보는 법: 위에서부터 읽으면서 py 02_NumPy_배열과_묶음계산.py 로 돌려 봐.
#    섹션마다 [실제 화면] 이랑 비교해.
#
#  쓰는 데이터: 10_mct_tool.csv (40행 6열: 공구번호·사이클타임·온도·전류·회전수·토크,
#    MCT 가공기 데이터, 단위는 파일에 없음)
#
#  이 파일에서 할 것
#    1) 리스트 vs 배열 - 곱셈이 곱셈이 아니다
#    2) dtype - 배열엔 자료형이 딱 하나 (함정 ①②)
#    3) 배열 만들기와 모양 - arange·linspace·shape·reshape
#    4) loadtxt - CSV 를 한 줄로 배열로
#    5) 인덱싱·슬라이싱 - 필요한 칸만 꺼내기
#    6) 브로드캐스팅 - 작은 쪽을 늘려서 맞춰 줌
#    7) 불리언 인덱싱 - 조건으로 고르기
#    8) 통계와 axis - 이 단원의 핵심 함정 (함정 ③④⑤)
#    자주 하는 실수 / 명령어 치트시트 / 연습문제 길잡이 / 한 줄 정리
# =====================================================================

import os

import numpy as np  # 다들 np 로 줄여 써

HERE = os.path.dirname(os.path.abspath(__file__))   # 이 파일이 있는 폴더
DATA = os.path.join(HERE, "..", "..", "data")         # 저장소 맨 위의 data 폴더
os.chdir(DATA)   # 이제 pd.read_csv("17_열처리.csv") 처럼 파일 이름만 써도 돼

MCT = "10_mct_tool.csv"


# =====================================================================
# 1. 리스트 vs 배열 - 곱셈이 곱셈이 아니다
# =====================================================================
# 리스트의 *, + 는 계산이 아니라 "이어 붙이기" 야. 배열(같은 자료형 숫자를 담아 한 번에
# 계산하는 그릇)은 진짜 계산을 해. 묶음 전체에 한 번에 계산하는 걸 벡터화라고 해.
temps = [30, 30, 31, 29]
print("리스트 * 2 :", temps * 2)
try:
    print(temps + 5)
except TypeError as e:
    print("리스트 + 5 :", type(e).__name__, "-", e)

arr = np.array(temps)        # 리스트를 배열로
print("배열 * 2   :", arr * 2)
print("배열 + 5   :", arr + 5)
print("섭씨->화씨 :", arr * 1.8 + 32)
print("type:", type(temps).__name__, "/", type(arr).__name__)
# [실제 화면]
#    리스트 * 2 : [30, 30, 31, 29, 30, 30, 31, 29]
#    리스트 + 5 : TypeError - can only concatenate list (not "int") to list
#    배열 * 2   : [60 60 62 58]
#    배열 + 5   : [35 35 36 34]
#    섭씨->화씨 : [86.  86.  87.8 84.2]
#    type: list / ndarray
# [읽는 법] 리스트 * 2 는 길이만 두 배(8개). 배열 * 2 는 값이 두 배. 배열은 쉼표 없이 찍혀.

try:
    np.array(1, 2, 3)        # 대괄호를 빼먹으면
except TypeError as e:
    print("np.array(1, 2, 3):", type(e).__name__, "-", e)
# [실제 화면]
#    np.array(1, 2, 3): TypeError - array() takes from 1 to 2 positional arguments but 3 were given
# [읽는 법] np.array 에는 목록 "하나"를 넘겨야 해. np.array([1, 2, 3]) 처럼 대괄호로 묶어.


# =====================================================================
# 2. dtype - 배열엔 자료형이 딱 하나 (함정 ①②)
# =====================================================================
# dtype(배열이 담은 자료형, int64 = 정수, float64 = 소수)은 하나로 통일돼.
# 정수·소수를 섞으면 전부 소수가 돼. 그런데 "이미 정수인 배열에 소수를 넣으면 조용히 잘려."
mixed = np.array([1, 2, 3.5])
print("섞으면:", mixed, mixed.dtype)

ints = np.array([1, 2, 3])
print("ints:", ints, ints.dtype)
ints[0] = 2.7                # 함정 ① 정수 배열에 소수를 넣으면
print("ints[0] = 2.7 뒤:", ints, "<- 0.7 이 사라짐, 오류 없음")
flo = np.array([1.0, 2.0, 3.0])
flo[0] = 2.7
print("소수 배열이면:", flo)
print("나눗셈은 소수로:", np.array([7, 8]) / 2, (np.array([7, 8]) / 2).dtype)
# [실제 화면]
#    섞으면: [1.  2.  3.5] float64
#    ints: [1 2 3] int64
#    ints[0] = 2.7 뒤: [2 2 3] <- 0.7 이 사라짐, 오류 없음
#    소수 배열이면: [2.7 2.  3. ]
#    나눗셈은 소수로: [3.5 4. ] float64
# [읽는 법] ints 는 끝까지 int64 라서 2.7 이 2 가 됐어. 값 넣기 전에 dtype 부터 봐.

# 함정 ② astype(int) 는 반올림이 아니라 버림이야.
raw = np.array([1.7, -1.7, 2.3, 3.9])
print("원본       :", raw)
print("astype(int):", raw.astype(int), "<- 버림")
print("np.round   :", np.round(raw), "<- 반올림")
print("np.floor   :", np.floor(raw), "<- 내림")
print("반올림+정수:", np.round(raw).astype(int))
print("원본 그대로:", raw)
# [실제 화면]
#    원본       : [ 1.7 -1.7  2.3  3.9]
#    astype(int): [ 1 -1  2  3] <- 버림
#    np.round   : [ 2. -2.  2.  4.] <- 반올림
#    np.floor   : [ 1. -2.  2.  3.] <- 내림
#    반올림+정수: [ 2 -2  2  4]
#    원본 그대로: [ 1.7 -1.7  2.3  3.9]
# [읽는 법] -1.7 줄을 봐. 버림은 -1, 내림은 -2 로 음수에서 갈려.
#   반올림해서 정수로 만들려면 np.round(배열).astype(int) 두 단계. astype 은 원본을 안 바꿔.


# =====================================================================
# 3. 배열 만들기와 모양 - arange·linspace·shape·reshape
# =====================================================================
# arange 는 간격, linspace 는 개수. arange 는 끝값이 안 들어가고, linspace 는 들어가.
print("np.arange(0, 12, 3)  :", np.arange(0, 12, 3), "개수", len(np.arange(0, 12, 3)))
print("np.linspace(0, 12, 5):", np.linspace(0, 12, 5), "개수", len(np.linspace(0, 12, 5)))
print("np.arange(0, 1, 0.3) :", np.arange(0, 1, 0.3))
print("np.zeros(3):", np.zeros(3), "/ np.ones(3):", np.ones(3), "/ np.full(3, 7):", np.full(3, 7))
# [실제 화면]
#    np.arange(0, 12, 3)  : [0 3 6 9] 개수 4
#    np.linspace(0, 12, 5): [ 0.  3.  6.  9. 12.] 개수 5
#    np.arange(0, 1, 0.3) : [0.  0.3 0.6 0.9]
#    np.zeros(3): [0. 0. 0.] / np.ones(3): [1. 1. 1.] / np.full(3, 7): [7 7 7]
# [읽는 법] arange 는 12 없음·4개, linspace 는 12 있음·5개(늘 소수). zeros·ones 도 소수 배열이야.

# 배열을 받으면 제일 먼저 shape(모양, (행, 열) 순서)를 찍어.
# shape·ndim(차원 수)·size(값 개수)·dtype 은 속성(이미 가진 정보)이라 괄호를 안 붙여.
table = np.array([[30, 15.44, 4603], [30, 18.69, 4603]])   # 데이터 앞 두 줄에서 세 칸만
print(table)
print("shape", table.shape, "/ ndim", table.ndim, "/ size", table.size, "/ dtype", table.dtype)
try:
    table.shape()            # 속성에 괄호를 붙이면
except TypeError as e:
    print("table.shape():", type(e).__name__, "-", e)
# [실제 화면]
#    [[  30.     15.44 4603.  ]
#     [  30.     18.69 4603.  ]]
#    shape (2, 3) / ndim 2 / size 6 / dtype float64
#    table.shape(): TypeError - 'tuple' object is not callable

# 모양은 접었다(reshape) 폈다(flatten) 할 수 있어. 값은 그대로고 가로로 먼저 채워.
# -1 은 "알아서 계산해". 개수가 안 맞으면 오류.
seq = np.arange(12)
print(seq.reshape(3, 4))
print("reshape(-1, 2).shape:", seq.reshape(-1, 2).shape)
print("flatten:", seq.reshape(3, 4).flatten())
print("원본 seq:", seq, "<- reshape 도 원본은 그대로. 결과를 변수에 담아야 해")
try:
    seq.reshape(5, 3)        # 12개를 15칸에 넣으라는 말
except ValueError as e:
    print("reshape(5, 3):", type(e).__name__, "-", e)
# [실제 화면]
#    [[ 0  1  2  3]
#     [ 4  5  6  7]
#     [ 8  9 10 11]]
#    reshape(-1, 2).shape: (6, 2)
#    flatten: [ 0  1  2  3  4  5  6  7  8  9 10 11]
#    원본 seq: [ 0  1  2  3  4  5  6  7  8  9 10 11] <- reshape 도 원본은 그대로. 결과를 변수에 담아야 해
#    reshape(5, 3): ValueError - cannot reshape array of size 12 into shape (5,3)
# [읽는 법] 0 1 2 3 이 첫 줄 = 가로로 먼저 채운 거야. 12 는 3x4, 2x6 으로는 접히고 5x3 = 15 로는 안 접혀.


# =====================================================================
# 4. loadtxt - CSV 를 한 줄로 배열로
# =====================================================================
# skiprows=1 로 열 이름 줄을 건너뛰고, usecols 로 읽을 열 번호(0부터)를 골라.
full = np.loadtxt(MCT, delimiter=",", skiprows=1, encoding="utf-8-sig")
print("shape:", full.shape)
print(full[:2])
print("공구번호 종류:", np.unique(full[:, 0]))      # 중복 없는 값 종류
# [실제 화면]
#    shape: (40, 6)
#    [[4.3000007e+07 2.1156000e+04 3.0000000e+01 1.5440000e+01 4.6030000e+03
#      2.0000000e+00]
#     [4.3000007e+07 1.5611000e+04 3.0000000e+01 1.8690000e+01 4.6030000e+03
#      2.0000000e+00]]
#    공구번호 종류: [43000007.]
# [읽는 법] 4.3000007e+07 = 4.3000007 × 10의 7제곱 = 43000007. 공구번호가 1가지뿐이라 빼고 쓸 거야.

np.set_printoptions(suppress=True)   # 지수 표기 끄기. 보기만 바뀌고 값은 그대로 (이 아래 전부 적용)
print(full[:2])
# [실제 화면]
#    [[43000007.      21156.         30.         15.44     4603.          2.  ]
#     [43000007.      15611.         30.         18.69     4603.          2.  ]]

mct = np.loadtxt(
    MCT, delimiter=",", skiprows=1, usecols=(1, 2, 3, 4, 5), encoding="utf-8-sig"
)
cols = ["사이클타임", "온도", "전류", "회전수", "토크"]   # 열 이름은 따로 적어 둠
print("shape:", mct.shape)
print(mct[:3])
# [실제 화면]
#    shape: (40, 5)
#    [[21156.      30.      15.44  4603.       2.  ]
#     [15611.      30.      18.69  4603.       2.  ]
#     [15633.      30.      62.48  4967.      21.  ]]
# [읽는 법] (40, 5) = 40줄 5열. 공구번호를 빼서 열 번호가 하나씩 당겨졌어(0 = 사이클타임 ... 4 = 토크).

# 빈 칸이 있으면 loadtxt 는 멈추고, genfromtxt 는 그 자리에 nan(숫자 아님 표시)을 넣어.
sample = ["1,2,3", "4,,6"]           # 파일 대신 글자 두 줄로 흉내
try:
    np.loadtxt(sample, delimiter=",")
except ValueError as e:
    print("loadtxt:", type(e).__name__, "-", e)
print(np.genfromtxt(sample, delimiter=","))
# [실제 화면]
#    loadtxt: ValueError - could not convert string '' to float64 at row 1, column 2.
#    [[ 1.  2.  3.]
#     [ 4. nan  6.]]
# [읽는 법] nan 은 0 이 아니야. "값 모름" 이야. nan 다루는 법은 03 파일에서.


# =====================================================================
# 5. 인덱싱·슬라이싱 - 필요한 칸만 꺼내기
# =====================================================================
# 쉼표 앞이 행, 뒤가 열. : 는 "이 방향은 전부".
cur = mct[:, 2]                      # 전류 열 전체 (40개)
print("mct[0, 2] :", mct[0, 2], "<- 0번 줄 2번 열 값 하나")
print("mct[0]    :", mct[0], "<- 0번 줄 전체")
print("cur[:5]   :", cur[:5])
print("cur[1:4]  :", cur[1:4], "<- 끝 번호(4)는 빠짐")
print("cur[::10] :", cur[::10], "<- 10칸씩 건너뛰기")
print("mct[-1]   :", mct[-1], "<- 마지막 줄")
# [실제 화면]
#    mct[0, 2] : 15.44 <- 0번 줄 2번 열 값 하나
#    mct[0]    : [21156.      30.      15.44  4603.       2.  ] <- 0번 줄 전체
#    cur[:5]   : [15.44 18.69 62.48 18.37 18.67]
#    cur[1:4]  : [18.69 62.48 18.37] <- 끝 번호(4)는 빠짐
#    cur[::10] : [15.44 18.84 21.81 18.48] <- 10칸씩 건너뛰기
#    mct[-1]   : [2223.     30.     20.85 4987.      3.  ] <- 마지막 줄

try:
    mct[40, 0]                       # 줄은 0~39 까지
except IndexError as e:
    print("mct[40, 0]:", type(e).__name__, "-", e)
print("mct[38:50].shape:", mct[38:50].shape, "<- 슬라이싱은 넘겨도 있는 것만 조용히")
# [실제 화면]
#    mct[40, 0]: IndexError - index 40 is out of bounds for axis 0 with size 40
#    mct[38:50].shape: (2, 5) <- 슬라이싱은 넘겨도 있는 것만 조용히
# [읽는 법] 번호로 집으면(인덱싱) 넘을 때 IndexError, 구간으로 자르면(슬라이싱) 2줄만 줘.

tmp = mct[:, 1]   # 온도
rpm = mct[:, 3]   # 회전수
tq = mct[:, 4]    # 토크


# =====================================================================
# 6. 브로드캐스팅 - 작은 쪽을 늘려서 맞춰 줌
# =====================================================================
# 크기 다른 배열끼리 알아서 맞춰 계산해 주는 기능. 그래서 arr + 5 가 돼.
# 규칙은 "개수가 같거나, 한쪽이 값 하나일 때만".
three = np.array([70, 72, 71])
print("three + 5        :", three + 5)
print("three + [1, 2, 3]:", three + np.array([1, 2, 3]))
try:
    three + np.array([1, 2])         # 3개와 2개
except ValueError as e:
    print("three + [1, 2]   :", type(e).__name__, "-", e)
# [실제 화면]
#    three + 5        : [75 77 76]
#    three + [1, 2, 3]: [71 74 74]
#    three + [1, 2]   : ValueError - operands could not be broadcast together with shapes (3,) (2,)

# 이걸로 정규화(0~1 로 옮기기)와 표준화(평균 0, 표준편차 1 로 옮기기, 결과 = Z-score)를 한 줄로.
scaled = (cur - cur.min()) / (cur.max() - cur.min())
print("정규화 최소", scaled.min(), "/ 최대", scaled.max())
z = (cur - cur.mean()) / cur.std()
print("Z 가 2 넘는 값:", np.round(z[z > 2], 2), "/", (z > 2).sum(), "건")
# [실제 화면]
#    정규화 최소 0.0 / 최대 1.0
#    Z 가 2 넘는 값: [3.02 2.98 3.17] / 3 건
# [읽는 법] cur.min() 은 값 하나라서 40개로 늘어나 계산돼. Z > 2 인 3건이 평소보다 튄 전류야.


# =====================================================================
# 7. 불리언 인덱싱 - 조건으로 고르기
# =====================================================================
# 불리언(참/거짓) 배열을 대괄호에 넣으면 참인 자리만 꺼내. 조건은 표만 만들고, 고르는 건 대괄호.
# True 는 1 로 세니까 .sum() 은 개수, .mean() 은 비율.
print("cur > 50 앞 10개    :", (cur > 50)[:10])
print("cur[cur > 50]       :", cur[cur > 50])
print("(cur > 50).sum()    :", (cur > 50).sum())
print("(cur > 50).mean()   :", (cur > 50).mean())
print("np.where(cur > 50)[0]:", np.where(cur > 50)[0], "<- 몇 번째 줄")
print("np.where(cur > 50, 1, 0) 앞 10개:", np.where(cur > 50, 1, 0)[:10])
# [실제 화면]
#    cur > 50 앞 10개    : [False False  True False False False False  True False  True]
#    cur[cur > 50]       : [62.48 62.06 64.48]
#    (cur > 50).sum()    : 3
#    (cur > 50).mean()   : 0.075
#    np.where(cur > 50)[0]: [2 7 9] <- 몇 번째 줄
#    np.where(cur > 50, 1, 0) 앞 10개: [0 0 1 0 0 0 0 1 0 1]
# [읽는 법] where 에 조건만 주면 자리 번호(뒤에 [0] 필수), 1, 0 을 같이 주면 새 칸을 만들어.

# 조건 두 개는 & (그리고), | (또는), ~ (뒤집기). 조건마다 괄호 필수.
print("전류>50 & 토크>100:", ((cur > 50) & (tq > 100)).sum(), "건")
print("전류>50 | 토크>100:", ((cur > 50) | (tq > 100)).sum(), "건")
print("~(전류>50)        :", (~(cur > 50)).sum(), "건")
# [실제 화면]
#    전류>50 & 토크>100: 1 건
#    전류>50 | 토크>100: 4 건
#    ~(전류>50)        : 37 건

print(cols)
print(mct[tq > 100])         # 토크 100 넘는 줄을 5칸 통째로
hard = tq > 100
print("그 줄의 회전수:", rpm[hard], "/ 전체 평균", round(rpm.mean(), 1))
print("그 줄의 전류  :", cur[hard], "/ 전체 평균", round(cur.mean(), 2))
# [실제 화면]
#    ['사이클타임', '온도', '전류', '회전수', '토크']
#    [[15634.      30.      64.48  3632.     147.  ]
#     [15634.      30.      46.43  3143.     146.  ]]
#    그 줄의 회전수: [3632. 3143.] / 전체 평균 4212.6
#    그 줄의 전류  : [64.48 46.43] / 전체 평균 23.58
# [읽는 법] 길이가 같으면 다른 열에도 같은 조건을 쓸 수 있어. rpm[hard] = "토크가 튄 그 줄의 회전수".
#   회전수가 떨어지고 전류가 올라간 순간에 토크가 튀었어. 원인은 아직 몰라.


# =====================================================================
# 8. 통계와 axis - 이 단원의 핵심 함정 (함정 ③④⑤)
# =====================================================================
# 통계는 메서드 하나씩. 중앙값만 np.median(cur) 처럼 앞에 np. 이 붙어.
print("합계", round(cur.sum(), 2), "/ 평균", round(cur.mean(), 2), "/ 최소", cur.min(), "/ 최대", cur.max())
print("중앙값", np.median(cur), "/ 분산", round(cur.var(), 2))
print("np.sort 작은 쪽 5개:", np.sort(cur)[:5])
print("np.abs 로 평균과의 거리 평균:", round(np.abs(cur - cur.mean()).mean(), 2))
try:
    cur.median()
except AttributeError as e:
    print("cur.median():", type(e).__name__, "-", e)
# [실제 화면]
#    합계 943.3 / 평균 23.58 / 최소 14.98 / 최대 64.48
#    중앙값 18.6 / 분산 166.27
#    np.sort 작은 쪽 5개: [14.98 15.   15.03 15.44 15.71]
#    np.abs 로 평균과의 거리 평균: 8.61
#    cur.median(): AttributeError - 'numpy.ndarray' object has no attribute 'median'

# 함정 ③ 평균과 중앙값이 벌어지면 튀는 값이 있다는 신호.
print("토크 평균", round(tq.mean(), 2), "/ 중앙값", np.median(tq))
print("토크 큰 쪽 5개:", np.sort(tq)[-5:])
# [실제 화면]
#    토크 평균 10.7 / 중앙값 2.0
#    토크 큰 쪽 5개: [  9.  21.  21. 146. 147.]
# [읽는 법] 146·147 두 줄이 평균을 10.70 까지 끌어올렸어. 대부분은 2 근처야.

# 함정 ④ ddof - 표준편차의 분모. NumPy 기본은 개수(40), pandas 기본은 개수-1(39).
print("cur.std()       :", round(cur.std(), 4))
print("cur.std(ddof=1) :", round(cur.std(ddof=1), 4))
# [실제 화면]
#    cur.std()       : 12.8947
#    cur.std(ddof=1) : 13.0589

# 함정 ⑤ axis(계산 방향): axis=0 은 위->아래로 훑어서 열별(값 5개), axis=1 은 왼->오른쪽 행별(값 40개).
down = mct.mean(axis=0)
across = mct.mean(axis=1)
print("axis=0 ->", len(down), "개:", np.round(down, 2))
print("axis=1 ->", len(across), "개, 첫 값:", round(across[0], 2))
print("첫 줄 손 검산:", round(mct[0].sum() / 5, 2))
# [실제 화면]
#    axis=0 -> 5 개: [15012.02    30.02    23.58  4212.62    10.7 ]
#    axis=1 -> 40 개, 첫 값: 5161.29
#    첫 줄 손 검산: 5161.29
# [읽는 법] 5161.29 는 사이클타임·온도·토크처럼 단위 다른 숫자를 섞어 더한 값이라 뜻이 없어.
#   그래도 오류는 안 나. 결과 개수부터 세고(열 수 5 인지), 한 줄은 손으로 검산해.


# =====================================================================
# 자주 하는 실수
# =====================================================================
# 1) 정수 배열에 소수 넣기
box = np.arange(40)          # 정수 그릇
box[0] = 23.58
print("np.arange 그릇:", box[0])
box = np.zeros(40)           # 소수 그릇으로 만들면
box[0] = 23.58
print("np.zeros 그릇 :", box[0])

# 2) astype(int) 를 반올림으로 착각
print("전류", cur[1], "-> astype(int)", cur.astype(int)[1], "/ 평균", round(cur.mean(), 2),
      "->", cur.astype(int).mean())
print("두 단계로     :", np.round(cur).astype(int)[1])

# 3) 조건 두 개에 and
# (cur > 50) and (tq > 100)   <- ValueError: The truth value of an array with more than one element is ambiguous. Use a.any() or a.all()
try:
    (cur > 50) and (tq > 100)
except ValueError as e:
    print("and:", type(e).__name__, "-", e)
print("& 로 :", ((cur > 50) & (tq > 100)).sum())

# 4) axis 바꿔 쓰기 - 오류 없이 엉뚱한 숫자
# mct.mean(axis=1)[0]   <- 열별 평균(15012.02) 자리에 5161.29 가 나와도 오류가 없어
print("열별 평균 개수:", len(mct.mean(axis=0)), "<- 열 수 5 랑 맞는지 확인")

# 5) 소수를 == 로 비교
print(23.5825 == 23.582500000000003, round(23.582500000000003, 2) == round(23.5825, 2))
# [실제 화면]
#    np.arange 그릇: 23
#    np.zeros 그릇 : 23.58
#    전류 18.69 -> astype(int) 18 / 평균 23.58 -> 23.1
#    두 단계로     : 19
#    and: ValueError - The truth value of an array with more than one element is ambiguous. Use a.any() or a.all()
#    & 로 : 1
#    열별 평균 개수: 5 <- 열 수 5 랑 맞는지 확인
#    False True
# [읽는 법] 23.58 이 23 이 되고, 18.69 가 18 이 돼서 평균도 내려가. and 는 배열에 못 써서 & 로.
#   소수는 == 대신 round 로 맞추거나 > , < 로 걸러.


# =====================================================================
# 명령어 치트시트
# =====================================================================
#  import numpy as np                   NumPy 불러오기
#  np.array([1, 2, 3])                  리스트를 배열로 (대괄호 빼먹으면 TypeError)
#  np.arange(시작, 끝, 간격)            간격으로 만들기 (끝값 안 들어감)
#  np.linspace(시작, 끝, 개수)          개수로 만들기 (끝값 들어감, 늘 소수)
#  np.zeros(n) / np.ones(n) / np.full(n, 값)  0 / 1 / 그 값으로 채우기 (zeros·ones 는 소수)
#  arr.dtype                            자료형 (int64 정수, float64 소수)
#  arr.astype(int)                      자료형 바꾼 새 배열 (버림, 반올림 아님)
#  np.round(arr) / np.floor(arr)        반올림 / 내림 (음수에서 차이)
#  arr.shape / .ndim / .size            모양 / 차원 수 / 값 개수 (괄호 붙이면 TypeError)
#  arr.reshape(행, 열)                  모양 바꾸기 (개수 안 맞으면 ValueError, -1 은 자동)
#  arr.flatten()                        한 줄로 펴기
#  np.loadtxt(파일, delimiter=",", skiprows=1, usecols=..., encoding="utf-8-sig")  CSV 를 배열로 (빈 칸 있으면 멈춤)
#  np.genfromtxt(..., delimiter=",")    빈 칸을 nan 으로 읽기 (nan 은 0 이 아님)
#  np.set_printoptions(suppress=True)   e+07 같은 지수 표기 끄기 (보기만 바뀜)
#  np.unique(arr)                       중복 없는 값 종류
#  np.array_equal(a, b)                 두 배열이 같나 (True / False)
#  arr[행, 열] / arr[:, 열] / arr[시작:끝]  값 / 열 전체 / 구간 (쉼표 앞이 행)
#  arr[조건]                            조건 맞는 것만 (줄 통째로도 가능)
#  & / | / ~                            그리고 / 또는 / 뒤집기 (and·or·not 은 배열에 못 씀)
#  np.where(조건)[0]                    참인 자리 번호 ([0] 빼먹지 마)
#  np.where(조건, 1, 0)                 참이면 1, 거짓이면 0
#  arr.sum() / .mean() / .min() / .max()  합계 / 평균 / 최소 / 최대
#  arr.std() / arr.var()                표준편차 / 분산 (기본 분모 = 개수)
#  arr.std(ddof=1)                      분모를 개수-1 로 (pandas 기본과 같음)
#  np.median(arr)                       중앙값 (arr.median() 은 오류)
#  np.sort(arr)                         줄 세운 배열 (작은 것부터)
#  np.abs(arr)                          절댓값
#  arr.mean(axis=0) / axis=1            열별 / 행별 (바꿔 쓰면 오류 없이 틀림)


# =====================================================================
# 연습문제 길잡이
# =====================================================================
#  실습 ① - 전류 40개를 배열로 다루기
#    ① np.arange 로 순번 0~39, 앞 5개·뒤 3개·shape·dtype -> 0~39 면 값이 40개. 뒤 3개는 [-3:].
#    ② CSV 에서 전류 열(3번 열)만 읽어 앞 5개 -> loadtxt 의 usecols. skiprows, encoding 빼먹지 마.
#    ③ shape·ndim·size·dtype 한 줄에 -> 괄호 안 붙이는 네 가지.
#    ④ 8줄 5칸으로 접었다가 flatten 해서 원본과 같은지 -> np.array_equal. 8 x 5 와 size 도 같이.
#    ⑤ 7줄 6칸으로 접으면 무슨 오류? -> 40 과 7 x 6 = 42 비교. try / except ValueError.
#    맞춰 볼 것: ③ shape (40,) / ndim 1 / size 40 / dtype float64, ④ True.
#  실습 ② - 토크가 튀는 줄의 정체
#    ① 토크 100 넘는 줄 통째로 + 건수 -> 7번처럼 mct[조건]. 건수는 .sum().
#    ② 그 줄들의 회전수·전류를 전체 평균과 나란히 -> ① 의 참/거짓 배열을 다른 열에 그대로.
#    ③ 회전수 4000 미만 / 이상 묶음의 토크 평균 -> 조건 하나 만들고 ~ 로 뒤집으면 나머지.
#    ④ 열별·행별 평균의 개수로 어느 쪽이 열별인지 -> len() 으로 길이만.
#    ⑤ 검산 두 줄 -> 두 묶음 줄 수 합이 40, 토크 합계의 합이 전체 합계.
#    맞춰 볼 것: ① 2건, ③ 6건 51.5 / 34건 3.5, ④ 5 / 40, ⑤ 6 + 34 = 40, 309.0 + 119.0 = 428.0.
# 이 단원 문제: 실습\데이터분석_문제\문제\02_NumPy_배열과_묶음계산_문제.py


# =====================================================================
# 한 줄 정리
# =====================================================================
#  - 묶음에 한 번 쓰면 전부에 적용돼. arr * 2, cur > 50, cur.mean() 전부 이 원리야.
#  - 함정 다섯(정수 잘림, astype 버림, 평균 vs 중앙값, ddof, axis)은 다 오류 없이 지나가.
#  - 코드가 짧아질수록 틀려도 모르니까 shape 찍고, 개수 세고, 합계로 검산해.
