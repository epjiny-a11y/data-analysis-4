# =====================================================================
#  04. Pandas - 표 열기와 구조 보기  (교재 12단원)
# =====================================================================
#  한 줄 요약: CSV 를 read_csv 로 읽고, shape·info()·describe() 로
#    "이 표가 어떻게 생겼나" 를 먼저 확인하는 단원이야.
#  왜 배워?: NumPy 로 압축기 센서 파일을 열면 글자 열은 전부 nan 이 되고, 열도 번호로 불러야 해.
#    Pandas 는 열을 이름(df["오일온도"])으로 부르고, 숫자·글자를 한 표에 같이 담아 줘.
#    이 단원 함정 대부분은 "오류 없이" 틀린 결과를 내. 그래서 읽자마자 구조부터 보는 습관이 핵심.
#  기억할 문장: "읽었으면 shape 를 보고, shape 를 봤으면 info() 를 본다."
#  보는 법: 위에서부터 읽으면서 py 04_Pandas_표열기와_구조보기.py 로 돌려 봐.
#    섹션마다 [실제 화면] 이랑 내 화면을 비교하고, [읽는 법] 을 읽어.
#  이 파일에서 할 것
#    0) NumPy 로 열면 뭐가 불편한지        1) read_csv 한 줄로 표 만들기
#    2) DataFrame 과 Series                3) 대괄호 한 겹 vs 두 겹 (함정)
#    4) read_csv 손잡이들                  5) 구조 보는 네 가지 + info()
#    6) head() / tail()                    7) describe() 여덟 줄
#    8) 평균 vs 중앙값 - 모터전류 51배 사건 9) 글자 열은 세기
#    10) to_csv 로 저장                    11) 자주 하는 실수 (직접 돌려 보기)
#    끝) 치트시트 / 연습문제 길잡이 / 한 줄 정리
#  데이터: 지하철 공기압축기 센서 (MetroPT-3 에서 일부)
#    12_metro_compressor.csv  200행 7열, 빈 칸 1개 (주 데이터 df)
#    12_metro_small.csv       위 파일 앞 30줄 (small)
#    12_metro_digital.csv     0/1 신호 120행 (digi)
#    12_metro_compressor_semicolon.csv  내용 같고 구분자만 세미콜론
#    단위: 압력 bar / 오일온도 ℃ / 모터전류 A
#  [실제 화면] 은 pandas 3.1 기준. pandas 2 면 글자 열 자료형이 str 대신 object 로 찍혀.
# =====================================================================

import os
import numpy as np    # 0번·7번에서 NumPy 랑 비교할 때만 써
import pandas as pd   # as pd 를 빼고 import pandas 만 하면 pd 라는 이름이 없어서 NameError

HERE = os.path.dirname(os.path.abspath(__file__))   # 이 파일이 있는 폴더
DATA = os.path.join(HERE, "..", "..", "data")         # 저장소 맨 위의 data 폴더
os.chdir(DATA)   # 이제 pd.read_csv("17_열처리.csv") 처럼 파일 이름만 써도 돼

COMP = "12_metro_compressor.csv"
SMALL = "12_metro_small.csv"
DIGI = "12_metro_digital.csv"
SEMI = "12_metro_compressor_semicolon.csv"

# 10번에서 저장할 폴더. data 폴더(원본)에는 절대 저장 안 해.
OUT = os.path.join(HERE, "outputs", "결과", "04")
os.makedirs(OUT, exist_ok=True)   # exist_ok=True 없으면 두 번째 실행부터 FileExistsError


# =====================================================================
# 0. NumPy 로 열면 - 글자 열이 nan 이 된다
# =====================================================================
# Pandas 쓰기 전에 03단원 방법(genfromtxt)으로 같은 파일을 열어 볼게.
# 오류는 안 나는데, 글자 칸(측정시각·가동상태)이 전부 nan 으로 바뀌어.
# 그리고 오일온도를 쓰려면 "4번 열" 처럼 번호를 사람이 세야 해.
grid = np.genfromtxt(COMP, delimiter=",", skip_header=1, encoding="utf-8-sig")
print("genfromtxt shape:", grid.shape)
print("첫 줄:", grid[0])
print("오일온도(4번 열) 평균: %.4f" % np.nanmean(grid[:, 4]))
# [실제 화면]
#    genfromtxt shape: (200, 7)
#    첫 줄: [      nan  9.30e+00 -2.00e-02  9.30e+00  5.13e+01  6.04e+00       nan]
#    오일온도(4번 열) 평균: 63.1819
# [읽는 법] 첫 줄의 맨 앞(측정시각)과 맨 뒤(가동상태)가 nan. 숫자로 못 바꾸는 칸이라 그래.
#   열 번호 4 가 오일온도인지는 표에 안 적혀 있어. 사람이 세야 해. 이게 불편한 점.


