# =====================================================================
#  05단원 Pandas 고르기·정렬·합치기 5문제 -- 정답
# =====================================================================
#  문제마다 「# [5-N]」 머리줄 아래가 그 문제의 정답입니다.
#  변수 이름은 한 예입니다. 출력이 칸과 같으면 이름은 달라도 됩니다.
# =====================================================================

import os
import pandas as pd

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data"))
# 위 줄은 문제 파일과 같습니다. 저장소 맨 위 data 폴더를 작업 폴더로 잡아 줍니다.


# [5-1] (1/5) 같은 구간, loc 과 iloc 두 길로 뽑기
small = pd.read_csv("13_diecasting_small.csv", encoding="utf-8-sig")
by_name = small.loc[10:12, ["샷", "설비ID", "형체력"]]
by_pos = small.iloc[10:13, [0, 1, 6]]
print(by_name)
print("loc[0:5] 줄 수:", len(small.loc[0:5]), "/ iloc[0:5] 줄 수:", len(small.iloc[0:5]))
print("두 길 결과가 같나:", by_name.equals(by_pos))
print()


# [5-2] (2/5) 불량 샷, 압력 큰 순으로 세 개
shot = pd.read_csv("13_diecasting_shot.csv", encoding="utf-8-sig")
bad = shot[shot["품질등급"] == "불량"]
bad_sorted = bad.sort_values("주조압력", ascending=False)
print("불량 샷:", len(bad), "개")
print(bad_sorted[["샷", "설비ID", "주조압력"]].head(3))
ranked = bad_sorted.reset_index(drop=True)
print("이름표 다시 매긴 뒤 처음 3개:", list(ranked.index[:3]))
print()


# [5-3] (3/5) 조건으로 줄 세기 -- 빈 칸은 어디로 가나
shot = pd.read_csv("13_diecasting_shot.csv", encoding="utf-8-sig")
mask = shot["형체력"] > 300
print("300 초과:", mask.sum())
print("300 이하:", (shot["형체력"] <= 300).sum())
print("300 초과가 아님(~):", (~mask).sum())
both = (shot["형체력"] > 350) & (shot["사이클타임"] > 30)
print("형체력 350 초과 & 사이클타임 30 초과:", both.sum())
print()


# [5-4] (4/5) how 에 따라 줄 수가 달라지는 merge
shot = pd.read_csv("13_diecasting_shot.csv", encoding="utf-8-sig")
master = pd.read_csv("13_diecasting_master.csv", encoding="utf-8-sig")
for how in ["inner", "left", "right", "outer"]:
    print(how, len(pd.merge(shot, master, on="설비ID", how=how)))
checked = pd.merge(shot, master, on="설비ID", how="outer", indicator=True)
print(checked["_merge"].value_counts())
print()


# [5-5] (5/5) 대장 붙여서 정격 넘은 샷 세기 -- 종합
shot = pd.read_csv("13_diecasting_shot.csv", encoding="utf-8-sig")
master = pd.read_csv("13_diecasting_master.csv", encoding="utf-8-sig")
joined = pd.merge(shot, master, on="설비ID", how="left")
print("붙인 뒤 모양:", joined.shape)
over = joined[joined["형체력"] > joined["정격형체력"]]
print("정격 넘은 샷:", len(over), "줄")
print(over["담당반"].value_counts())
