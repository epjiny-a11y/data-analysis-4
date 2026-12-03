# =====================================================================
#  07. 결측치 - 확인부터 처리까지  (교재 15단원)
# =====================================================================
#  한 줄 요약: 빈 칸(결측치)을 정확히 세고, 지울지 채울지 정한 다음,
#             무엇을 지우고 채웠는지 숫자로 남기는 단원이야.
#  왜 배워?: 사출성형 공정 표 250줄에 빈 칸이 475개 있어. 빈 칸은 에러를 안 내고
#            틀린 숫자를 조용히 만들어. 최대사출속도 평균은 78.12인데, 분모를 잘못 잡으면
#            이 설비가 한 번도 낸 적 없는 44.06이 나와.
#            기억할 문장: "빈 칸은 틀린 값이 아니라 모르는 값이다." (못 잰 온도는 0도가 아니라 '모름')
#  보는 법: 위에서부터 읽으면서 py 07_결측치.py 로 돌려 봐. 섹션마다 [실제 화면] 이랑 비교해.
#  이 파일에서 할 것:
#    1) 빈 칸은 isna() 로 센다          2) NaN 은 == 로 못 찾는다
#    3) 평균·합계는 조용히 분모를 바꾼다  4) 0·공백·999 는 빈 칸이 아니다 (센티넬)
#    5) 분모를 바꾸면 비율이 달라진다     6) axis - 열별이냐 줄별이냐 (+ & | ^)
#    7) 지우기 - dropna 의 손잡이 네 개   8) 채우기 - fillna, ffill, 그룹별
#    끝) 명령어 치트시트 / 연습문제 길잡이 / 한 줄 정리
# =====================================================================

import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))   # 이 파일이 있는 폴더
DATA = os.path.join(HERE, "..", "..", "data")         # 저장소 맨 위의 data 폴더
os.chdir(DATA)   # 이제 pd.read_csv("17_열처리.csv") 처럼 파일 이름만 써도 돼

PROC = "15_사출성형_공정.csv"   # 250행 22열. 주 데이터
LOG = "15_사출성형_로그.csv"    # 16행 7열. 설명용 작은 표

# 결과 CSV 저장 폴더 (원본 data 폴더는 읽기만 해)
OUT = os.path.join(HERE, "outputs", "결과")
os.makedirs(OUT, exist_ok=True)   # exist_ok=True 없으면 두 번째 실행부터 에러

TARGET = "불량여부"                    # 정답(라벨) 열. 추측으로 채우면 안 돼
META = ["측정시각", "사출기", TARGET]   # 정답 + 식별 열(언제·어느 설비 기록인지). 채우면 안 되는 열
RULES = {"배럴온도": [999], "사출압력": [0], "스크루속도": [-999]}   # 로그 표의 센티넬 규칙

df = pd.read_csv(PROC, encoding="utf-8-sig")
log = pd.read_csv(LOG, encoding="utf-8-sig")
print(df.shape, log.shape)
# [실제 화면]
#    (250, 22) (16, 7)
# [읽는 법] 읽은 다음 줄은 거의 항상 shape 야. 250x22 = 5500칸이라 눈으로는 못 세.
# ^^ 여기까지 치고 실행


# =====================================================================
# 1. 빈 칸은 isna() 로 센다
# =====================================================================
# isna() 는 칸마다 "비었나?" 를 True/False 로 표시해.
# True 는 1, False 는 0 으로 계산되니까 더하면 개수, 평균 내면 비율이 돼.
# sum() 이 두 번인 이유: 첫 번째가 열마다 더하고, 두 번째가 그 숫자들을 또 더해서 표 전체가 돼.
print("공정 표 빈 칸:", int(df.isna().sum().sum()), "개   로그 표 빈 칸:", int(log.isna().sum().sum()), "개")
print()
counts = df.isna().sum()          # 열마다 빈 칸 개수 (22줄짜리 Series)
print(counts[counts > 0])         # 빈 칸 있는 열만
print()
print("isnull 도 같은 함수?:", df.isnull().equals(df.isna()))   # isnull = isna 의 다른 이름
print("빈 칸 비율 상위 3 (0~1):")
print(df.isna().mean().sort_values(ascending=False, kind="stable").head(3))
# [실제 화면]
#    공정 표 빈 칸: 475 개   로그 표 빈 칸: 5 개
#
#    스크루속도       1
#    사출압력        3
#    스크루위치       5
#    전환위치        9
#    계량시간        9
#    계량시작위치     34
#    계량시작점      34
#    최소쿠션       34
#    최대사출압      60
#    전환압력       68
#    최대사출속도    109
#    감압시간      109
#    dtype: int64
#
#    isnull 도 같은 함수?: True
#    빈 칸 비율 상위 3 (0~1):
#    최대사출속도    0.436
#    감압시간      0.436
#    전환압력      0.272
#    dtype: float64
# [읽는 법] 22열 중 12열에 빈 칸이 있어. isna().mean() 은 0~1 비율이라 100 곱하면 %.
#   kind="stable" 은 값이 같을 때(109, 109) 원래 열 순서를 지켜 줘. 안 주면 실행마다 순서가 바뀔 수 있어.
# ^^ 여기까지 치고 실행


