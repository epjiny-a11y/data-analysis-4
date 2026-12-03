# =====================================================================
#  05. Pandas - 고르기·정렬·합치기  (교재 13단원)
# =====================================================================
#  한 줄 요약: 원하는 줄만 고르고(loc·iloc·조건), 줄을 세우고(sort_values),
#    다른 표를 옆에 붙이는(merge·concat) 단원이야.
#  왜 배워?: 다이캐스팅 설비 로그(샷마다 한 줄, 200줄)에서 "불량인 줄만", "형체력 큰 순" 을
#    자주 봐. 그리고 정격형체력(설계값)은 로그가 아니라 설비 대장(설비마다 한 줄, 5줄)에 있어서,
#    두 표를 붙여야 "정격의 몇 %" 를 계산할 수 있어. 06~10단원은 여기 도구를 설명 없이 그냥 써.
#  기억할 문장 셋
#    1. "이름으로 고를 때는 loc, 번호로 고를 때는 iloc."
#    2. "조건 두 개는 & 로 엮고, 각 조건은 괄호로 감싼다."
#    3. "합친 다음에는 줄 수를 센다."
#  보는 법: 위에서부터 읽으면서 py 05_Pandas_고르기_정렬_합치기.py 로 돌려 봐.
#    섹션마다 [실제 화면] 이랑 비교하고 [읽는 법] 을 읽어.
#  이 파일에서 할 것
#    0) 표 셋 열기                         1) loc - 이름표로 고르기
#    2) iloc - 번호로 고르기               3) 같은 0:5 인데 줄 수가 달라 (함정 ①)
#    4) 거르면 이름표가 따라와 (함정 ②)    5) 조건으로 줄 고르기 + 빈 칸 주의
#    6) 조건 두 개 엮기 & | ~ (함정 ③)     7) sort_values (함정 ④)
#    8) merge - 키로 옆에 붙이기 (함정 ⑤~⑧) 9) concat - 이어 붙이기
#    끝) 치트시트 / 연습문제 길잡이 / 한 줄 정리
#  데이터: 다이캐스팅 설비
#    13_diecasting_shot.csv    200행 8열, 빈 칸 70개 (로그 shot)
#    13_diecasting_master.csv  5행 5열 (설비 대장 master)
#    13_diecasting_small.csv   30행 8열, 빈 칸 0개 (눈으로 보는 표 small)
# =====================================================================

import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))   # 이 파일이 있는 폴더
DATA = os.path.join(HERE, "..", "..", "data")         # 저장소 맨 위의 data 폴더
os.chdir(DATA)   # 이제 pd.read_csv("17_열처리.csv") 처럼 파일 이름만 써도 돼


# =====================================================================
# 0. 쓸 표 셋 열기
# =====================================================================
# 04단원 습관대로 읽자마자 shape 와 빈 칸부터.
shot = pd.read_csv("13_diecasting_shot.csv", encoding="utf-8-sig")
master = pd.read_csv("13_diecasting_master.csv", encoding="utf-8-sig")
small = pd.read_csv("13_diecasting_small.csv", encoding="utf-8-sig")
print("로그 shot   :", shot.shape, "/ 빈 칸", int(shot.isna().sum().sum()))
print("대장 master :", master.shape, "/ 빈 칸", int(master.isna().sum().sum()))
print("작은 표 small:", small.shape, "/ 빈 칸", int(small.isna().sum().sum()))
print(list(small.columns))
print(master.to_string(index=False))     # index=False = 이름표 빼고 찍기
# [실제 화면]
#    로그 shot   : (200, 8) / 빈 칸 70
#    대장 master : (5, 5) / 빈 칸 0
#    작은 표 small: (30, 8) / 빈 칸 0
#    ['샷', '설비ID', '실린더압력', '주조압력', '사이클타임', '비스킷두께', '형체력', '품질등급']
#        설비ID 라인  도입연도  정격형체력 담당반
#    DIE-A-01  A  2018    280  1반
#    DIE-A-02  A  2019    280  1반
#    DIE-B-01  B  2020    320  2반
#    DIE-B-02  B  2021    320  2반
#    DIE-D-01  D  2024    350  3반
# [읽는 법] 대장은 다섯 줄이라 통째로 봐. 열 번호는 샷=0, 설비ID=1, 실린더압력=2 ... 순서야.