# =====================================================================
# 1. read_csv - 파일 한 줄로 표 만들기
# =====================================================================
# encoding="utf-8-sig" 는 한글을 제대로 읽고, 파일 맨 앞에 BOM(보이지 않는 표시 글자)이
# 있으면 떼 주는 옵션이야. 없으면 아무 일도 안 해. 그래서 이 교재는 모든 read_csv 에 붙여.
df = pd.read_csv(COMP, encoding="utf-8-sig")
print("shape:", df.shape)
print("오일온도 평균: %.4f" % df["오일온도"].mean())
print(df.head(3))
# [실제 화면]
#    shape: (200, 7)
#    오일온도 평균: 63.1819
#                      측정시각  압축압력  배출압력  저장압력  오일온도  모터전류 가동상태
#    0  2020-02-27 06:38:47  9.30 -0.02  9.30  51.3  6.04   가동
#    1  2020-02-27 07:28:21  8.55 -0.02  8.55  56.8  0.04   정지
#    2  2020-02-27 08:17:54  8.67 -0.02  8.67  55.7  0.03   정지
# [읽는 법] 200줄 7열. 열을 이름으로 불렀고, 평균은 NumPy 결과와 같아.
#   왼쪽의 0, 1, 2 는 인덱스(행마다 붙은 이름표). 파일에 없던 숫자고,
#   나중에 줄을 골라내도 원래 번호를 달고 다녀 (05단원에서 중요해).


# =====================================================================
# 2. DataFrame 과 Series - 표 전체 vs 열 하나
# =====================================================================
# DataFrame = 가로세로 있는 표(엑셀 시트). Series = 그중 열 하나.
# 짝으로 기억해: 2차원 배열 <-> DataFrame, 1차원 배열 <-> Series.
# 차이는 이름표(인덱스·열 이름)가 붙어 있다는 것뿐이야.
oil = df["오일온도"]
print(type(df).__name__, df.shape, "ndim", df.ndim)
print(type(oil).__name__, oil.shape, "ndim", oil.ndim)
arr = oil.to_numpy()          # 이름표 떼고 NumPy 배열만 남기기
print(type(arr).__name__, arr[:3])
# [실제 화면]
#    DataFrame (200, 7) ndim 2
#    Series (200,) ndim 1
#    ndarray [51.3 56.8 55.7]
# [읽는 법] 표는 (행, 열) 두 숫자, 열 하나는 (200,) 처럼 숫자 하나. ndim 은 차원 수(표 2, 열 1).
#   to_numpy() 를 붙이면 이름표가 떨어진 ndarray 가 돼.


# =====================================================================
# 3. 대괄호 한 겹 vs 두 겹  (함정 ②)
# =====================================================================
# 이름 하나를 주면 Series, 목록을 주면 DataFrame. 목록 안에 이름이 하나뿐이어도
# 목록이니까 표가 나와. 화면으론 구별이 잘 안 되니까 shape 로 확인해.
oil1 = df[["오일온도"]]
part = df[["측정시각", "오일온도", "가동상태"]]
print("df['오일온도']   ", type(oil).__name__, oil.shape)
print("df[['오일온도']] ", type(oil1).__name__, oil1.shape)
print("세 열           ", type(part).__name__, part.shape)
# [실제 화면]
#    df['오일온도']    Series (200,)
#    df[['오일온도']]  DataFrame (200, 1)
#    세 열            DataFrame (200, 3)
# [읽는 법] (200,) 은 Series, (200, 1) 은 열 하나짜리 표. 계산할 땐 보통 한 겹(Series)을 써.


# =====================================================================
# 4. read_csv 손잡이들 - 읽는 순간에 정하기
# =====================================================================
# 손잡이 = 괄호 안에 넣는 설정. 쉼표로 여러 개를 한 번에 줄 수 있어.
#   sep=";"                  칸 나누는 글자(구분자). 기본은 쉼표
#   header=None / header=0   첫 줄을 값으로 / 열 이름으로 (기본 0)
#   names=[...]              열 이름을 내가 정하기 (개수 맞춰야 해)
#   index_col="측정시각"     이 열을 인덱스로. 열 수가 하나 줄어
#   usecols=[...]            이 열들만 읽기 (이름으로 주는 게 안전)
#   nrows=5                  앞에서 5줄만 (큰 파일 미리보기)
#   na_values=...            이 값은 빈 칸으로 보기 (예: -999 같은 약속값)
#   dtype={"열": "str"}      이 열을 글자로 읽기 (설비번호 '007' 같은 열)
#   parse_dates=["측정시각"] 이 열을 날짜·시간으로 읽기 (그래야 뺄셈이 돼)

