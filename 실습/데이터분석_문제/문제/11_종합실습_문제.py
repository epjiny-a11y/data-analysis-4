# =====================================================================
#  11단원 종합실습 5문제 -- 지저분한 표를 정제 -> 채점 -> 리포트 -> 결론까지 함수로 잇기
# =====================================================================
#  푸는 법)
#   1. TODO 아래에 코드를 쓰고 저장한 뒤, 데이터분석_문제 폴더에서 돌립니다.
#        맥      python3 문제/11_종합실습_문제.py
#        윈도우  py 문제\11_종합실습_문제.py
#   2. 「이렇게 나오면 맞습니다」 칸과 글자 하나까지 같으면 맞습니다.
#      칸 안의 ( ) 줄은 설명입니다. 화면에는 안 나옵니다.
#   3. 읽기·중복 지우기·저장·그림 함수는 이미 써 뒀습니다. 여러분은 핵심 함수와 호출만 씁니다.
#   4. 11-5 는 11-2 의 drop_sparse, 11-3 의 grade 를 다시 씁니다. 순서대로 푸세요.
#   5. 막히면 「★ 막히면」 에 적힌 가이드 부분을 다시 보세요. 가이드에 없는 도구가
#      필요한 문제에만 힌트가 한 줄 있습니다.
#   6. 그래프와 결과 파일은 실습/데이터분석_문제/outputs/ 에 저장됩니다.
# =====================================================================

import os

os.chdir(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data")
)
# 위 두 줄은 이미 써 뒀습니다. 지우지 마세요.

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")  # 창을 띄우지 않고 파일로만 저장
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "Malgun Gothic"  # 맥은 'AppleGothic'
plt.rcParams["axes.unicode_minus"] = False

OUT = "../실습/데이터분석_문제/outputs/"
os.makedirs(OUT, exist_ok=True)


def load(path):
    """CSV 를 utf-8-sig 로 읽어 표를 돌려줍니다."""
    return pd.read_csv(path, encoding="utf-8-sig")


def remove_dup(df):
    """모든 열이 같은 줄을 지우고(첫 줄 남김) 번호를 0부터 다시 매깁니다. (표, 지운 줄 수) 를 돌려줍니다."""
    out = df.drop_duplicates(keep="first").reset_index(drop=True)
    return out, len(df) - len(out)


# 여기까지도 이미 써 뒀습니다. load 와 remove_dup 은 다섯 문제 모두 씁니다.
# data/19_열처리_공정.csv : 머리줄 「측정시각,sensor_01,...,sensor_20,판정」, 302줄. 판정 -1 정상 · 1 이상


# =====================================================================
# [11-1] (1/5) 처음 보는 표 -- 중복과 빈 칸 세기
# =====================================================================
#  [요청] 센서 20개짜리 열처리 기록을 받았습니다. 손대기 전에 겹친 줄과 빈 칸부터 봐 주세요.
#         통째로 dropna 하면 어떻게 되는지도 숫자로요.
#
#  새로 쓰는 것)  isna().sum(axis=1) · dropna()
#  할 일)  TODO 칸에
#    1. remove_dup 으로 중복을 지우고, 지운 줄 수와 남은 줄 수를 출력
#    2. 센서 열의 빈 칸을 열별로 세어 「빈 칸 있는 열 수」, 행별로 세어 「빈 칸 없는 줄 수」 를 출력
#    3. 중복 지운 표를 통째로 dropna 했을 때 줄 수, 이상 비율(판정 == 1) 전 -> 후를 출력
#  규칙)  비율은 소수 첫째 자리
#
#  ★ 막히면 가이드 11 의 3·4·5단계를 다시 보세요.
#  ── 힌트 ── 참거짓 Series 의 .mean() 은 True 의 비율입니다. × 100 하면 % 가 됩니다.
#
print()
print("실습 11-1")  # 아래 이미 써 둔 「원본」 줄보다 먼저 찍히게 여기에 둠
raw = load("19_열처리_공정.csv")
sensors = [c for c in raw.columns if c.startswith("sensor_")]
print("원본", raw.shape, f"/ 센서 {len(sensors)}개 / 빈 칸 {raw.isna().sum().sum()}개")