# =====================================================================
# 1. loc - 이름표로 고르기
# =====================================================================
# 인덱스(행 이름표)와 열 이름으로 골라. 모양은 loc[줄, 열].
# 하나를 주면 Series, 목록이나 구간을 주면 DataFrame. 구간은 끝을 "포함" 해.
# at 은 칸 하나만 꺼내는 전용 도구(loc 보다 빠름).
print(small.loc[[0, 2, 4]].shape)                               # 줄 목록
print(small.loc[0:2, ["설비ID", "형체력", "품질등급"]])           # 줄 구간 + 열 목록
print(small.loc[0:2, "설비ID":"주조압력"].shape)                  # 열도 구간으로
print(small.at[0, "형체력"])
print(small.loc[:, "형체력"].shape)                               # 콜론 하나 = 줄 전부
# [실제 화면]
#    (3, 8)
#           설비ID    형체력 품질등급
#    0  DIE-B-02  258.0   양품
#    1  DIE-C-01  257.0   양품
#    2  DIE-A-02  253.0   주의
#    (3, 3)
#    258.0
#    (30,)
# [읽는 법] loc[0:2] 는 0,1,2 세 줄. "설비ID":"주조압력" 도 끝 열(주조압력)까지 포함해서 3열.


# =====================================================================
# 2. iloc - 번호(위치)로 고르기
# =====================================================================
# "위에서 몇 번째" 로 골라. 이름표는 안 봐. 파이썬 목록처럼 끝은 빠지고, 음수도 돼(-1 = 마지막).
# iat 은 번호로 칸 하나.
print(small.iloc[-1]["샷"])                 # 마지막 줄
print(small.iloc[0:2, 1:4])                 # 1·2·3번 열, 4번은 빠짐
print(small.iloc[25:]["샷"].tolist())
print(small.iat[0, 6])                      # 0번 줄, 6번 열(형체력)
# [실제 화면]
#    30
#           설비ID  실린더압력    주조압력
#    0  DIE-B-02  214.0  1037.0
#    1  DIE-C-01  217.0  1052.0
#    [26, 27, 28, 29, 30]
#    258.0
# [읽는 법] 1:4 는 1,2,3 번 열(설비ID·실린더압력·주조압력). at[0,"형체력"] 과 iat[0,6] 은 같은 칸.


# =====================================================================
# 3. 같은 0:5 인데 줄 수가 달라  (함정 ①)
# =====================================================================
# loc 은 끝을 포함, iloc 은 끝을 빼. 오류 없이 딱 한 줄만 달라서 알아채기 어려워.
# 비유: "12쪽부터 15쪽까지"(loc, 15쪽도 풂) vs "15쪽 앞까지"(iloc).
print("loc[0:5]  :", len(small.loc[0:5]), "줄")
print("iloc[0:5] :", len(small.iloc[0:5]), "줄")
# [실제 화면]
#    loc[0:5]  : 6 줄
#    iloc[0:5] : 5 줄
# [읽는 법] 고른 뒤엔 len() 으로 줄 수를 찍어 확인해. 구간은 iloc 으로 쓰는 게 덜 헷갈려.


# =====================================================================
# 4. 거르면 이름표가 따라와 - reset_index / set_index  (함정 ②)
# =====================================================================
# 줄을 골라내도 원래 이름표를 그대로 달고 와. 그래서 거른 표의 "첫 줄" 은 iloc[0].
# 0,1,2... 로 다시 매기려면 reset_index(drop=True), 어떤 열을 이름표로 올리려면 set_index.
bad = small[small["품질등급"] == "불량"]
print("bad 이름표:", bad.index.tolist())
print("첫 줄 샷 (iloc[0]):", bad.iloc[0]["샷"])
print("0 이 이름표에 있나:", 0 in bad.index)
print("reset 뒤:", bad.reset_index(drop=True).index.tolist())
print("drop 빼면 생기는 열:", list(bad.reset_index().columns[:2]))
byid = small.set_index("설비ID")
print("set_index 뒤:", byid.shape, "/ DIE-A-01 줄:", byid.loc["DIE-A-01"].shape)
# [실제 화면]
#    bad 이름표: [4, 9, 14, 19, 24, 29]
#    첫 줄 샷 (iloc[0]): 5
#    0 이 이름표에 있나: False
#    reset 뒤: [0, 1, 2, 3, 4, 5]
#    drop 빼면 생기는 열: ['index', '샷']
#    set_index 뒤: (30, 7) / DIE-A-01 줄: (5, 7)
# bad.loc[0]   <- 이러면 에러
#    -> KeyError: 0
# [읽는 법] 이름표 0 이 없으니 loc[0] 은 KeyError. 있더라도 엉뚱한 줄일 수 있어. 첫 줄은 iloc[0].
#   reset_index() 에 drop=True 를 빼면 옛 이름표가 'index' 열로 남아.
#   set_index 는 열 수가 하나 줄고(8 -> 7), 같은 이름표가 여러 줄이면 loc 이 표를 돌려줘.