# 4-1. sep 와 index_col
semi7 = pd.read_csv(SEMI, encoding="utf-8-sig", sep=";")
bytime = pd.read_csv(COMP, encoding="utf-8-sig", index_col="측정시각")
print("semi7 :", semi7.shape)
print("bytime:", bytime.shape, "/ 인덱스 이름:", bytime.index.name)
print("df 의 인덱스   :", df.index)
print("bytime 인덱스 앞 2개:", bytime.index[:2].tolist())
# [실제 화면]
#    semi7 : (200, 7)
#    bytime: (200, 6) / 인덱스 이름: 측정시각
#    df 의 인덱스   : RangeIndex(start=0, stop=200, step=1)
#    bytime 인덱스 앞 2개: ['2020-02-27 06:38:47', '2020-02-27 07:28:21']
# [읽는 법] 세미콜론 파일도 sep 만 맞추면 (200, 7). index_col 로 측정시각을 이름표로
#   올리면 열에서 빠지니까 7 -> 6. 그리고 index.name 이 생겨.
#   기본 인덱스는 RangeIndex(0부터 199까지 번호).

# 4-2. header·names·usecols·nrows
raw = pd.read_csv(COMP, encoding="utf-8-sig", header=None, nrows=2)
print(raw)
named = pd.read_csv(COMP, encoding="utf-8-sig", header=0, nrows=2,
                    names=["시각", "압축", "배출", "저장", "오일", "전류", "상태"])
print(list(named.columns))
few = pd.read_csv(COMP, encoding="utf-8-sig", usecols=["측정시각", "오일온도"], nrows=5)
print(few.shape)
# [실제 화면]
#                         0     1      2     3     4     5     6
#    0                 측정시각  압축압력   배출압력  저장압력  오일온도  모터전류  가동상태
#    1  2020-02-27 06:38:47   9.3  -0.02   9.3  51.3  6.04    가동
#    ['시각', '압축', '배출', '저장', '오일', '전류', '상태']
#    (5, 2)
# [읽는 법] header=None 이면 열 이름 줄(측정시각,압축압력...)도 0번 줄 값이 되고,
#   열 이름은 0~6 번호가 돼. 열 이름 줄이 없는 파일에 쓰는 손잡이야.
#   header=0 + names 는 "첫 줄은 이름 줄인데, 이름은 내가 새로 붙일게" 라는 뜻.

# 4-3. na_values·dtype·parse_dates
nv = pd.read_csv(COMP, encoding="utf-8-sig", na_values=[-0.02])
print("배출압력 빈 칸: 그냥", int(df["배출압력"].isna().sum()), "/ na_values=-0.02", int(nv["배출압력"].isna().sum()))
as_text = pd.read_csv(COMP, encoding="utf-8-sig", dtype={"압축압력": "str"})
print("압축압력 dtype:", df["압축압력"].dtype, "->", as_text["압축압력"].dtype)
timed = pd.read_csv(COMP, encoding="utf-8-sig", parse_dates=["측정시각"])
print("측정시각 dtype:", df["측정시각"].dtype, "->", timed["측정시각"].dtype)
# [실제 화면]
#    배출압력 빈 칸: 그냥 0 / na_values=-0.02 171
#    압축압력 dtype: float64 -> str
#    측정시각 dtype: str -> datetime64[us]
# [읽는 법] na_values=-0.02 는 연습용 예시야(실제로 -0.02 가 빈 칸이란 뜻은 아님).
#   "-999 는 측정 실패" 같은 약속값을 읽는 순간 빈 칸으로 바꿀 때 써.
#   dtype 과 parse_dates 는 "이 열을 무슨 자료형으로 읽을지" 를 내가 정하는 것.


# =====================================================================
# 5. 구조 보는 네 가지 + info()
# =====================================================================
# shape(크기), columns(열 이름), index(행 이름표), dtypes(열마다 자료형).
# 넷 다 괄호 없이 써. "들고 있는 건 괄호 없이, 시키는 건 괄호 붙여서."
# info() 는 이 넷을 한 화면에 + 열마다 값이 든 칸 수(Non-Null Count)까지 보여 줘.
print(df.shape, len(df))           # len 은 행 수만
print(df.columns)
print(list(df.columns))            # list 로 감싸면 짧게 찍혀
print(df.dtypes.to_string())
# [실제 화면]
#    (200, 7) 200
#    Index(['측정시각', '압축압력', '배출압력', '저장압력', '오일온도', '모터전류', '가동상태'], dtype='str')
#    ['측정시각', '압축압력', '배출압력', '저장압력', '오일온도', '모터전류', '가동상태']
#    측정시각        str
#    압축압력    float64
#    배출압력    float64
#    저장압력    float64
#    오일온도    float64
#    모터전류    float64
#    가동상태        str
# [읽는 법] float64 = 소수, str = 글자. 측정시각이 str 이라는 걸 기억해 둬 (11번 실수에서 나와).