# =====================================================================
# 2. NaN 은 == 로 못 찾는다
# =====================================================================
# NaN(Not a Number, 비어 있다는 표시)은 자기 자신과도 같지 않아.
# 그래서 == 로 찾으면 에러 없이 한 줄도 안 걸려. "빈 칸 없네" 하고 착각하기 딱 좋아.
s = log["배럴온도"]
print("nan == nan        :", float("nan") == float("nan"))
print("== nan 으로 찾은 줄:", int((s == float("nan")).sum()))   # <- 자주 하는 실수. 0줄
print("isna() 로 찾은 줄  :", int(s.isna().sum()))
print("notna() 줄        :", int(s.notna().sum()), "/ ~isna() 줄:", int((~s.isna()).sum()))
print()
# 날짜 열에서는 NaN 대신 NaT(Not a Time)로 찍혀. 그래도 isna() 가 똑같이 잡아.
when = pd.to_datetime(pd.Series(["2024-05-07 08:00", None]))
print(when.tolist(), "-> isna:", when.isna().tolist())
# pd.isna(값) 은 값 하나를 검사해. NaN · None · pd.NA · NaT 다 True.
print("pd.isna:", [pd.isna(v) for v in (float("nan"), None, pd.NA, pd.NaT, 0)])
# [실제 화면]
#    nan == nan        : False
#    == nan 으로 찾은 줄: 0
#    isna() 로 찾은 줄  : 2
#    notna() 줄        : 14 / ~isna() 줄: 14
#
#    [Timestamp('2024-05-07 08:00:00'), NaT] -> isna: [False, True]
#    pd.isna: [True, True, True, True, False]
# [읽는 법] == 쪽은 0줄, isna 쪽은 2줄. 둘이 다르면 == 쪽이 틀린 거야.
#   마지막 0 은 False - 0 은 '적혀 있는 값' 이라 빈 칸이 아니야(4번에서 다시 나와).
# ^^ 여기까지 치고 실행


# =====================================================================
# 3. 평균·합계는 조용히 분모를 바꾼다  (이 단원에서 가장 중요)
# =====================================================================
# mean() 은 빈 칸을 건너뛰고 분모에서도 빼. 세 칸짜리인데 두 칸의 평균이 나오는 거야.
# 모으는 계산(mean, sum, count)은 건너뛰고, 한 칸씩 하는 계산(s + 1)은 NaN 을 그대로 남겨.
s = pd.Series([10, None, 20])
print("s.mean()            :", s.mean(), " <- (10+20)/2")
print("s.mean(skipna=False):", s.mean(skipna=False))
print("s.sum()             :", s.sum())
print("s.count(), len(s)   :", s.count(), ",", len(s))
print("s + 1               :", (s + 1).tolist())
print()
v = df["최대사출속도"]
print(f"최대사출속도 mean()      : {v.mean():.2f} (n={v.count()})")
print(f"최대사출속도 sum()/len() : {v.sum() / len(v):.2f} (n={len(v)})  <- 틀린 분모")
print("실제 값 범위:", v.min(), "~", v.max())
# [실제 화면]
#    s.mean()            : 15.0  <- (10+20)/2
#    s.mean(skipna=False): nan
#    s.sum()             : 30.0
#    s.count(), len(s)   : 2 , 3
#    s + 1               : [11.0, nan, 21.0]
#
#    최대사출속도 mean()      : 78.12 (n=141)
#    최대사출속도 sum()/len() : 44.06 (n=250)  <- 틀린 분모
#    실제 값 범위: 77.95 ~ 78.33
# [읽는 법] count() 와 len() 이 다르면 빈 칸이 있는 거야. 44.06 은 실제 범위(77.95~78.33) 밖이야.
#   그래서 평균 옆에는 개수를 같이 적어: "78.12 (n=141)".
# ^^ 여기까지 치고 실행

# info() 의 Non-Null Count 도 같은 걸 보여 줘. info() 는 스스로 화면에 찍으니까 print 로 감싸지 마
# (감싸면 맨 끝에 None 이 한 줄 더 찍혀). 로그 표로 짧게 볼게.
log.info()
# [실제 화면]
#    <class 'pandas.DataFrame'>
#    RangeIndex: 16 entries, 0 to 15
#    Data columns (total 7 columns):
#     #   Column  Non-Null Count  Dtype  
#    ---  ------  --------------  -----  
#     0   측정시각    16 non-null     str    
#     1   사출기     15 non-null     str    
#     2   배럴온도    14 non-null     float64
#     3   사출압력    15 non-null     float64
#     4   스크루속도   15 non-null     float64
#     5   누적샷     16 non-null     int64  
#     6   불량여부    16 non-null     int64  
#    dtypes: float64(3), int64(2), str(2)
#    memory usage: 1.0 KB
# [읽는 법] Non-Null 이 16 이 아닌 열 = 빈 칸 있는 열. 배럴온도 14, 사출압력 15 ...
#   그런데 사출압력 0, 스크루속도 -999 같은 숨은 빈 칸은 여기 안 잡혀. 다음 섹션이야.
# ^^ 여기까지 치고 실행