# =====================================================================
# 5. 조건으로 줄 고르기 - 불리언 Series(참·거짓 목록)
# =====================================================================
# 조건을 걸면 줄마다 True/False 가 적힌 목록(마스크)이 생겨.
# 그걸 loc[마스크, 열] 에 넣으면 True 인 줄만 남아. ~ 는 참·거짓을 뒤집어.
mask = shot["형체력"] > 300
print(mask.value_counts().to_dict())
print("300 초과 평균: %.2f" % shot.loc[mask, "형체력"].mean())
print("~mask shape:", shot.loc[~mask].shape)
# [실제 화면]
#    {False: 120, True: 80}
#    300 초과 평균: 367.57
#    ~mask shape: (120, 8)

# 5-1. 빈 칸 주의 - 빈 칸은 어떤 비교에서도 False
over = int((shot["형체력"] > 300).sum())
under = int((shot["형체력"] <= 300).sum())
blank = int(shot["형체력"].isna().sum())
print("> 300:", over, "/ <= 300:", under, "/ 합:", over + under, "/ 빈 칸:", blank)
print("~mask 쪽:", int((~mask).sum()), "/ 합:", over + int((~mask).sum()))
print("값 있는 줄만:", int(shot["형체력"].notna().sum()))
# [실제 화면]
#    > 300: 80 / <= 300: 106 / 합: 186 / 빈 칸: 14
#    ~mask 쪽: 120 / 합: 200
#    값 있는 줄만: 186
# [읽는 법] 80 + 106 = 186. 빈 칸 14줄이 > 에도 <= 에도 안 들어가서 200 이 안 돼.
#   반대로 ~mask 는 빈 칸을 반대쪽에 넣어서 80 + 120 = 200. notna() 는 isna() 의 반대.

# 5-2. 거른 결과는 새 표 - 새 열을 넣을 땐 .copy()
strong = shot.loc[mask].copy()          # copy 를 붙여야 "따로 쓰는 복사본" 이 돼
strong["300대비"] = strong["형체력"] / 300   # 기준 300 의 몇 배인지
print(strong[["샷", "형체력", "300대비"]].head(3).round(3).to_string())
# [실제 화면]
#           샷    형체력  300대비
#    108  109  363.0  1.210
#    109  110  352.0  1.173
#    110  111  361.0  1.203


# =====================================================================
# 6. 조건 두 개 엮기 - & | ~  (함정 ③)
# =====================================================================
# & = 둘 다, | = 하나라도(Shift + 역슬래시), ~ = 반대. 조건마다 괄호를 꼭 씌워.
# 이 단원 함정 중 유일하게 오류가 확실히 나는 곳이야.
both = (shot["형체력"] > 350) & (shot["사이클타임"] > 30)
either = (shot["형체력"] > 350) | (shot["사이클타임"] > 30)
print("둘 다:", int(both.sum()), "/ 하나라도:", int(either.sum()))
# [실제 화면]
#    둘 다: 77 / 하나라도: 84
# shot[(shot["형체력"] > 350) and (shot["사이클타임"] > 30)]   <- 이러면 에러
#    -> ValueError: The truth value of a Series is ambiguous. Use a.empty, a.item(), a.any() or a.all().
# shot[shot["형체력"] > 350 & shot["사이클타임"] > 30]   <- 이러면 에러
#    -> TypeError: Cannot perform 'rand_' with a dtyped [float64] array and scalar of type [bool]
# [읽는 법] and 는 "Series 전체가 참이냐" 를 물어서 ValueError. 괄호를 빼면 & 가 먼저 계산돼서
#   350 & shot["사이클타임"] 을 하려다 TypeError. 정답은 (조건) & (조건).

# 6-1. 짧게 쓰는 도구들
print("between(20, 21)       :", int(shot["사이클타임"].between(20, 21).sum()))
print("  inclusive='neither' :", int(shot["사이클타임"].between(20, 21, inclusive="neither").sum()))
print("isin(['불량','주의'])  :", int(shot["품질등급"].isin(["불량", "주의"]).sum()))
print("str.startswith('DIE-A'):", int(shot["설비ID"].str.startswith("DIE-A").sum()))
print("str.contains('-B-')   :", int(shot["설비ID"].str.contains("-B-").sum()))
print("str.split('-') 첫 줄  :", shot["설비ID"].str.split("-").iloc[0])
print("str.replace           :", shot["설비ID"].str.replace("DIE-", "D", regex=False).iloc[0])
# [실제 화면]
#    between(20, 21)       : 70
#      inclusive='neither' : 64
#    isin(['불량','주의'])  : 38
#    str.startswith('DIE-A'): 111
#    str.contains('-B-')   : 74
#    str.split('-') 첫 줄  : ['DIE', 'A', '01']
#    str.replace           : DA-01
# [읽는 법] between 은 20 이상 21 이하(양끝 포함). inclusive="neither" 면 양끝을 빼.
#   isin 은 "목록 안에 있나", str. 뒤에 붙는 건 글자 열 전용. regex=False 는 "글자 그대로 바꿔".