df.info()                          # print 로 감싸지 마. 혼자 찍고 끝나는 명령이야
# [실제 화면]
#    <class 'pandas.DataFrame'>
#    RangeIndex: 200 entries, 0 to 199
#    Data columns (total 7 columns):
#     #   Column  Non-Null Count  Dtype
#    ---  ------  --------------  -----
#     0   측정시각    200 non-null    str
#     1   압축압력    200 non-null    float64
#     2   배출압력    200 non-null    float64
#     3   저장압력    200 non-null    float64
#     4   오일온도    199 non-null    float64
#     5   모터전류    200 non-null    float64
#     6   가동상태    200 non-null    str
#    dtypes: float64(5), str(2)
#    memory usage: 11.1 KB
# [읽는 법] 오일온도만 199 non-null. 200줄 중 1칸이 비어 있다는 뜻이야.
#   그래서 1번의 오일온도 평균 63.1819 는 200 이 아니라 199 로 나눈 값이야.
print("열마다 빈 칸:", df.isna().sum().to_dict())
print("전체 빈 칸:", int(df.isna().sum().sum()))
print("오일온도 값 있는 칸:", df["오일온도"].count())
# [실제 화면]
#    열마다 빈 칸: {'측정시각': 0, '압축압력': 0, '배출압력': 0, '저장압력': 0, '오일온도': 1, '모터전류': 0, '가동상태': 0}
#    전체 빈 칸: 1
#    오일온도 값 있는 칸: 199
# [읽는 법] isna() 는 칸마다 비었나 True/False. sum() 한 번이면 열마다, 두 번이면 전체 개수.
#   count() 는 거꾸로 값이 있는 칸 수. to_dict() 는 {이름: 값} 사전으로 바꿔 한 줄로 찍는 용도.


# =====================================================================
# 6. head() / tail() - 생김새 보기
# =====================================================================
# 앞(head)이나 뒤(tail)에서 몇 줄만. 숫자 안 주면 5줄.
# 열 이름·값 크기·날짜 모양을 확인하는 용도지, 빈 칸 세는 용도가 아니야.
small = pd.read_csv(SMALL, encoding="utf-8-sig")
print(small.head())
print(small.tail(3))
# [실제 화면]
#                      측정시각  압축압력  배출압력  저장압력  오일온도  모터전류 가동상태
#    0  2020-02-27 06:38:47  9.30 -0.02  9.30  51.3  6.04   가동
#    1  2020-02-27 07:28:21  8.55 -0.02  8.55  56.8  0.04   정지
#    2  2020-02-27 08:17:54  8.67 -0.02  8.67  55.7  0.03   정지
#    3  2020-02-27 09:07:27  9.76 -0.02  9.76   NaN  3.81   가동
#    4  2020-02-27 09:57:01  8.49 -0.02  8.49  55.3  0.04   정지
#                       측정시각  압축압력  배출압력  저장압력  오일온도  모터전류 가동상태
#    27  2020-02-28 05:38:37  8.42 -0.02  8.42  51.8  0.04   정지
#    28  2020-02-28 06:28:10  8.62 -0.02  8.62  53.7  0.04   정지
#    29  2020-02-28 07:17:45  8.75 -0.02  8.75  54.6  0.04   정지
# [읽는 법] head() 의 3번 줄 오일온도가 NaN (빈 칸). tail(3) 은 인덱스 27 28 29 를 그대로 달고 나와.
#   기억할 문장: "head 는 생김새, info 는 빈 칸."


# =====================================================================
# 7. describe() - 숫자 열 요약 여덟 줄
# =====================================================================
# count(값 있는 칸 수)·mean(평균)·std(표준편차)·min·25%·50%(중앙값)·75%·max.
# 숫자 열만 보여 주고 글자 열은 말없이 빼. 글자 열까지 보려면 include="all".
# .round(2) 는 화면용 반올림(원본은 안 바뀜), .to_string() 은 중간 ... 없이 다 찍기.
print(df.describe().round(2).to_string())
# [실제 화면]
#             압축압력    배출압력    저장압력    오일온도    모터전류
#    count  200.00  200.00  200.00  199.00  200.00
#    mean     9.17   -0.02    9.17   63.18    2.06
#    std      0.58    0.05    0.58    6.25    2.20
#    min      8.13   -0.03    8.13   50.10    0.03
#    25%      8.70   -0.02    8.70   58.10    0.04
#    50%      9.18   -0.02    9.18   62.90    0.04
#    75%      9.66   -0.02    9.66   68.10    3.81
#    max     10.22    0.60   10.22   75.00    6.19
# [읽는 법] 오일온도 count 199 (빈 칸 하나 빠짐), mean 63.18, 50% 62.90.
#   평균과 중앙값이 가까우면 값이 한쪽으로 안 치우친 거야. 모터전류는? 8번에서 봐.