# =====================================================================
# 4. 0·공백·999 는 빈 칸이 아니다 (센티넬)
# =====================================================================
# isna() 는 '적혀 있나' 만 봐. 0, 공백 문자, 999 는 적혀 있는 값이라 안 세.
# 센티넬(sentinel) = '값 없음' 을 나타내려고 일부러 넣어 둔 특이한 숫자 (999, -999, 0 같은 것).
# read_csv 에 na_values 를 "열: [값]" 사전으로 주면 그 값만 빈 칸으로 읽어 줘.
# parse_dates 는 그 열을 글자가 아니라 시간으로 읽게 해 (시각끼리 뺄셈이 돼, 8번에서 씀).
log_clean = pd.read_csv(LOG, encoding="utf-8-sig", na_values=RULES, parse_dates=["측정시각"])
print("빈 칸:", int(log.isna().sum().sum()), "->", int(log_clean.isna().sum().sum()))
print(log_clean.isna().sum().to_dict())
for c in ("배럴온도", "스크루속도"):
    print(f"{c} 평균: {log[c].mean():.2f} -> {log_clean[c].mean():.2f}")
print("측정시각 타입:", log_clean["측정시각"].dtype)
print("정답 열 그대로?:", log_clean[TARGET].equals(log[TARGET]))
# [실제 화면]
#    빈 칸: 5 -> 10
#    {'측정시각': 0, '사출기': 1, '배럴온도': 3, '사출압력': 3, '스크루속도': 3, '누적샷': 0, '불량여부': 0}
#    배럴온도 평균: 257.90 -> 200.89
#    스크루속도 평균: -94.55 -> 44.60
#    측정시각 타입: datetime64[us]
#    정답 열 그대로?: True
# [읽는 법] 5개 -> 10개. 숨어 있던 빈 칸 5개가 드러났어.
#   999 를 온도로 알고 평균 내면 257.90도, -999 를 속도로 알면 -94.55. 둘 다 말이 안 되는 숫자야.
# ^^ 여기까지 치고 실행

# --- 자주 하는 실수: na_values 를 목록으로 주기 ---
# na_values=[0] 이면 "모든 열의 0" 이 빈 칸이 돼. 불량여부 0(정상)까지 지워져.
wrong = pd.read_csv(LOG, encoding="utf-8-sig", na_values=[0])
print("목록으로 줬을 때 빈 칸:", int(wrong.isna().sum().sum()), " 불량여부 빈 칸:", int(wrong[TARGET].isna().sum()))
# 열 이름 오타도 에러가 안 나. 그냥 아무 일도 안 일어나.
typo = pd.read_csv(LOG, encoding="utf-8-sig", na_values={"사출 압력": [0]})
print("오타 사전으로 줬을 때 빈 칸:", int(typo.isna().sum().sum()), " <- 5 그대로. 적용 안 됨")
# [실제 화면]
#    목록으로 줬을 때 빈 칸: 20  불량여부 빈 칸: 13
#    오타 사전으로 줬을 때 빈 칸: 5  <- 5 그대로. 적용 안 됨
# [읽는 법] 정상품 13건의 라벨이 사라졌어. 그래서 꼭 사전으로 열을 지정하고,
#   적용 후 빈 칸 합계가 바뀌었는지(5 -> 10) 눈으로 확인해.
# ^^ 여기까지 치고 실행

# 글자 열의 공백은 strip() 으로 먼저 떼고, 남은 빈 글자("")를 빈 칸으로 바꿔. 순서가 중요해.
text = pd.Series(["1호기", " ", "", "2호기 "])
print("strip 전 isna:", text.isna().tolist())
text = text.str.strip().replace("", pd.NA)
print("strip 후      :", text.tolist())
print("strip 후 isna:", text.isna().tolist())
print()
# 정수 열에 빈 칸이 끼면 float 가 돼서 1 이 1.0 으로 보여. 빈 칸을 담는 정수형은 "Int64" (대문자 I).
print(pd.Series([1, None, 3]).tolist(), "/", pd.Series([1, None, 3], dtype="Int64").tolist())
# [실제 화면]
#    strip 전 isna: [False, False, False, False]
#    strip 후      : ['1호기', nan, nan, '2호기']
#    strip 후 isna: [False, True, True, False]
#
#    [1.0, nan, 3.0] / [1, <NA>, 3]
# [읽는 법] 공백 " " 와 "" 는 isna 가 못 잡아. strip -> replace 두 단계를 거쳐야 빈 칸이 돼.
#   10.0 처럼 정수 열이 소수로 보이면 '빈 칸이 끼어 있구나' 하고 의심해.
# ^^ 여기까지 치고 실행