# 6-2. query - 조건을 글자로. 따옴표 안에서는 and·or 가 맞아
print(shot.query("형체력 > 350 and 사이클타임 > 30").shape)
limit = 350
print(shot.query("형체력 > @limit").shape)                     # 밖의 변수는 @ 를 붙여
spaced = shot.rename(columns={"형체력": "형체 력"})              # 열 이름 바꾸기 (새 표를 돌려줌)
print(spaced.query("`형체 력` > 350").shape)                    # 공백 있는 열 이름은 백틱
print(shot.query("품질등급 in ['불량', '주의']").shape)
# [실제 화면]
#    (77, 8)
#    (77, 8)
#    (77, 8)
#    (38, 8)
# shot.query("형체력 > limit")   <- 이러면 에러
#    -> UndefinedVariableError: name 'limit' is not defined
# [읽는 법] query 안에서 밖의 변수를 쓰려면 @ 를 꼭 붙여. 빼면 열 이름으로 찾다가 에러.


# =====================================================================
# 7. sort_values - 줄 세우기  (함정 ④)
# =====================================================================
# 한 열 기준으로 줄을 통째로 세워. 새 표를 돌려주니까 변수에 담아. ascending=False 면 큰 순.
rank = shot.sort_values("형체력", ascending=False)
print(rank[["샷", "형체력"]].head(3).to_string())
two = shot.sort_values(["품질등급", "형체력"], ascending=[True, False])
print(two[["샷", "품질등급", "형체력"]].head(3).to_string())
top5 = shot.nlargest(5, "형체력")          # 정렬 + head 를 한 줄로, 빈 칸은 알아서 빼
print(top5["샷"].tolist(), shot.nsmallest(3, "형체력")["형체력"].tolist())
# [실제 화면]
#           샷    형체력
#    171  172  384.0
#    169  170  382.0
#    166  167  382.0
#           샷 품질등급    형체력
#    195  196   불량  381.0
#    198  199   불량  372.0
#    193  194   불량  370.0
#    [172, 163, 167, 169, 170] [222.0, 237.0, 247.0]
# [읽는 법] 1등은 샷 172, 384.0. 2단계 정렬은 앞(품질등급)이 1차 기준, 같으면 형체력 큰 순.

# 7-1. 조용한 함정 (1) - 빈 칸은 맨 뒤로 간다
up = shot.sort_values("형체력")
print("작은 순 tail(3):", up["형체력"].tail(3).tolist())
print("진짜 최댓값   :", shot["형체력"].max())
print("na_position='first' head(2):", shot.sort_values("형체력", na_position="first")["형체력"].head(2).tolist())
print("빈 칸 줄 빼고 정렬:", shot.dropna(subset=["형체력"]).sort_values("형체력")["형체력"].tail(1).tolist())
# [실제 화면]
#    작은 순 tail(3): [nan, nan, nan]
#    진짜 최댓값   : 384.0
#    na_position='first' head(2): [nan, nan]
#    빈 칸 줄 빼고 정렬: [384.0]
# [읽는 법] 작은 순 정렬의 tail() 은 최댓값이 아니라 nan. 최댓값은 max() 나 nlargest() 로 물어.
#   dropna(subset=["열"]) 는 그 열이 빈 줄만 빼 (07단원에서 자세히).

# 7-2. 조용한 함정 (2) - 같은 값끼리 순서는 보장이 없어 -> kind="stable"
st = shot.sort_values("품질등급", kind="stable")
print(st.loc[st["품질등급"] == "불량", "샷"].head(5).tolist())
print("샷 순서가 유지됐나:", st.loc[st["품질등급"] == "불량", "샷"].is_monotonic_increasing)
# [실제 화면]
#    [181, 182, 183, 184, 185]
#    샷 순서가 유지됐나: True
# [읽는 법] stable 이면 같은 등급 안에서 원래 순서(샷 번호 순)가 그대로야. 결과를 남길 정렬엔 꼭 붙여.