# TODO: 여기에 코드를 쓰세요 (7줄쯤)

dedup, n_dup = remove_dup(raw)  # 중복 지운 표와 지운 줄 수를 같이 받음
print(f"중복 {n_dup}줄 지움 -> {len(dedup)}줄")

col_na = dedup[sensors].isna().sum()  # 센서 열마다 빈 칸 수 (세로로 더하기)
row_na = dedup[sensors].isna().sum(axis=1)  # 줄마다 센서 빈 칸 수 (가로로 더하기)
print(f"빈 칸 있는 열 {(col_na > 0).sum()}개 / 빈 칸 없는 줄 {(row_na == 0).sum()}줄")

all_drop = dedup.dropna()  # 빈 칸이 하나라도 있는 줄을 통째로 지움
before = (dedup["판정"] == 1).mean() * 100  # True 비율 x 100 = 이상 비율(%)
after = (all_drop["판정"] == 1).mean() * 100
print(f"통째로 dropna: {len(all_drop)}줄 / 이상 비율 {before:.1f}% -> {after:.1f}%")

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    원본 (302, 22) / 센서 20개 / 빈 칸 746개
#    중복 2줄 지움 -> 300줄
#    빈 칸 있는 열 16개 / 빈 칸 없는 줄 10줄
#    통째로 dropna: 10줄 / 이상 비율 6.7% -> 20.0%
#  (첫 줄은 이미 써 둔 코드가 찍습니다)
#  (남은 10줄만 보면 이상이 세 배로 많아 보입니다. 고르는 방식이 결과를 기울인 것(선택 편향)입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [11-2] (2/5) 빈 칸 많은 열 버리기
# =====================================================================
#  [요청] 빈 칸이 20% 넘는 센서는 버리고 가죠. 버린 뒤 빈 칸 있는 줄을 지우면 몇 줄 남는지도요.
#
#  새로 쓰는 것)  isna().mean() · drop(columns=[...])
#  할 일)  TODO 칸에
#    1. drop_sparse(df, cols, cut) -> (열을 버린 표, 버린 열 목록)
#       cols 중 빈 칸 비율이 cut 보다 큰 열을 cols 순서대로 버림
#    2. cut = 0.20 으로 버린 열 수와 이름을 출력
#    3. 열을 버린 표에서 빈 칸 있는 줄을 지웠을 때 남는 줄 수와 이상(판정 == 1) 건수를 출력
#  규칙)  열 이름은 쉼표와 공백(", ")으로 이어 찍는다
#
#  ★ 막히면 가이드 11 의 6단계를 다시 보세요.
#  ── 힌트 ── 목록을 ", " 로 이어 한 글자로 만들려면 ", ".join(목록) 입니다.
#
heat, n_dup = remove_dup(load("19_열처리_공정.csv"))
sensors = [c for c in heat.columns if c.startswith("sensor_")]

# TODO: 여기에 코드를 쓰세요 (8줄쯤)

print()
print("실습 11-2")


def drop_sparse(df, cols, cut):
    ratio = df[cols].isna().mean()  # 열마다 빈 칸 비율 (True 비율)
    dropped = [
        c for c in cols if ratio[c] > cut
    ]  # cut 보다 큰 열 이름만, cols 순서대로
    return df.drop(columns=dropped), dropped  # (열을 버린 새 표, 버린 열 목록)


slim, gone = drop_sparse(heat, sensors, 0.20)
print(
    f"빈 칸 20% 넘는 열 {len(gone)}개 버림: {', '.join(gone)}"
)  # 목록을 ", " 로 이어 한 글자로
rest = slim.dropna()  # 열을 버린 뒤 남은 빈 칸 있는 줄 지우기
print(f"남은 빈 줄까지 지우면 {len(rest)}줄, 이상 {(rest['판정'] == 1).sum()}건")

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    빈 칸 20% 넘는 열 6개 버림: sensor_05, sensor_06, sensor_11, sensor_12, sensor_17, sensor_18
#    남은 빈 줄까지 지우면 177줄, 이상 13건
#  (열을 먼저 버리니 10줄이 아니라 177줄이 남습니다)
# ---------------------------------------------------------------------