# =====================================================================
# 5. 분모를 바꾸면 비율이 완전히 달라진다
# =====================================================================
# 같은 475개도 무엇으로 나누느냐에 따라 비율이 네 개야. 넷 다 맞아. 묻는 게 다를 뿐.
# 그래서 비율에는 꼭 분모를 같이 적어. 분모는 손으로 쓰지 말고 len()·shape 로.
FEATURES = [c for c in df.columns if c not in META]   # 입력 19열 (22 - META 3)
total = int(df.isna().sum().sum())
row_any = int(df.isna().any(axis=1).sum())
gam = int(df["감압시간"].isna().sum())
print(f"감압시간 열이 얼마나 비었나   {gam} / {len(df)} = {gam / len(df) * 100:.1f}%")
print(f"표 전체 칸이 얼마나 비었나    {total} / {df.size} = {total / df.size * 100:.2f}%")
print(f"입력 19열의 칸이 얼마나 비었나 {total} / {len(df) * len(FEATURES)} = {total / (len(df) * len(FEATURES)) * 100:.1f}%")
print(f"빈 칸이 하나라도 있는 줄       {row_any} / {len(df)} = {row_any / len(df) * 100:.1f}%")
# [실제 화면]
#    감압시간 열이 얼마나 비었나   109 / 250 = 43.6%
#    표 전체 칸이 얼마나 비었나    475 / 5500 = 8.64%
#    입력 19열의 칸이 얼마나 비었나 475 / 4750 = 10.0%
#    빈 칸이 하나라도 있는 줄       174 / 250 = 69.6%
# [읽는 법] 43.6% 와 8.64% 는 같은 데이터야. "결측률 8.64%" 만 적으면 깨끗해 보이고,
#   "줄의 69.6%" 라고 하면 심각해 보여. 분모가 같이 있어야 읽는 사람이 판단할 수 있어.
# ^^ 여기까지 치고 실행


# =====================================================================
# 6. axis - 열별이냐 줄별이냐
# =====================================================================
# axis 는 '눌러서 없애는 방향' 으로 읽어.
#   axis=0(기본): 줄을 눌러 없애서 열마다 하나 -> "어느 센서를 믿을 수 있나"
#   axis=1      : 열을 눌러 없애서 줄마다 하나 -> "이 사출 기록을 쓸 수 있나"
per_row = df.isna().sum(axis=1)   # 줄마다 빈 칸 개수 (250개)
print("열 방향 합계:", int(df.isna().sum().sum()), " 행 방향 합계:", int(per_row.sum()))
print("빈 칸이 하나라도 있는 줄:", int(df.isna().any(axis=1).sum()))
print("전부 빈 줄              :", int(df.isna().all(axis=1).sum()))
print("줄마다 빈 칸 개수 분포:", per_row.value_counts().sort_index().to_dict())
assert int(per_row.sum()) == int(df.isna().sum().sum())   # 다르면 여기서 멈춰. 통과하면 조용해
# [실제 화면]
#    열 방향 합계: 475  행 방향 합계: 475
#    빈 칸이 하나라도 있는 줄: 174
#    전부 빈 줄              : 0
#    줄마다 빈 칸 개수 분포: {0: 76, 1: 45, 2: 41, 3: 49, 4: 12, 5: 13, 6: 11, 7: 2, 8: 1}
# [읽는 법] 행 방향 475 = 열 방향 475. 이게 다르면 어딘가 잘못 센 거야(assert 가 지켜 줘).
#   any 는 '하나라도', all 은 '전부'. 전부 빈 줄은 0줄이야.
# ^^ 여기까지 치고 실행

# 개수가 같다고 같은 줄이 빈 건 아니야. & (둘 다) / | (하나라도) / ^ (한쪽만) 로 위치를 세어 봐야 알아.
a, b = df["최대사출압"].isna(), df["전환압력"].isna()
print("최대사출압", int(a.sum()), "/ 전환압력", int(b.sum()))
print("  둘 다 빈 줄   (&):", int((a & b).sum()))
print("  하나라도 빈 줄 (|):", int((a | b).sum()))
print("  한쪽만 빈 줄   (^):", int((a ^ b).sum()))
c, d = df["최대사출속도"].isna(), df["감압시간"].isna()
print("최대사출속도", int(c.sum()), "/ 감압시간", int(d.sum()), "-> 한쪽만 빈 줄:", int((c ^ d).sum()), " 위치까지 같나:", c.equals(d))
# a and b   <- 이러면 ValueError: The truth value of a Series is ambiguous. Use a.empty, a.item(), a.any() or a.all().
#              판다스에서는 and/or 대신 & / | 를 써.
# [실제 화면]
#    최대사출압 60 / 전환압력 68
#      둘 다 빈 줄   (&): 13
#      하나라도 빈 줄 (|): 115
#      한쪽만 빈 줄   (^): 102
#    최대사출속도 109 / 감압시간 109 -> 한쪽만 빈 줄: 0  위치까지 같나: True
# [읽는 법] 60개와 68개인데 같이 빈 줄은 13줄뿐이야. 반대로 109개 둘은 완전히 같은 줄에서 비어.
#   그러니까 감압시간을 지우든 둘 다 지우든 남는 줄 수가 같아.
# ^^ 여기까지 치고 실행