# 7-3. 열 하나 정렬 / 이름표 순으로 되돌리기 / 동점 처리
print(shot["형체력"].sort_values(ascending=False).head(3).tolist())   # Series 는 열 이름 안 줘
back = rank.sort_index()
print("sort_index 뒤 이름표 앞 3개:", back.index[:3].tolist(), "/ 원래와 같나:", back.equals(shot))
print("keep='first':", len(shot.nlargest(3, "형체력", keep="first")),
      "/ keep='all':", len(shot.nlargest(3, "형체력", keep="all")))
# [실제 화면]
#    [384.0, 382.0, 382.0]
#    sort_index 뒤 이름표 앞 3개: [0, 1, 2] / 원래와 같나: True
#    keep='first': 3 / keep='all': 6
# [읽는 법] keep="all" 은 동점을 다 데려와서 n개보다 많아질 수 있어. "last" 는 동점 중 뒤엣것.


# =====================================================================
# 8. merge - 키로 두 표 옆으로 붙이기  (함정 ⑤~⑧)
# =====================================================================
# 키(짝을 맞추는 기준 열, 여기선 설비ID)로 대장 값을 로그 줄마다 찾아와 붙여.
# 엑셀 VLOOKUP 을 한 줄로 하는 거야. how 에 따라 줄 수가 달라져.
print("로그에만:", sorted(set(shot["설비ID"]) - set(master["설비ID"])),
      "/ 대장에만:", sorted(set(master["설비ID"]) - set(shot["설비ID"])))
for how in ["inner", "left", "right", "outer"]:
    print("how=%-6s" % how, pd.merge(shot, master, on="설비ID", how=how).shape)
print("how 안 적으면:", pd.merge(shot, master, on="설비ID").shape)
print("메서드 모양 :", shot.merge(master, on="설비ID", how="left").shape)
# [실제 화면]
#    로그에만: ['DIE-C-01'] / 대장에만: ['DIE-D-01']
#    how=inner  (185, 12)
#    how=left   (200, 12)
#    how=right  (186, 12)
#    how=outer  (201, 12)
#    how 안 적으면: (185, 12)
#    메서드 모양 : (200, 12)
# [읽는 법] inner(기본값) 185 = 양쪽에 다 있는 키만 / left 200 = 로그 줄 다 남김 /
#   right 186 = 대장 줄 다 남김 / outer 201 = 양쪽 다. how 를 안 적으면 inner 라서 15줄이 경고 없이 사라져.

# 8-1. indicator=True - 왜 줄 수가 이렇게 됐나
checked = pd.merge(shot, master, on="설비ID", how="outer", indicator=True)
print(checked["_merge"].value_counts().to_string())
# [실제 화면]
#    _merge
#    both          185
#    left_only      15
#    right_only      1
# [읽는 법] both 185 / left_only 15 (대장에 없는 설비의 샷) / right_only 1 (로그에 한 번도 안 나온 설비).

# 8-2. 함정: 정수 열이 실수로 바뀐다 (2024 -> 2024.0)
left = pd.merge(shot, master, on="설비ID", how="left")
print("대장 도입연도:", master["도입연도"].dtype, "-> left 뒤:", left["도입연도"].dtype)
print("left 뒤 값:", sorted(left["도입연도"].dropna().unique().tolist()))
print("Int64 로 되돌리면:", left["도입연도"].astype("Int64").dropna().unique().tolist(),
      left["도입연도"].astype("Int64").dtype)
# [실제 화면]
#    대장 도입연도: int64 -> left 뒤: float64
#    left 뒤 값: [2018.0, 2019.0, 2020.0, 2021.0]
#    Int64 로 되돌리면: [2018, 2020, 2021, 2019] Int64
# [읽는 법] left/outer 로 빈 칸이 생기면 정수 칸엔 빈 칸 자리가 없어서 소수(float64)로 올라가.
#   .astype("Int64") (대문자 I) 는 빈 칸이 있어도 정수로 둬.

# 8-3. 함정: 대장 키가 중복이면 줄이 곱해진다
dup = pd.concat([master, master.iloc[[0]].assign(담당반="4반")], ignore_index=True)
print("대장 줄 수:", len(dup), "/ 설비 종류:", dup["설비ID"].nunique(),
      "/ 중복:", int(dup["설비ID"].duplicated().sum()))
print("깨끗한 대장 inner:", pd.merge(shot, master, on="설비ID", how="inner").shape,
      "/ 중복 대장 inner:", pd.merge(shot, dup, on="설비ID", how="inner").shape)