# =====================================================================
# [11-3] (3/5) sensor_09 를 골라 채점하기
# =====================================================================
#  [요청] sensor_09 가 이상 판정을 잘 잡는다는데, 튀는 값으로 골라서 몇 건 맞는지 채점해 주세요.
#         IQR 과 Z-score 두 방식 다요.
#
#  새로 쓰는 것)  & (둘 다 참) · ~ (뒤집기)
#  이미 써 둔 것)  iqr_flags(values, k=1.5) · z_flags(values, limit=3.0) -> 골랐으면 True 인 참거짓 Series
#  할 일)  TODO 칸에
#    1. grade(picked, truth) -> {"고른줄": , "맞춤": , "놓침": , "헛맞춤": }   값은 정수
#       맞춤 = 골랐고 이상 · 놓침 = 안 골랐는데 이상 · 헛맞춤 = 골랐는데 정상
#    2. IQR 과 Z 3배로 각각 sensor_09 를 골라 채점 결과를 출력 (IQR 먼저)
#
#  ★ 막히면 가이드 11 의 8·9단계를 다시 보세요.
#  ── 힌트 ── 참거짓 Series 를 .sum() 하면 True 의 개수입니다. int(...) 로 감싸 정수로 만듭니다.
#
def z_flags(values, limit=3.0):
    z = (values - values.mean()) / values.std()
    return z.abs() > limit


def iqr_flags(values, k=1.5):
    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1
    return (values < q1 - k * iqr) | (values > q3 + k * iqr)


heat, n_dup = remove_dup(load("19_열처리_공정.csv"))
truth = heat["판정"] == 1

# TODO: 여기에 코드를 쓰세요 (7줄쯤)

print()
print("실습 11-3")


def grade(picked, truth):
    return {
        "고른줄": int(picked.sum()),  # 고른 줄 수
        "맞춤": int((picked & truth).sum()),  # 골랐고 이상
        "놓침": int((~picked & truth).sum()),  # 안 골랐는데 이상
        "헛맞춤": int((picked & ~truth).sum()),  # 골랐는데 정상
    }


print("IQR", grade(iqr_flags(heat["sensor_09"]), truth))  # IQR 1.5배 밖을 고름
print("Z 3배", grade(z_flags(heat["sensor_09"]), truth))  # |Z| > 3 을 고름

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    IQR {'고른줄': 33, '맞춤': 20, '놓침': 0, '헛맞춤': 13}
#    Z 3배 {'고른줄': 4, '맞춤': 4, '놓침': 16, '헛맞춤': 0}
#  (IQR 은 20건을 다 잡고 13줄 헛맞춤, Z 3배는 4줄만 골라 다 맞지만 16건을 놓칩니다)
# ---------------------------------------------------------------------


# =====================================================================
# [11-4] (4/5) 2부 -- 「전부 정상」 의 함정과 파생 열
# =====================================================================
#  [요청] 설비 고장 기록 800대 분입니다. 「전부 정상」 이라고만 해도 몇 점인지, 그리고
#         마모토크(공구마모 × 토크)로 상위 40대를 고르면 몇 대가 진짜 고장인지 봐 주세요.
#
#  새로 쓰는 것)  pd.Series(False, index=...) · sort_values(..., kind="stable").head(n)
#  받는 것)  data/19_ai4i_샘플.csv (이미 ai4i 로 읽어 뒀습니다. 고장여부 0 정상 · 1 고장, 고장 48줄)
#  할 일)  TODO 칸에
#    1. 전부 False 인 Series 로 「전부 정상」 을 만들고, 정확도와 잡은 고장 수를 출력
#    2. pick_top(df, col, n=40) -> col 이 큰 쪽부터 n줄
#    3. 「마모토크」 열을 만들고, 마모토크 · 토크_Nm · 공구마모_min 순서로 상위 40줄의 고장 건수를 출력
#  규칙)  정확도 = (전부 정상 == 정답) 의 비율 × 100 (소수 첫째 자리)
#         마모토크 = (공구마모_min × 토크_Nm).round(1)
#         무작위 40줄 기준선은 이미 써 뒀습니다(TODO 아래)
#
#  ★ 막히면 가이드 11 의 14·16단계를 다시 보세요.
#
ai4i = load("19_ai4i_샘플.csv")
truth = ai4i["고장여부"] == 1