# =====================================================================
# 7. 지우기 - dropna 의 손잡이 네 개
# =====================================================================
# 지우기(deletion) = 빈 칸 있는 줄이나 열을 통째로 빼는 것.
# 손잡이: axis(줄/열), how('any' 기본 / 'all'), thresh(유효값 최소 개수), subset(그 열만 보고 판단)
# thresh 는 '비어 있지 않은 칸이 최소 몇 개' 야. 빈 칸 개수가 아니야!
print("원본               :", df.shape)
print("dropna()           :", df.dropna().shape)
print("dropna(axis=1)     :", df.dropna(axis=1).shape)
print("dropna(how='all')  :", df.dropna(how="all").shape)
print("dropna(thresh=20)  :", df.dropna(thresh=20).shape)
print("dropna(subset=[TARGET]):", df.dropna(subset=[TARGET]).shape)
print("dropna(thresh=2)   :", df.dropna(thresh=2).shape, " <- thresh 를 빈 칸 수로 읽으면 이렇게 돼")
print("가장 빈 줄의 유효값 수:", int(df.notna().sum(axis=1).min()))
# [실제 화면]
#    원본               : (250, 22)
#    dropna()           : (76, 22)
#    dropna(axis=1)     : (250, 10)
#    dropna(how='all')  : (250, 22)
#    dropna(thresh=20)  : (162, 22)
#    dropna(subset=[TARGET]): (250, 22)
#    dropna(thresh=2)   : (250, 22)  <- thresh 를 빈 칸 수로 읽으면 이렇게 돼
#    가장 빈 줄의 유효값 수: 14
# [읽는 법] thresh=2 는 '유효값 2개 이상' 이라 하나도 안 지워져(가장 빈 줄도 유효값 14개).
#   how='all' 도 그대로야 - 전부 빈 줄이 없거든. subset=[TARGET] 은 정답 열이 빈 줄만 빼(여기선 0).
# ^^ 여기까지 치고 실행

# --- 자주 하는 실수: 결과를 안 받아 적기 ---
df.dropna()                        # <- 결과를 버렸어. 원본은 그대로야
print("dropna() 만 호출한 뒤 df:", df.shape)
rows = df.dropna()                 # 이렇게 변수에 받아야 해. fillna 도 똑같아
print("rows = df.dropna()     :", rows.shape)
print()
# 지우기의 대가 - 몇 줄이 아니라 '무엇을' 잃었나
gone = per_row > 0
lost_cells = int(gone.sum()) * df.shape[1]
lost_blank = int(df.loc[gone].isna().sum().sum())
print(f"지우는 줄 {int(gone.sum())} x {df.shape[1]}열 = {lost_cells}칸, 빈 칸 {lost_blank} + 멀쩡한 값 {lost_cells - lost_blank}")
print(f"불량 비율: 원본 {df[TARGET].mean() * 100:.1f}% ({len(df)}행) -> 지운 뒤 {rows[TARGET].mean() * 100:.1f}% ({len(rows)}행)")
# [실제 화면]
#    dropna() 만 호출한 뒤 df: (250, 22)
#    rows = df.dropna()     : (76, 22)
#
#    지우는 줄 174 x 22열 = 3828칸, 빈 칸 475 + 멀쩡한 값 3353
#    불량 비율: 원본 19.2% (250행) -> 지운 뒤 25.0% (76행)
# [읽는 법] 빈 칸 475개를 없애려고 멀쩡한 값 3353개를 같이 버렸어.
#   불량 비율도 19.2% -> 25.0%. 지워지는 줄이 무작위가 아니라서 표의 구성 자체가 바뀌었어.
# ^^ 여기까지 치고 실행

# 열을 지우는 쪽 - 결측률 기준으로 고르기. 기준은 40 이 아니라 0.40 (isna().mean() 은 0~1).
rate = df.isna().mean()
drop_cols = rate[rate.ge(0.40)].index.tolist()     # ge = >= (greater or equal)
print("40% 이상 빈 열:", drop_cols)
print("25% 이상 빈 열 수:", int(rate.ge(0.25).sum()))
slim = df.drop(columns=drop_cols)                   # 새 표를 돌려줘. 원본 df 는 그대로
print("열 뺀 표:", slim.shape, " 남은 빈 칸:", int(slim.isna().sum().sum()))
slim_rows = slim.dropna()
print(f"그다음 dropna: {slim_rows.shape}  불량 비율 {slim_rows[TARGET].mean() * 100:.1f}%")
# [실제 화면]
#    40% 이상 빈 열: ['최대사출속도', '감압시간']
#    25% 이상 빈 열 수: 3
#    열 뺀 표: (250, 20)  남은 빈 칸: 257
#    그다음 dropna: (110, 20)  불량 비율 21.8%
# [읽는 법] 109줄짜리 두 열을 빼고 줄을 지우면 76행이 아니라 110행이 남아. 실습 ② 의 0.40 쪽 정답이야.
# ^^ 여기까지 치고 실행


# =====================================================================
# 8. 채우기 - fillna, ffill, 그룹별
# =====================================================================
# 채우기(imputation, 대체) = 빈 칸을 어떤 값으로 메우는 것. 복원이 아니라 추정이야.
# 제일 먼저 할 일: 채우기 전에 mask(빈 칸 위치)부터 저장. 채운 뒤에는 어디가 비었는지 알 수 없어.
press = df["최대사출압"]
mask = press.isna()                       # 채우기 전에 위치 저장 (순서가 중요)
mean_fill = press.fillna(press.mean())    # 평균으로
med_fill = press.fillna(press.median())   # 중앙값으로 (극단값에 덜 흔들림)
print(f"평균 {press.mean():.2f}  중앙값 {press.median():.2f}")
print("빈 칸:", int(mask.sum()), "-> 평균대체", int(mean_fill.isna().sum()), "/ 중앙값대체", int(med_fill.isna().sum()))
print(f"표준편차: 원본 {press.std():.2f} -> 평균대체 {mean_fill.std():.2f} ({(1 - mean_fill.std() / press.std()) * 100:.1f}% 감소)")
print("관측값은 그대로?:", mean_fill.loc[~mask].equals(press.loc[~mask]))
print("채운 칸 수(mask 로):", int(mask.sum()), " / 채운 뒤 mask 를 만들면:", int(mean_fill.isna().sum()))
link = df.copy()                          # 원본 df 는 건드리지 않게 사본에서
for col in ("최대사출압", "전환압력"):
    link[col] = link[col].fillna(link[col].mean())