print("merge 전 검사 len == nunique:", len(dup) == dup["설비ID"].nunique())
# [실제 화면]
#    대장 줄 수: 6 / 설비 종류: 5 / 중복: 1
#    깨끗한 대장 inner: (185, 12) / 중복 대장 inner: (248, 12)
#    merge 전 검사 len == nunique: False
# pd.merge(shot, dup, on="설비ID", how="inner", validate="many_to_one")   <- 이러면 에러
#    -> MergeError: Merge keys are not unique in right dataset; not a many-to-one merge
# [읽는 법] 185 줄이 248 줄로 불어나. 평균도 틀려져. merge 전에 len(대장) == nunique 를 보거나
#   validate="many_to_one" 을 걸어 두면 겹칠 때 MergeError 로 멈춰 줘. duplicated() 는 앞에 나온 값이면 True.

# 8-4. 키 이름이 다를 때 / 열 이름이 겹칠 때
renamed = master.rename(columns={"설비ID": "장비코드"})
wide = pd.merge(shot, renamed, left_on="설비ID", right_on="장비코드", how="left")
print("left_on/right_on:", wide.shape, "-> 장비코드 빼면", wide.drop(columns=["장비코드"]).shape)
spec = master.rename(columns={"정격형체력": "형체력"})
print("그냥:", [c for c in pd.merge(shot, spec, on="설비ID", how="left").columns if "형체력" in c])
named = pd.merge(shot, spec, on="설비ID", how="left", suffixes=("_측정", "_기준"))
print("suffixes:", [c for c in named.columns if "형체력" in c])
# [실제 화면]
#    left_on/right_on: (200, 13) -> 장비코드 빼면 (200, 12)
#    그냥: ['형체력_x', '형체력_y']
#    suffixes: ['형체력_측정', '형체력_기준']
# [읽는 법] left_on/right_on 은 키 열이 두 개 남으니 drop 으로 하나 빼. 기본 꼬리표 _x, _y 는
#   뜻이 없으니 suffixes 로 이름을 붙여.

# 8-5. 함정: 눈에 안 보이는 공백 하나
dirty = pd.DataFrame({"설비ID": ["DIE-A-01 ", "die-b-01"], "샷수": [12, 7]})   # 설명용으로 만든 표
print([repr(v) for v in dirty["설비ID"]])
r1 = pd.merge(dirty, master, on="설비ID", how="left", indicator=True)
print("그대로:", r1["_merge"].tolist())
dirty["설비ID"] = dirty["설비ID"].str.strip().str.upper()
r2 = pd.merge(dirty, master, on="설비ID", how="left", indicator=True)
print("strip+upper 뒤:", r2["_merge"].tolist(), r2["담당반"].tolist())
# [실제 화면]
#    ["'DIE-A-01 '", "'die-b-01'"]
#    그대로: ['left_only', 'left_only']
#    strip+upper 뒤: ['both', 'both'] ['1반', '2반']
# [읽는 법] 'DIE-A-01 ' 처럼 끝에 공백 하나만 있어도 조용히 안 붙어. repr() 로 보면 보이고,
#   merge 전에 .str.strip() (양끝 공백 떼기), .str.upper() (대문자로) 로 키를 정리해.


# =====================================================================
# 9. concat - 같은 모양 표 이어 붙이기
# =====================================================================
# merge 는 열(정보)을 더하고, concat 은 줄을 더해(1월 로그 + 2월 로그). 키는 안 봐.
part1 = small.iloc[:3]
part2 = small.iloc[-2:]
print("그냥:", pd.concat([part1, part2]).index.tolist())
print("ignore_index:", pd.concat([part1, part2], ignore_index=True).index.tolist())
short = small.iloc[:2].drop(columns=["형체력", "품질등급"])          # 열 빼기
mixed = pd.concat([small.iloc[:2], short], ignore_index=True)
print("열이 다르면:", mixed.shape, "/ 새 빈 칸:", int(mixed.isna().sum().sum()))
# [실제 화면]
#    그냥: [0, 1, 2, 28, 29]
#    ignore_index: [0, 1, 2, 3, 4]
#    열이 다르면: (4, 8) / 새 빈 칸: 4
# [읽는 법] 이름표 0부터 다시 매기려면 ignore_index=True. 열이 다르면 없는 칸이 조용히 빈 칸이 돼.

left_part = small.iloc[:3][["샷", "설비ID"]]
right_part = small.iloc[:3][["형체력", "품질등급"]]
print(pd.concat([left_part, right_part], axis=1).to_string())
right_bad = small.iloc[-3:][["형체력"]]
print("이름표 어긋나면:", pd.concat([left_part, right_bad], axis=1).shape)
# [실제 화면]
#       샷      설비ID    형체력 품질등급
#    0  1  DIE-B-02  258.0   양품
#    1  2  DIE-C-01  257.0   양품
#    2  3  DIE-A-02  253.0   주의
#    이름표 어긋나면: (6, 3)
# [읽는 법] axis=1 은 좌우로 붙이는데, 이름표끼리 짝을 맞춰. 0~2 와 27~29 는 짝이 없어서 6줄이 돼.