print(df.describe(include="all").to_string())
# [실제 화면]
#                           측정시각        압축압력        배출압력        저장압력        오일온도        모터전류 가동상태
#    count                   200  200.000000  200.000000  200.000000  199.000000  200.000000  200
#    unique                  200         NaN         NaN         NaN         NaN         NaN    2
#    top     2020-02-27 06:38:47         NaN         NaN         NaN         NaN         NaN   정지
#    freq                      1         NaN         NaN         NaN         NaN         NaN  104
#    mean                    NaN    9.172200   -0.016950    9.171400   63.181910    2.060850  NaN
#    std                     NaN    0.583699    0.047173    0.582497    6.249822    2.196505  NaN
#    min                     NaN    8.130000   -0.030000    8.130000   50.100000    0.030000  NaN
#    25%                     NaN    8.700000   -0.020000    8.697500   58.100000    0.040000  NaN
#    50%                     NaN    9.175000   -0.020000    9.175000   62.900000    0.040000  NaN
#    75%                     NaN    9.665000   -0.020000    9.655000   68.100000    3.812500  NaN
#    max                     NaN   10.220000    0.600000   10.220000   75.000000    6.190000  NaN
# [읽는 법] 글자 열은 unique(종류 수)·top(제일 많은 값)·freq(그 값 개수) 줄이 생겨.
#   숫자 열 칸은 NaN 으로 비고. 측정시각 unique 200 = 줄마다 다 달라 (식별 열).

# 7-1. 여덟 줄을 한 줄씩 손으로 - describe 가 뭘 계산했는지 확인
print("count  ", oil.count())
print("mean   ", round(oil.mean(), 4), "/ median", oil.median())
print("std    ", round(oil.std(), 4))
print("min/max", oil.min(), oil.max())
print("25%    ", oil.quantile(0.25), "/ 75%", oil.quantile(0.75))
# [실제 화면]
#    count   199
#    mean    63.1819 / median 62.9
#    std     6.2498
#    min/max 50.1 75.0
#    25%     58.1 / 75% 68.1
# [읽는 법] describe 의 숫자랑 똑같아. 빈 칸은 알아서 빼고 계산해.

# 7-2. 표준편차 분모 - Pandas 는 N-1, NumPy 는 N
print("Pandas std()       : %.4f" % oil.std())
print("NumPy  np.nanstd   : %.4f" % np.nanstd(oil.to_numpy()))
print("Pandas std(ddof=0) : %.4f" % oil.std(ddof=0))
# [실제 화면]
#    Pandas std()       : 6.2498
#    NumPy  np.nanstd   : 6.2341
#    Pandas std(ddof=0) : 6.2341
# [읽는 법] 같은 데이터인데 6.2498 vs 6.2341. Pandas 는 N-1(표본 표준편차), NumPy 는 N 으로 나눠.
#   ddof=0 을 주면 Pandas 도 N 으로 나눠서 NumPy 와 같아져.


# =====================================================================
# 8. 평균 vs 중앙값 - 모터전류 51배 사건  (이 단원의 핵심)
# =====================================================================
# 둘 다 맞는 숫자인데 51배나 차이 나. 압축기가 켜졌다(가동) 꺼졌다(정지) 해서
# 큰 값 덩어리와 0 근처 덩어리가 섞인 거야. 조건으로 나눠 보면 바로 보여.
amp = df["모터전류"]
print("평균 %.4f / 중앙값 %.2f / 배수 %.1f" % (amp.mean(), amp.median(), amp.mean() / amp.median()))
run = amp[df["가동상태"] == "가동"]
stop = amp[df["가동상태"] == "정지"]
print("가동 %d줄 평균 %.4f" % (len(run), run.mean()))
print("정지 %d줄 평균 %.4f" % (len(stop), stop.mean()))
# [실제 화면]
#    평균 2.0608 / 중앙값 0.04 / 배수 51.5
#    가동 96줄 평균 4.2504
#    정지 104줄 평균 0.0397
# [읽는 법] 평균 2.06A 는 가동(4.25A)도 정지(0.04A)도 아닌, 아무 상태도 대표하지 못하는 숫자야.
#   보고할 땐 "전체 평균 2.06A, 단 가동 중(96개) 4.25A, 정지 중(104개) 0.04A" 처럼
#   조건과 분모를 같이 적어.