# TODO: 여기에 코드를 쓰세요 (7줄쯤)

print()
print("실습 11-4")

all_ok = pd.Series(False, index=ai4i.index)  # 800대 전부 「고장 아님」 이라고 찍은 답
acc = (all_ok == truth).mean() * 100  # 답과 정답이 같은 줄의 비율 = 정확도(%)
print(f"'전부 정상' 정확도 {acc:.1f}% / 잡은 고장 {int((all_ok & truth).sum())}건")


def pick_top(df, col, n=40):
    # 큰 쪽부터 정렬, 값이 같으면 원래 순서 유지(stable) -> 위에서 n줄
    return df.sort_values(col, ascending=False, kind="stable").head(n)


ai4i["마모토크"] = (ai4i["공구마모_min"] * ai4i["토크_Nm"]).round(
    1
)  # 파생 열: 공구마모 x 토크
for col in ["마모토크", "토크_Nm", "공구마모_min"]:
    top = pick_top(ai4i, col)  # 그 열이 큰 40줄
    print(
        f"{col} 상위 40줄 -> 고장 {int(top['고장여부'].sum())}건"
    )  # 고장여부가 0/1 이라 합 = 고장 수

# 기준선: 아무거나 40줄 뽑기를 500번
rng = np.random.default_rng(42)
random_hits = []
for i in range(500):
    chosen = rng.choice(len(ai4i), 40, replace=False)
    random_hits.append(int(truth.values[chosen].sum()))
random_hits = np.array(random_hits)
print(
    f"무작위 40줄 500번: 평균 {random_hits.mean():.2f}건 / 11건 이상 {(random_hits >= 11).sum()}번"
)

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    '전부 정상' 정확도 94.0% / 잡은 고장 0건
#    마모토크 상위 40줄 -> 고장 11건
#    토크_Nm 상위 40줄 -> 고장 5건
#    공구마모_min 상위 40줄 -> 고장 4건
#    무작위 40줄 500번: 평균 2.45건 / 11건 이상 0번
#  (마지막 줄은 이미 써 둔 기준선 코드가 찍습니다. 마모토크 11건은 무작위로는 한 번도 안 나온 숫자입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [11-5] (5/5) 정제 -> 채점 -> 리포트 -> 결론, 끝까지 -- 마지막 관문
# =====================================================================
#  [요청] 1부 열처리 기록을 끝까지 정리해 주세요. 정제한 표는 파일로, sensor_09 채점은
#         그림 한 장으로, 결론은 글 파일로 남겨 주세요.
#
#  새로 쓰는 것)  없음 -- 앞 문제 함수들을 「순서대로」 잇는 문제입니다
#  이미 써 둔 것)  mark_outliers(df, cols) -> 「이상칸수」 열(줄마다 IQR 이상치 칸 수)을 붙인 새 표
#                 fill_median(df, cols)   -> cols 의 빈 칸을 중앙값으로 채운 새 표
#                 make_report(df, score, path) -> 판정별 sensor_09 박스플롯 + 채점판 막대 그림 저장
#                 save_all(df, score)     -> CSV·결론 txt 저장 후 다시 읽어 출력
#  할 일)  TODO 칸에 아래 순서대로 호출
#    1. 읽기 -> 중복 지우기 -> drop_sparse(cut 0.20) 로 열 버리기, keep_cols = 남은 센서(원본 순서)
#    2. sensor_09 IQR 로 고른 줄을 판정 == 1 과 grade 로 채점하고 출력
#    3. mark_outliers(keep_cols) -> make_report(그림 경로 OUT + "11-5_sensor09_리포트.png")
#    4. fill_median(keep_cols) -> save_all
#  규칙)  채점·이상치 표시·그림은 반드시 채우기 「전」 의 값으로 (채운 뒤에 재면 숫자가 바뀝니다)
#
#  ★ 막히면 가이드 11 의 12·18·19단계를 다시 보세요.
#
def mark_outliers(df, cols):
    out = df.copy()
    out["이상칸수"] = 0
    for c in cols:
        out["이상칸수"] = out["이상칸수"] + iqr_flags(out[c]).astype(int)
    return out


def fill_median(df, cols):
    out = df.copy()
    for c in cols:
        out[c] = out[c].fillna(out[c].median())
    return out