# 9-1. join - 이름표로 붙이는 merge (기본 how 는 left)
joined = small.iloc[:4].join(master.set_index("설비ID"), on="설비ID")
print(joined[["샷", "설비ID", "라인", "담당반"]].to_string(index=False))
print("merge 와 같나:", joined.equals(pd.merge(small.iloc[:4], master, on="설비ID", how="left")))
# [실제 화면]
#     샷     설비ID  라인 담당반
#     1 DIE-B-02   B  2반
#     2 DIE-C-01 NaN NaN
#     3 DIE-A-02   A  1반
#     4 DIE-B-01   B  2반
#    merge 와 같나: True
# [읽는 법] concat 뒤에는 열 수와 빈 칸 수를, merge 뒤에는 줄 수를 세.

# 9-2. 빈 칸까지 세기 - value_counts(dropna=False)
print(left["담당반"].value_counts().sum(), "/", left["담당반"].value_counts(dropna=False).sum())
print(left["담당반"].value_counts(dropna=False).to_string())
# [실제 화면]
#    185 / 200
#    담당반
#    1반     111
#    2반      74
#    NaN     15
# [읽는 법] 그냥 세면 빈 칸(대장에 없는 설비 15줄)이 빠져서 185. dropna=False 면 합이 전체 200 과 맞아.


# =====================================================================
# 자주 하는 실수 - 정리
# =====================================================================
# - loc 과 iloc 구간을 같은 걸로 착각 -> loc[0:5] 6줄, iloc[0:5] 5줄 (3번). 고른 뒤 len().
# - 조건에 and 쓰거나 괄호 빼기 -> ValueError / TypeError (6번). (조건) & (조건).
#   단, query 따옴표 안에서는 and 가 맞아.
# - 거른 표에서 loc[0] 으로 첫 줄 -> KeyError 또는 엉뚱한 줄 (4번). 첫 줄은 iloc[0].
# - how 안 적고 merge -> inner 라서 15줄이 경고 없이 사라져 200 -> 185 (8번).
#   how 를 항상 적고 indicator=True 로 left_only 를 세.
# - 대장 키가 중복인데 merge -> 185줄이 248줄 (8-3). len(대장) == nunique 확인, 또는 validate.
# - 그 밖에: left/outer 뒤 정수 열이 실수로(2024 -> 2024.0) -> astype("Int64").
#   키에 공백 하나('DIE-A-01 ')면 조용히 안 붙어 -> repr() 로 보고 .str.strip().