# =====================================================================
# 9. 글자 열은 "세기" - value_counts / unique / nunique
# =====================================================================
# 글자 열은 재는(평균) 게 아니라 세는 거야.
# value_counts = 종류 + 개수 (많은 순, 빈 칸 안 셈), unique = 종류만, nunique = 종류 수.
state = df["가동상태"]
print(state.value_counts().to_string())
print(state.value_counts(normalize=True).to_string())
print("unique :", state.unique().tolist())
print("nunique:", state.nunique(), "/ 측정시각 nunique:", df["측정시각"].nunique())
# [실제 화면]
#    가동상태
#    정지    104
#    가동     96
#    가동상태
#    정지    0.52
#    가동    0.48
#    unique : ['가동', '정지']
#    nunique: 2 / 측정시각 nunique: 200
# [읽는 법] normalize=True 면 비율(합이 1). unique() 뒤에 .tolist() 를 붙이면 깔끔한 목록.
#   nunique 가 행 수(200)와 같으면 줄마다 다른 식별 열이야(측정시각).

# 9-1. 0/1 신호 열 - 숫자처럼 생긴 세는 열
digi = pd.read_csv(DIGI, encoding="utf-8-sig")
print(digi["압축기"].describe().round(2).to_string())
print(digi["압축기"].value_counts().to_string())
# [실제 화면]
#    count    120.00
#    mean       0.91
#    std        0.29
#    min        0.00
#    25%        1.00
#    50%        1.00
#    75%        1.00
#    max        1.00
#    압축기
#    1    109
#    0     11
# [읽는 법] describe 의 mean 0.91 은 사실 "1 의 비율"(109/120) 이고, 25%·50% 같은 줄은 뜻이 없어.
#   판별 기준: "그 열로 덧셈을 해서 뜻이 있나?" 있으면 describe(재는 열), 없으면 value_counts(세는 열).


# =====================================================================
# 10. to_csv - 표 저장하기
# =====================================================================
# read_csv 의 반대. 행 이름표가 Pandas 가 붙인 0,1,2... 면 index=False 를 꼭 줘.
# 요약표처럼 이름표가 데이터(열 이름)면 index_label="열이름" 으로 이름 붙여서 저장해.
# 저장할 때 utf-8-sig 는 BOM 을 붙여서 엑셀에서 한글이 안 깨지게 해 줘.
small.to_csv(os.path.join(OUT, "작은표_index없이.csv"), encoding="utf-8-sig", index=False)

# 열마다 한 줄인 구조 요약표 - pd.DataFrame({열 이름: 값들}) 로 직접 만들기
scan = pd.DataFrame({
    "dtype": df.dtypes.astype("str"),
    "값있는칸": df.count(),
    "빈칸": df.isna().sum(),
    "종류수": df.nunique(),
})
scan["빈칸비율%"] = (scan["빈칸"] / len(df) * 100).round(1)   # 없는 이름에 넣으면 새 열이 생겨
print(scan.to_string())
scan.to_csv(os.path.join(OUT, "구조요약.csv"), encoding="utf-8-sig", index_label="열이름")
back = pd.read_csv(os.path.join(OUT, "작은표_index없이.csv"), encoding="utf-8-sig")
print("다시 읽은 작은 표:", back.shape, "/ 원본과 같나:", back.equals(small))
print("요약표 다시 읽은 열:", list(pd.read_csv(os.path.join(OUT, "구조요약.csv"), encoding="utf-8-sig").columns))
# [실제 화면]
#            dtype  값있는칸  빈칸  종류수  빈칸비율%
#    측정시각      str   200   0  200    0.0
#    압축압력  float64   200   0  130    0.0
#    배출압력  float64   200   0    5    0.0
#    저장압력  float64   200   0  127    0.0
#    오일온도  float64   199   1  139    0.5
#    모터전류  float64   200   0   40    0.0
#    가동상태      str   200   0    2    0.0
#    다시 읽은 작은 표: (30, 7) / 원본과 같나: True
#    요약표 다시 읽은 열: ['열이름', 'dtype', '값있는칸', '빈칸', '종류수', '빈칸비율%']
# [읽는 법] equals() 는 "값까지 같나" 를 True/False 하나로 답해 줘. 눈으로 비교하지 말고 이걸 써.
#   요약표는 열 이름이 인덱스라서 index_label 로 "열이름" 열이 되어 저장됐어.