print(f"상관계수 최대사출압-전환압력: {df['최대사출압'].corr(df['전환압력']):.3f} -> 평균대체 후 {link['최대사출압'].corr(link['전환압력']):.3f}")
# [실제 화면]
#    평균 1241.67  중앙값 1238.40
#    빈 칸: 60 -> 평균대체 0 / 중앙값대체 0
#    표준편차: 원본 8.51 -> 평균대체 7.42 (12.9% 감소)
#    관측값은 그대로?: True
#    채운 칸 수(mask 로): 60  / 채운 뒤 mask 를 만들면: 0
#    상관계수 최대사출압-전환압력: -0.194 -> 평균대체 후 -0.165
# [읽는 법] 평균은 그대로인데 표준편차가 8.51 -> 7.42 로 12.9% 줄었어. 같은 값 60개가 한가운데 쌓여서
#   흩어짐이 실제보다 작아 보이는 거야. 관계(상관)도 -0.194 -> -0.165 로 흐려져.
#   채운 뒤에 mask 를 만들면 0 이 나와 - 어디를 채웠는지 영영 몰라. (자주 하는 실수)
# ^^ 여기까지 치고 실행

# 글자 열은 평균이 없으니 최빈값(가장 많이 나온 값). mode() 는 목록을 돌려줘서 .iloc[0] 으로 하나 꺼내.
grade = pd.Series(["L", "L", None, "M", "H", "L"], dtype="string")
print("mode():", grade.mode().tolist(), "->", grade.fillna(grade.mode().iloc[0]).tolist())
# 시간순 로그는 앞 값(ffill)이 제일 그럴듯해. limit 은 '연속 몇 칸까지' 채울지.
row = pd.Series([None, 73.0, None, None, 75.0])
print("ffill()       :", row.ffill().tolist())
print("ffill(limit=1):", row.ffill(limit=1).tolist())
print("bfill()       :", row.bfill().tolist(), " <- 미래 값을 당겨 옴. 예측에 쓰면 반칙")
# [실제 화면]
#    mode(): ['L'] -> ['L', 'L', 'L', 'M', 'H', 'L']
#    ffill()       : [nan, 73.0, 73.0, 73.0, 75.0]
#    ffill(limit=1): [nan, 73.0, 73.0, nan, 75.0]
#    bfill()       : [73.0, 73.0, 75.0, 75.0, 75.0]  <- 미래 값을 당겨 옴. 예측에 쓰면 반칙
# [읽는 법] limit=1 이면 두 번째 빈 칸은 그대로 nan. 맨 앞 빈 칸은 앞 값이 없어서 ffill 로도 못 채워.
# ^^ 여기까지 치고 실행

# ffill 은 설비가 섞이지 않게 groupby 안에서 해. 그냥 하면 B 설비 칸에 A 설비 값이 들어가.
pair = pd.DataFrame({"설비": ["A", "A", "B", "B"], "온도": [100.0, 101.0, None, 200.0]})
print("그냥 ffill   :", pair["온도"].ffill().tolist())
print("groupby ffill:", pair.groupby("설비")["온도"].ffill().tolist())
print()
# transform: 그룹 요약값을 줄마다 다시 붙여 줘. agg 는 그룹당 한 줄이라 원래 표에 못 붙여.
gmean = df.groupby("사출기")["스크루속도"].transform("mean")
print("agg 줄 수:", len(df.groupby("사출기")["스크루속도"].agg("mean")), " transform 줄 수:", len(gmean))
work = df.copy()
hole = work["스크루속도"].isna()
work["스크루속도"] = work["스크루속도"].fillna(gmean)   # 빈 칸 자리에만 그 설비 평균이 들어가
print(work.loc[hole, ["사출기", "스크루속도"]].round(2).to_string())
print("표 전체 빈 칸:", int(work.isna().sum().sum()), " (원본 df 는", int(df.isna().sum().sum()), "그대로)")
# [실제 화면]
#    그냥 ffill   : [100.0, 101.0, 101.0, 200.0]
#    groupby ffill: [100.0, 101.0, nan, 200.0]
#
#    agg 줄 수: 3  transform 줄 수: 250
#       사출기  스크루속도
#    0  1호기  38.86
#    표 전체 빈 칸: 474  (원본 df 는 475 그대로)
# [읽는 법] 그냥 ffill 은 B 의 첫 칸에 A 의 101.0 을 넣었어. groupby 쪽은 '모름(nan)' 으로 남겨. 그게 더 정직해.
#   transform 은 250줄로 맞춰 주니까 fillna 에 바로 넣을 수 있어.
# ^^ 여기까지 치고 실행