# =====================================================================
# 명령어 치트시트
# =====================================================================
#  df.loc[줄, 열]                          이름표로 고르기 (구간은 끝 포함)
#  df.iloc[줄, 열]                         번호로 고르기 (끝 빠짐, 음수 가능)
#  df.at[이름표, "열"] / df.iat[i, j]      칸 하나 (이름표 / 번호)
#  df.loc[:, "열"]                         줄 전부, 열 하나
#  df.reset_index(drop=True)               이름표 0부터 다시 (drop 빼면 'index' 열 생김)
#  df.set_index("열")                      그 열을 이름표로 (열 수 하나 줄어)
#  값 in df.index                          그 이름표가 있나
#  df["열"] > 300                          조건 -> 참·거짓 목록 (빈 칸은 False)
#  df.loc[마스크, 열]                      조건으로 줄 고르기 (기본 모양)
#  (조건) & (조건) / (조건) | (조건) / ~조건   둘 다 / 하나라도 / 반대 (괄호 필수)
#  .notna()                                값이 있나 (isna 의 반대)
#  .copy()                                 따로 쓰는 복사본 (거른 표에 새 열 넣을 때)
#  .between(a, b)                          a 이상 b 이하 (inclusive="neither" 면 끝 뺌)
#  .isin([...])                            목록 안에 있나
#  .str.startswith() / .str.contains()     ~로 시작 / ~를 포함
#  .str.split("-") / .str.replace(a, b, regex=False)   쪼개기 / 글자 그대로 바꾸기
#  .str.strip() / .str.upper()             양끝 공백 떼기 / 대문자로 (merge 전 키 정리)
#  df.query("조건")                        조건을 글자로 (안에선 and·or·in)
#    `열 이름` / @변수                     공백 있는 열 이름은 백틱 / 밖의 변수는 @
#  df.rename(columns={옛: 새})             열 이름 바꾸기 (새 표를 돌려줌)
#  df.sort_values("열", ascending=False)   큰 순 정렬 (변수에 담기)
#  sort_values([열1, 열2], ascending=[True, False])   2단계 정렬
#    na_position="first" / kind="stable"   빈 칸 맨 앞 / 같은 값은 원래 순서 유지
#  Series.sort_values()                    열 하나 정렬
#  df.sort_index()                         이름표 순으로
#  df.nlargest(n, "열") / nsmallest        큰 / 작은 n개 (빈 칸 알아서 뺌)
#    keep="first"/"last"/"all"             동점 처리 (all 이면 n개보다 많아질 수 있어)
#  .is_monotonic_increasing                계속 커지는 순서인가
#  df.dropna(subset=["열"])                그 열이 빈 줄 빼기
#  pd.merge(왼, 오, on="키", how=...) / 왼.merge(오, on=...)   키로 옆에 붙이기. how 항상 적기
#    indicator=True                        _merge 열로 출처 표시
#    validate="many_to_one"                키 중복 검사 (겹치면 MergeError)
#    left_on= / right_on=                  키 이름이 다를 때 (키 열 두 개 남음)
#    suffixes=("_측정", "_기준")           겹친 열 이름 꼬리표
#  df.drop(columns=[...])                  열 빼기
#  .duplicated()                           앞에 나온 값이면 True
#  .astype("Int64")                        빈 칸 있어도 정수로 (대문자 I)
#  pd.concat([표1, 표2])                   위아래로 쌓기 (열 다르면 빈 칸)
#    ignore_index=True / axis=1            이름표 새로 / 좌우로 (이름표로 짝)
#  df.join(오른표, on="키")                이름표로 붙이는 merge (기본 how 는 left)
#  .value_counts(dropna=False)             빈 칸까지 세기
#  df.to_string(index=False)               이름표 빼고 다 찍기


# =====================================================================
# 연습문제 길잡이
# =====================================================================
# 이 단원 문제: 실습\데이터분석_문제\문제\05_Pandas_고르기_정렬_합치기_문제.py
#
# 실습 ① 필요한 구간만 네 가지 방법으로 뽑기
#   small 에서 이름표 10~14, 열 3개를 loc 으로, 같은 사각형을 iloc 으로, 뒤에서 세 줄,
#   설비ID 를 이름표로 바꿔 DIE-C-01 평균, 마지막으로 첫 줄을 loc·iloc 두 길로.
#   - 힌트: 같은 5줄인데 loc 과 iloc 의 끝 숫자가 달라야 해 (3번). 열 번호는 small.columns 를 찍어 세어 봐.
#   - 힌트: ⑤번에서 loc 에 0 을 넣으면 KeyError. 고른 표의 첫 줄 이름표가 몇인지 봐 (4번).
#
# 실습 ② 조건과 정렬로 불량 점검표 만들기
#   불량이면서 비스킷두께 15 초과인 줄 -> 두께 큰 순 -> 다른 방법으로 검산 -> 두께가 빈 칸인 불량 줄 -> CSV 저장.
#   - 힌트: 같은 값 순서가 흔들리지 않게 하는 손잡이를 같이 줘 (7-2).
#   - 힌트: "15 초과" + "15 이하" 가 불량 전체와 안 맞으면 빈 칸을 떠올려 (5-1).
#     저장할 땐 04단원의 index=False 잊지 마.
#
# 실습 ③ 대장을 붙여 설비별 점검표 만들고 검산하기
#   로그에 대장을 붙이고(모든 샷 남기기), 짝 못 찾은 줄을 세고, 형체력이 정격을 넘는 줄을 골라
#   초과량 순으로, 담당반별로 세고, 검산 세 줄 뒤 저장.
#   - 힌트: "모든 샷을 남긴다" 에 맞는 how (8번 표). 조건 오른쪽에 숫자 대신 다른 열을 두면 돼.
#   - 힌트: 담당반 value_counts 합이 200 이 안 되면 정상. 빈 칸까지 세는 옵션이 있어 (9-2).


# =====================================================================
# 한 줄 정리
# =====================================================================
# - 이름표는 loc(끝 포함), 위치는 iloc(끝 빠짐). 거른 표의 첫 줄은 iloc[0].
# - 조건은 (조건) & (조건), 빈 칸은 어떤 비교에서도 False. 최댓값은 정렬 꼬리 말고 max·nlargest 로.
# - merge 는 how 를 적고, 합친 다음엔 꼭 줄 수를 세.