# =====================================================================
# 11. 자주 하는 실수 - 직접 돌려 본 결과
# =====================================================================
# 11-1. 구분자 안 맞추고 읽기 -> 오류 없이 (200, 1)
semi = pd.read_csv(SEMI, encoding="utf-8-sig")
print("sep 없이 읽은 shape:", semi.shape)
# [실제 화면]
#    sep 없이 읽은 shape: (200, 1)
# 그리고 나중에 열을 부르는 순간 터져:
# semi['압축압력']   <- 이러면 에러
#    -> KeyError: '압축압력'
# [읽는 법] 칸 수가 1 이면 sep=";" 부터 의심해. 읽은 직후 shape 찍는 이유가 이거야.

# 11-2. 숫자 열을 글자로 읽고 계산 -> mean 은 멈추고, sum 은 글자를 이어 붙임
two = as_text["압축압력"].head(2)
print("값:", two.tolist())
print("글자 sum:", repr(two.sum()), "/ 진짜 합:", round(df["압축압력"].head(2).sum(), 2))
# [실제 화면]
#    값: ['9.3', '8.55']
#    글자 sum: '9.38.55' / 진짜 합: 17.85
# two.mean()   <- 이러면 에러
#    -> TypeError: Cannot perform reduction 'mean' with string dtype
# [읽는 법] sum 은 오류 없이 '9.38.55' 같은 엉뚱한 글자를 줘. dtypes 를 먼저 보고
#   숫자 열이 str 이면 읽는 법을 고쳐.

# 11-3. head() 로 빈 칸 확인 -> 놓친다
print("head(3) 의 빈 칸:", int(df.head(3).isna().sum().sum()), "/ 실제 표의 빈 칸:", int(df.isna().sum().sum()))
# [실제 화면]
#    head(3) 의 빈 칸: 0 / 실제 표의 빈 칸: 1
# [읽는 법] 빈 칸은 info() 나 isna().sum() 으로 세.

# 11-4. describe() 했으니 다 봤다고 착각 -> 글자 열은 빠져
print("표의 열 수:", df.shape[1], "/ describe 에 나온 열 수:", df.describe().shape[1])
# [실제 화면]
#    표의 열 수: 7 / describe 에 나온 열 수: 5
# [읽는 법] 측정시각·가동상태가 말없이 빠졌어. include="all" 을 주거나 value_counts 로 따로 봐.

# 11-5. index=False 없이 저장 -> 다시 읽으면 Unnamed: 0 열이 생겨
small.to_csv(os.path.join(OUT, "작은표_그냥저장.csv"), encoding="utf-8-sig")
back1 = pd.read_csv(os.path.join(OUT, "작은표_그냥저장.csv"), encoding="utf-8-sig")
print("다시 읽은 shape:", small.shape, "->", back1.shape)
print("늘어난 열:", [c for c in back1.columns if c not in small.columns])
print("그 열 평균:", back1["Unnamed: 0"].mean(), " <- 뜻 없는 숫자")
# [실제 화면]
#    다시 읽은 shape: (30, 7) -> (30, 8)
#    늘어난 열: ['Unnamed: 0']
#    그 열 평균: 14.5  <- 뜻 없는 숫자

# 11-6. 측정시각은 그냥 읽으면 글자라서 뺄셈이 안 돼
# df["측정시각"].max() - df["측정시각"].min()   <- 이러면 에러
#    -> TypeError: unsupported operand type(s) for -: 'str' and 'str'
print("parse_dates 로 읽으면:", timed["측정시각"].max() - timed["측정시각"].min())
# [실제 화면]
#    parse_dates 로 읽으면: 8 days 11:42:26

# 11-7. info() 를 print() 로 감싸면 끝에 None 이 한 줄 더 붙어
print(small[["오일온도"]].info())
# [실제 화면]
#    <class 'pandas.DataFrame'>
#    RangeIndex: 30 entries, 0 to 29
#    Data columns (total 1 columns):
#     #   Column  Non-Null Count  Dtype
#    ---  ------  --------------  -----
#     0   오일온도    29 non-null     float64
#    dtypes: float64(1)
#    memory usage: 372.0 bytes
#    None
# [읽는 법] 맨 끝 None 이 군더더기. info() 는 혼자 찍고 아무것도 안 돌려줘서 그래.


