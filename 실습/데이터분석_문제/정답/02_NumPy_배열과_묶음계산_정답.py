# =====================================================================
#  02단원 NumPy 배열과 묶음 계산 5문제 -- 정답
# =====================================================================
#  문제마다 「# [2-N]」 머리줄 아래가 그 문제의 정답입니다.
#  변수 이름은 한 예입니다. 출력이 칸과 같으면 이름은 달라도 됩니다.
#  2-3 ~ 2-5 의 loadtxt 한 줄은 문제 파일에 이미 써 둔 줄입니다.
# =====================================================================

import os
import numpy as np

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data"))
# 위 줄은 문제 파일과 같습니다. 저장소 맨 위 data 폴더를 작업 폴더로 잡아 줍니다.


# [2-1] (1/5) 열처리로 온도, 목표에서 얼마나 벗어났나
temps = [861.9, 858.4, 858.7, 860.7, 859.1, 860.2]
temp = np.array(temps)
gap = temp - 860
print("목표와 차이:", np.round(gap, 1))
print("평균:", round(temp.mean(), 2))
print("최고:", temp.max(), "/ 최저:", temp.min())
print("표준편차:", round(temp.std(), 2))
print()


# [2-2] (2/5) 전류 열 읽고 정수로 바꾸기
cur = np.loadtxt("10_mct_tool.csv", delimiter=",", skiprows=1, usecols=3, encoding="utf-8-sig")
print("모양:", cur.shape)
first = cur[:5]
print("앞 5개:", first)
print("astype(int):", first.astype(int))
print("반올림 후 정수:", np.round(first).astype(int))
print()


# [2-3] (3/5) 전류가 튄 가공 찾기
mct = np.loadtxt("10_mct_tool.csv", delimiter=",", skiprows=1, usecols=(3, 5), encoding="utf-8-sig")
cur = mct[:, 0]
torque = mct[:, 1]
high = cur > 50
print("전류 50 넘은 가공:", high.sum(), "번")
print("그때 전류:", cur[high])
print("그때 토크:", torque[high])
both = (cur > 50) & (torque > 100)
print("전류 50 초과이면서 토크 100 초과:", both.sum(), "번")
print()


# [2-4] (4/5) 평균이 속이는 토크, 방향이 중요한 axis
mct = np.loadtxt("10_mct_tool.csv", delimiter=",", skiprows=1, usecols=(1, 2, 3, 4, 5), encoding="utf-8-sig")
torque = mct[:, 4]
print(f"토크 평균 {torque.mean():.2f} / 중앙값 {np.median(torque):.2f}")
cur = mct[:, 2]
print(f"전류 표준편차 {cur.std():.4f} / ddof=1 {cur.std(ddof=1):.4f}")
down = mct.mean(axis=0)
across = mct.mean(axis=1)
print("axis=0 개수:", len(down), "/ axis=1 개수:", len(across))
print()


# [2-5] (5/5) 회전수로 나눠 본 토크 -- 종합
mct = np.loadtxt("10_mct_tool.csv", delimiter=",", skiprows=1, usecols=(1, 2, 3, 4, 5), encoding="utf-8-sig")
cur = mct[:, 2]
rpm = mct[:, 3]
torque = mct[:, 4]
low = rpm < 4000
high = rpm >= 4000
print(f"4000 미만: {low.sum()}줄  토크 평균 {torque[low].mean():.1f}  토크 중앙값 {np.median(torque[low]):.1f}")
print(f"4000 이상: {high.sum()}줄  토크 평균 {torque[high].mean():.1f}  토크 중앙값 {np.median(torque[high]):.1f}")
print("줄 수 검산:", low.sum(), "+", high.sum(), "=", low.sum() + high.sum())
both = (rpm < 4000) & (cur > 50)
print("회전수 4000 미만이면서 전류 50 초과:", both.sum(), "줄 / 그때 토크", torque[both])