def make_report(df, score, path):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    normal = df[df["판정"] == -1]["sensor_09"].dropna()
    bad = df[df["판정"] == 1]["sensor_09"].dropna()
    axes[0].boxplot(
        [normal.values, bad.values],
        tick_labels=["정상(-1)", "이상(1)"],
        patch_artist=True,
    )
    axes[0].set_title("판정별 sensor_09 (채우기 전)")
    axes[0].set_ylabel("sensor_09")
    names = ["맞춤", "놓침", "헛맞춤"]
    values = [score[n] for n in names]
    axes[1].bar(names, values, color=["tab:green", "tab:red", "tab:orange"])
    for i, v in enumerate(values):
        axes[1].text(i, v, str(v), ha="center", va="bottom")
    axes[1].set_title("sensor_09 IQR 채점판")
    axes[1].set_ylabel("건수")
    fig.suptitle("열처리 sensor_09 리포트")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def save_all(df, score):
    csv_path = OUT + "11-5_heat_clean.csv"
    txt_path = OUT + "11-5_결론.txt"
    df.to_csv(csv_path, encoding="utf-8-sig", index=False)
    print(
        "저장:",
        os.path.basename(csv_path),
        load(csv_path).shape,
        "/ 남은 빈 칸",
        int(df.isna().sum().sum()),
    )
    lines = [
        f"말할 수 있는 것: sensor_09 IQR 로 {score['고른줄']}줄을 고르면 이상 {score['맞춤'] + score['놓침']}건 중 {score['맞춤']}건을 잡는다",
        f"말할 수 있는 것: 고른 줄 중 {score['헛맞춤']}줄은 정상이다 (정밀도 {score['맞춤'] / score['고른줄'] * 100:.1f}%)",
        "말할 수 없는 것: sensor_09 가 원인 -- 판정을 누가 어떤 기준으로 매겼는지 모른다",
    ]
    with open(txt_path, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")
    with open(txt_path, encoding="utf-8") as f:
        for line in f:
            print(line.rstrip("\n"))


# 위 네 함수는 이미 써 뒀습니다.

# TODO: 여기에 코드를 쓰세요 (11줄쯤)

print()
print("실습 11-5")

base, n_dup = remove_dup(load("19_열처리_공정.csv"))  # 읽기 -> 중복 지우기
sensors = [
    c for c in base.columns if c.startswith("sensor_")
]  # 센서 20개 이름 (원본 순서)
slim, gone = drop_sparse(base, sensors, 0.20)  # 빈 칸 20% 넘는 열 버리기 (11-2 함수)
keep_cols = [c for c in sensors if c not in gone]  # 남은 센서 14개, 원본 순서 유지

# 채우기 「전」 값으로 채점
score = grade(iqr_flags(slim["sensor_09"]), slim["판정"] == 1)
print("채점", score)
marked = mark_outliers(slim, keep_cols)  # 줄마다 이상치 칸 수를 「이상칸수」 열로 붙임
make_report(
    marked, score, OUT + "11-5_sensor09_리포트.png"
)  # 채우기 전 값으로 그림 저장
clean = fill_median(marked, keep_cols)  # 이제 빈 칸을 중앙값으로 채움
save_all(clean, score)  # CSV·결론 txt 저장 후 다시 읽어 출력

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    채점 {'고른줄': 33, '맞춤': 20, '놓침': 0, '헛맞춤': 13}
#    저장: 11-5_heat_clean.csv (300, 17) / 남은 빈 칸 0
#    말할 수 있는 것: sensor_09 IQR 로 33줄을 고르면 이상 20건 중 20건을 잡는다
#    말할 수 있는 것: 고른 줄 중 13줄은 정상이다 (정밀도 60.6%)
#    말할 수 없는 것: sensor_09 가 원인 -- 판정을 누가 어떤 기준으로 매겼는지 모른다
#  (2~5째 줄은 이미 써 둔 save_all 이 찍습니다. 3~5째 줄은 11-5_결론.txt 를 다시 읽은 것입니다)
#  (저장한 표는 버린 6열이 빠지고 「이상칸수」 가 붙어 17열입니다)
# ---------------------------------------------------------------------