# 실전: 로그 표의 배럴온도를 "같은 설비 · 연속 1칸 · 실제로 2분 이내" 일 때만 앞 값으로 채우기.
known = log_clean.loc[log_clean["사출기"].notna()].copy()     # 설비를 모르는 줄은 따로 둔다
known = known.sort_values(["사출기", "측정시각"], kind="stable")
cand = known.groupby("사출기")["배럴온도"].ffill(limit=1)                # 후보값 (아직 안 넣음)
seen_at = known["측정시각"].where(known["배럴온도"].notna())             # where: 조건 False 자리는 비움
gap = known["측정시각"] - seen_at.groupby(known["사출기"]).ffill()        # 직전에 온도를 본 뒤 지난 시간
can_fill = known["배럴온도"].isna() & cand.notna() & gap.le(pd.Timedelta("2min"))   # le = <=
known.loc[can_fill, "배럴온도"] = cand.loc[can_fill]
known["배럴온도_대체여부"] = can_fill                                     # 어디를 채웠는지 열로 남김
print(known.loc[can_fill, ["측정시각", "사출기", "배럴온도"]].to_string())
print("Timedelta 예:", pd.Timedelta("2min"), " / 남은 배럴온도 빈 칸:", int(known["배럴온도"].isna().sum()))
# [실제 화면]
#                      측정시각  사출기   배럴온도
#    2  2024-05-07 08:02:00  1호기  201.5
#    8  2024-05-07 08:08:00  2호기  200.2
#    12 2024-05-07 08:12:00  A호기  204.0
#    Timedelta 예: 0 days 00:02:00  / 남은 배럴온도 빈 칸: 0
# [읽는 법] pd.Timedelta("2min") 은 시각이 아니라 '2분' 이라는 길이야. 시각끼리 빼면 이 타입이 나와.
#   8:08 의 999(센티넬)는 직전 값 200.2 로 채워졌어. 대체여부 열이 있어서 나중에도 구별돼.
# ^^ 여기까지 치고 실행

# 마지막: 표 전체를 채울 때. 숫자 열을 고르고 META(정답·식별 열)는 꼭 빼.
base = df.copy()                                            # 고칠 거면 .copy()
nums = [c for c in base.select_dtypes("number").columns if c not in META]
print("select_dtypes 가 고른 숫자 열에 정답 열도 있나:", TARGET in base.select_dtypes("number").columns)
place = base[nums].isna()                                   # 대체 위치 (mask) 먼저
filled = base.copy()
filled[nums] = base[nums].fillna(base[nums].median())
print("채운 칸:", int(place.sum().sum()), " 남은 빈 칸:", int(filled.isna().sum().sum()))
print("정답 열 보존:", filled[TARGET].equals(base[TARGET]), " 원본 보존:", df.equals(pd.read_csv(PROC, encoding="utf-8-sig")))
filled.to_csv(os.path.join(OUT, "07_채운표.csv"), index=False, encoding="utf-8-sig")   # 엑셀에서 한글 안 깨짐
place.to_csv(os.path.join(OUT, "07_대체위치.csv"), index=False, encoding="utf-8-sig")
print("저장:", sorted(f for f in os.listdir(OUT) if f.startswith("07_")))
# [실제 화면]
#    select_dtypes 가 고른 숫자 열에 정답 열도 있나: True
#    채운 칸: 475  남은 빈 칸: 0
#    정답 열 보존: True  원본 보존: True
#    저장: ['07_대체위치.csv', '07_채운표.csv']
# [읽는 법] select_dtypes("number") 는 불량여부(0/1)까지 숫자라고 골라. 그래서 META 를 빼야 해.
#   불량여부를 중앙값으로 채우면 전부 0(정상)이 되고, 사출기를 최빈값으로 채우면 설비 기록이 가짜로 늘어.
#   목표는 "NaN 0개" 가 아니라, 채운 칸 수(475)와 위치(대체위치.csv)를 같이 남기는 거야.
# ^^ 여기까지 치고 실행