# =====================================================================
# 명령어 치트시트
# =====================================================================
#  import pandas as pd                       Pandas 를 pd 로 (as pd 빼면 NameError)
#  pd.read_csv(파일, encoding="utf-8-sig")   CSV 읽기. 읽고 바로 shape
#    sep=";"                                 구분자. 안 맞으면 (200, 1)
#    header=None / header=0                  첫 줄을 값으로 / 열 이름으로 (기본 0)
#    names=[...]                             열 이름 직접 (개수 맞추기)
#    index_col="열"                          그 열을 인덱스로 (열 수 하나 줄어)
#    usecols=[...]                           필요한 열만 (이름으로 주기)
#    nrows=5                                 앞 5줄만
#    na_values=...                           이 값을 빈 칸으로 (-999 같은 약속값)
#    dtype={"열": "str"}                     글자로 읽기 ('007' 같은 열)
#    parse_dates=["열"]                      날짜·시간으로 읽기 (그래야 뺄셈)
#  df["열"]                                  열 하나 -> Series
#  df[["열1", "열2"]]                        열 여러 개 -> DataFrame (목록이면 표)
#  df.shape / len(df)                        (행, 열) / 행 수만. 괄호 없음
#  df.columns / list(df.columns)             열 이름들
#  df.index / df.index.name                  행 이름표 (기본 RangeIndex) / 그 이름
#  df.dtypes                                 열마다 자료형 (float64·int64·str)
#  df.ndim                                   차원 수 (표 2, 열 1)
#  df.info()                                 구조 한 화면 요약. print 금지
#  df.head(n) / df.tail(n)                   앞 / 뒤 n줄 (기본 5)
#  df.describe()                             숫자 열 여덟 줄 요약 (글자 열 빠짐)
#  df.describe(include="all")                모든 열 (unique·top·freq 추가)
#  .round(2)                                 반올림 (원본 안 바뀜)
#  .to_string()                              줄임 없이 다 찍기
#  .tolist() / .to_dict() / .to_numpy()      리스트 / 사전 / NumPy 배열(이름표 떨어짐)
#  .mean() .median() .std() .min() .max()    빈 칸 빼고 계산
#  .std(ddof=0)                              분모 N (NumPy 와 같아짐)
#  .quantile(0.25)                           25% 자리 값
#  .count()                                  값 있는 칸 수
#  .isna()                                   칸마다 비었나. .sum().sum() 이면 전체 개수
#  .value_counts() / (normalize=True)        값마다 개수 / 비율 (빈 칸 안 셈)
#  .unique() / .nunique()                    종류 목록 / 종류 수 (행 수와 같으면 식별 열)
#  .equals(다른표)                           값까지 같나 True/False
#  pd.DataFrame({...})                       표 직접 만들기 {열 이름: 값들}
#  df["새열"] = ...                          새 열 만들기
#  df.to_csv(파일, encoding="utf-8-sig", index=False)   저장. index=False 잊지 마
#  index_label="열이름"                      인덱스를 이름 붙여 저장 (요약표)


# =====================================================================
# 연습문제 길잡이
# =====================================================================
# 이 단원 문제: 실습\데이터분석_문제\문제\04_Pandas_표열기와_구조보기_문제.py
#
# 실습 ① 세미콜론 파일을 제대로 읽고 뼈대 보기
#   손잡이 세 개(구분자·열 3개만·측정시각을 인덱스로)를 한 번에 줘서 읽고, shape·열 이름·
#   dtypes·info()·앞뒤 2줄·빈 칸 수를 찍은 뒤 쉼표 파일과 같은지 검산.
#   - 힌트: 열을 3개 골랐는데 shape 열 수가 3 이 아니면 정상. index_col 로 보낸 열이 어디 갔지? (4번)
#   - 힌트: 마지막 검산은 "두 표가 값까지 같나" 를 True/False 하나로 답하는 함수 (10번).
#     쉼표 파일도 손잡이를 똑같이 줘야 True 가 나와.
#
# 실습 ② 작은 표 30줄로 통계 미리보기
#   small 로 shape·빈 칸, describe(), 오일온도 여덟 줄 손계산, 가동상태 세기와 정지 비율,
#   모터전류 평균/중앙값 배수, 요약표 저장까지.
#   - 힌트: 오일온도 count 가 30 이 아니어도 놀라지 마. 6번 head() 화면에서 NaN 이 어디 있었지?
#   - 힌트: 배수가 200행 표(51.5)와 달라. 정지 비율이 두 표에서 어떻게 다른지 보면 이유가 나와.
#     요약표는 10번의 scan 을 참고하되 index_label 로 저장해.
#
# 숙제 - 압축압력과 저장압력은 같은 열일까?
#   describe() 여덟 줄이 거의 같은 두 열이 진짜 똑같은지 확인.
#   - 힌트: 두 표(열)가 같은지 확인할 때 쓴 함수를 써 봐. 몇 줄이 다른지 세는 법은 05단원에서.


# =====================================================================
# 한 줄 정리
# =====================================================================
# - 읽었으면 shape, 그다음 info(). 오류가 안 났다고 맞은 게 아니야.
# - 이름 하나면 Series, 목록이면 DataFrame. 덧셈에 뜻이 있으면 describe, 없으면 value_counts.
# - 평균 하나만 믿지 말고 중앙값·조건·분모를 같이 봐. 저장할 땐 index=False.