# =====================================================================
# 명령어 치트시트
# =====================================================================
#  df.isna()                       칸마다 비었나 True/False         빈 칸 세기의 시작
#  isnull()                        isna() 와 같은 함수              이름만 달라
#  df.notna() / ~s.isna()          비어 있지 않은가                 isna 의 반대
#  df.isna().sum()                 열마다 빈 칸 개수                가장 자주 씀
#  df.isna().sum(axis=1)           줄마다 빈 칸 개수                행 방향
#  df.isna().mean()                빈 칸 비율 (0~1)                 100 곱하면 %
#  df.isna().any(axis=1)           줄에 빈 칸이 하나라도 있나       all 은 전부일 때
#  pd.isna(값)                     값 하나가 빈 칸인가              NaN·None·pd.NA·NaT 다 잡아
#  s.mean(skipna=False)            빈 칸 안 건너뛰고 평균           nan 나오면 빈 칸 있음
#  s.count()                       값이 있는 칸 수                  len 과 비교해
#  df.info()                       Non-Null Count 확인              print 로 감싸지 마
#  pd.read_csv(.., na_values={열: [값]})  그 값을 빈 칸으로 읽기     꼭 사전으로
#  parse_dates=["열"]              그 열을 시간으로 읽기            시각끼리 뺄셈 가능
#  s.str.strip()                   글자 양쪽 공백 제거              replace 보다 먼저
#  s.replace("", pd.NA)            빈 글자를 빈 칸으로              strip 다음에
#  dtype="Int64"                   빈 칸 담을 수 있는 정수형        대문자 I
#  a & b / a | b / a ^ b           둘 다 / 하나라도 / 한쪽만        and·or 쓰면 에러
#  sort_values(kind="stable")      동률이면 원래 순서 유지          결과 순서 고정
#  df.dropna()                     빈 칸 있는 줄 삭제               결과를 받아 적어야 해
#  dropna(axis=1)                  빈 칸 있는 열 삭제               거친 손잡이
#  dropna(how="all")               전부 빈 줄만 삭제                기본은 any
#  dropna(thresh=N)                유효값 N개 이상만 남김           빈 칸 수 아님
#  dropna(subset=[열])             그 열만 보고 판단                정답 열 지킬 때
#  df.drop(columns=목록)           열 빼기                          새 표를 돌려줘
#  s.fillna(값)                    빈 칸 채우기                     결과를 받아 적어야 해
#  s.median() / s.mode()           중앙값 / 최빈값                  mode 는 목록이라 .iloc[0]
#  s.ffill(limit=1)                앞 값으로 채우기                 limit 은 칸 수
#  s.bfill()                       뒤 값으로 채우기                 예측에 쓰면 반칙
#  groupby(키)[열].transform("mean")  그룹 평균을 줄마다 붙임       agg 는 그룹당 한 줄
#  s.where(조건)                   조건이 False 인 자리 비우기
#  pd.Timedelta("2min")            2분이라는 시간 길이              시각이 아님
#  gap.le(...) / rate.ge(...)      <= / >=
#  select_dtypes("number")         숫자 열만 고르기                 정답 열도 걸려
#  df.copy()                       원본과 분리된 사본               고칠 거면 붙여
#  a.equals(b)                     두 표가 완전히 같나              원본 보존 검산
#  assert 조건                     거짓이면 멈춤                    통과하면 조용해
#  to_csv(.., encoding="utf-8-sig")  엑셀용 저장                    한글 안 깨짐

# =====================================================================
# 자주 하는 실수 (본문에서 직접 돌려 본 것 모음)
# =====================================================================
#  - == 로 빈 칸 찾기          -> 에러 없이 0줄. "빈 칸 없네" 착각 -> isna() 로        (2번)
#  - na_values=[0] 목록으로    -> 정상품 라벨 13건 사라짐 -> {"사출압력": [0]} 사전으로.
#                                열 이름 오타도 에러 안 남 -> 적용 후 빈 칸 합계 확인   (4번)
#  - df.dropna() 만 호출       -> 원본 그대로 -> rows = df.dropna() 처럼 받아. fillna 도 (7번)
#  - thresh 를 빈 칸 수로 읽기 -> thresh=2 는 하나도 안 지움 (가장 빈 줄도 유효값 14개) (7번)
#  - & 대신 and                -> ValueError: The truth value of a Series is ambiguous   (6번)
#  - 채운 다음 mask 만들기     -> 빈 칸이 이미 0개라 어디를 채웠는지 못 찾음            (8번)
#  - 정답·식별 열까지 채우기   -> 불량여부가 전부 0, 설비 기록이 가짜로 늘어 -> META 빼기 (8번)

# =====================================================================
# 연습문제 길잡이
# =====================================================================
#  실습 ① - 로그 표로 같은 요약표 만들기
#    묻는 것: 로그 표(16행)를 센티넬 규칙까지 적용해 읽고, 열별 결측 요약표(개수·비율·검토방향)를 만들어.
#    힌트 1: na_values=RULES 를 주고 읽은 뒤, 빈 칸 합계가 10 인지 먼저 확인. 5 가 나오면 RULES 를 빼먹은 거야.
#    힌트 2: 분모는 16 을 손으로 쓰지 말고 len() 으로. direction 함수(정답 열 -> 식별 열 -> 비율 순서로
#            검토방향을 정하는 함수, 실습코드 14번 섹션)는 그대로 다시 써.
#    맞으면: 4행, 사출기 1개(6.2%)에는 '식별·시간 정보 확인' 이 붙어.
#
#  실습 ② - 기준을 바꾸면 결과가 달라진다
#    묻는 것: 열을 뺄 결측률 기준을 40% 와 25% 두 가지로 해 보고, 빠지는 열·표 크기·남은 빈 칸·
#            dropna 후 행 수와 불량 비율을 나란히 출력해.
#    힌트 1: isna().mean() 은 0~1 비율이야. 기준을 40 이 아니라 0.40 으로.
#    힌트 2: for q in (0.40, 0.25): 로 돌리면 코드를 복사 안 해도 돼. 원본 df 는 바꾸지 마.
#    확인: 0.40 쪽 숫자는 이 파일 7번 마지막 블록과 같아야 해(2열 빠짐, 남은 빈 칸 257, 110행 21.8%).
#          0.25 쪽은 빠지는 열이 하나 늘고 dropna 후 행이 110 보다 많아져.
#
# 이 단원 문제: 실습\데이터분석_문제\문제\07_결측치_문제.py

# =====================================================================
# 한 줄 정리
# =====================================================================
#  - 빈 칸은 isna() 로 세고, 평균 옆엔 개수를, 비율 옆엔 분모를 같이 적어.
#  - 0·999·공백은 빈 칸이 아니야. 센티넬은 na_values 에 열별 사전으로 알려 줘.
#  - 목표는 "NaN 0개" 가 아니라, 지운 줄 수와 채운 칸 수를 둘 다 기록하는 거야.
