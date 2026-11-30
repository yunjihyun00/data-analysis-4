import os
import time
import numpy as np


def dp(name):
    """
    실행 위치가 어디든 data 폴더를 찾아 주는 작은 도우미 함수
    """
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):

        if os.path.exists(c):
            return c
        return os.path.join("data", name)


DIE = dp("11_diecasting_series.csv")
COOL = dp("11_hydraulic_cooler.csv")
OUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "outputs", "03_NumPy_이상탐지"
)
OUT_SHOW = "outputs\03_NumPy_이상탐지"
os.makedirs(OUT, exist_ok=True)

# ===============================================
# 0.오늘 쓰는 두 파일 - 열 이름이 한쪽은 한글, 한쪽은 영어
# ===============================================
# 분석을 시작하기 전에 파일의 첫 줄(열 이름)부터 봅니다.
# 헤더 = 표의 첫 줄
print("=" * 60)
print("[0] 오늘 쓰는 파일 두 개의 첫 줄")

head_die = open(DIE, encoding="utf-8").readline().strip()
head_cool = open(COOL, encoding="utf-8").readline().strip()
print("    다이캐스팅 열 이름:", head_die)
print("    유압쿨러   열 이름:", head_cool.split(",")[1:])
print()
print("[0-1] 첫 칸을 repr 로 다시 - 눈에 안 보이는 글자가 있는지")
print("    다이캐스팅 첫 칸:", repr(head_die.split(",")[0]))
print("    유압쿨러   첫 칸:", repr(head_cool.split(",")[0]))

print()
print("[0-2] encoding='utf-8-sig' 로 읽으면")
head_fix = open(COOL, encoding="utf-8-sig").readline().strip()
print("    유압쿨러   첫 칸:", repr(head_fix.split(",")[0]))
print(
    "    글자 수 비교    :",
    len(head_cool.split(",")[0]),
    "->",
    len(head_fix.split(",")[0]),
)

# =========================================================
# 1. 센서를 따로 들면 변수가 네 개 - column_stack 으로 하나로
# =========================================================
# 02 단원에서는 파일 전체를 한 번에 읽어 (40,5)를 얻었습니다.
# 오늘은 일부러 반대로 시작합니다. 센서를 하나씩 따로 읽어 보겠습니다.
# 현장에서 실제로 이렇게 됩니다 - 센서마다 파일이 따로 오거나, 필요한 열만
# 하나씩 꺼내 쓰다가 변수가 다섯 개, 열 개로 늘어납니다.
#
tick = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=0, encoding="utf-8-sig")
ct = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=1, encoding="utf-8-sig")
cyl = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=2, encoding="utf-8-sig")
inj = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=3, encoding="utf-8-sig")
clamp = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=4, encoding="utf-8-sig")
# ★ 위 다섯 줄은 같은 파일을 ★다섯 번 읽습니다. 손잡이를 하나씩 보면 -
#   np.loadtxt(DIE, ...)   "이 파일을 숫자 표로 읽어 줘"
#   delimiter=","          칸을 나누는 글자는 쉼표
#   skiprows=1             첫 줄(열 이름)은 숫자가 아니니 건너뛰어라
#   usecols=0              ★0번 칸만 읽어라   <- 줄마다 이 숫자만 다릅니다
#   encoding="utf-8-sig"   한글로 읽고, 맨 앞에 BOM 이 있으면 떼라
#   ★ usecols 가 0·1·2·3·4 로 바뀌는 게 전부입니다. 그래서 변수가 다섯 개가 됐어요.
#     파일을 다섯 번 읽는 건 낭비지만, "따로 들면 이렇게 된다" 를 보여 주는 자리입니다.
print("    사이클타임 앞 3개:", ct[:3], "/ shape", ct.shape)
print("    실린더압력 앞 3개:", cyl[:3], "/ shape", cyl.shape)
print("    주조압력   앞 3개:", inj[:3], "/ shape", inj.shape)
print("    형체력     앞 3개:", clamp[:3], "/ shape", clamp.shape)
print("    변수 4개 · 전부 1차원 · 각각 ndim", ct.ndim)

# 이 네 개를 하나로 합칩니다.
# column_stack = 1차원 배열 여러 개를 칸(열)으로 세워
# 2차원 배열 하나로 만드는 함수입니다. column이 "열"이고 stack이 "쌓기" 이름 그대로
# 괄호가 두 겹인 걸 조심하세요 - np.column_stack([a,b,c])
# 대괄호로 한 번 묶어서 "이 목록을 합쳐" 라고 해줘야 함.

print()
print("[1-1] column_stack 으로 네 개를 한 덩어리로")
sensors = np.column_stack([ct, cyl, inj, clamp])
names = ["사이클타임", "실린더압력", "주조압력", "형체력"]
print("    shape:", sensors.shape, "/ ndim", sensors.ndim, "/ size", sensors.size)
print("    앞 3줄:")
print(sensors[:3])
print("    검산: 50 x 4 =", 50 * 4, "/ size", sensors.size)
print("    0번 열이 사이클타임과 같나:", np.array_equal(sensors[:, 0], ct))

# 합쳤으니 02단원의 axis 가 바로 쓸모가 생깁니다.
print()
print("[1-2] 덩어리가 되면 한 줄로 끝나는 일")
print("    열별 평균:", sensors.mean(axis=0))
print("    열별 최대:", sensors.max(axis=0))
for i in range(4):
    print(
        "      %-10s 평균 %9.2f / 최대 %7.1f"
        % (names[i], sensors[:, i].mean(), sensors[:, i].max())
    )

# =================================================
# 2. 쌓는 방향 세 가지 - column_stack vstack hstack
# =================================================
# 합치는 함수가 세 개 있습니다. 이름이 비슷해서 자주 헷갈립니다.
# 작은 배열로 먼저 눈에 익히고 센서로 갑니다.
# vstack = 위아래로 쌓기. 줄이 늘어납니다.
# hstack = 좌우로 이어 붙이기
# * 1차원 배열끼리 hstack 하면 2차원이 안 됩니다. 한줄로 길어져요.

print("=" * 60)
print("[2] 쌓는 방향이 세 가지")

a = np.array([1.0, 2.0, 3.0])
b = np.array([10.0, 20.0, 30.0])
print("    a:", a, "/ b:", b)
print("    np.column_stack([a, b]) -> shape", np.column_stack([a, b]).shape)
print(np.column_stack([a, b]))
print("    np.vstack([a, b])       -> shape", np.vstack([a, b]).shape)
print(np.vstack([a, b]))
print("    np.hstack([a, b])       -> shape", np.hstack([a, b]).shape)
print(np.hstack([a, b]))

print()
print("[2-1] 그래서 센서 네 개를 vstack 하면")
stacked = np.vstack([ct, cyl, inj, clamp])
print("    vstack  shape:", stacked.shape, "<- 센서가 '줄' 이 됐습니다")
print("    column_stack shape:", sensors.shape, "<- 센서가 '칸' 입니다")
print("    vstack 한 것의 열별 평균 개수:", stacked.mean(axis=0).shape)
print("    앞 3개 값:", stacked.mean(axis=0)[:3])  #
print("    옮겨 심기(.T) 로도 같아지나:", np.array_equal(stacked.T, sensors))

# ==========================================
# 3. 길이가 안 맞으면 터집니다.
# ==========================================
# 합치기는 "개수가 똑같을 때만" 됩니다. 센서 하나가 한 줄 덜 기록됐다고 해 봅시다.
# 현장에서 자주 있는 일입니다 - 어떤 센서가 마지막 사이클에 신호를 못 보냈거나,
# 파일을 자를 때 한 줄이 잘렸거나.

print("=" * 60)
print("[3] 길이가 안 맞으면")

short = cyl[:49]  # 실린더압력에서 마지막 한 개를 뺀 것
print("    ct 길이", ct.size, "/ short 길이", short.size)
try:
    np.column_stack([ct, short])
except ValueError as e:
    print("    column_stack:", type(e).__name__, "-", e)  # size 안 맞는다는 뜻
try:
    np.vstack([ct, short])
except ValueError as e:
    print("    vstack      :", type(e).__name__, "-", e)
print("    hstack      :", np.hstack([ct, short]).shape, "<- 이건 오류가 안 납니다")

# =============================================================
# 4. 빈칸이 있는 파일 - loadtxt는 멈추고 genfromtxt 는 nan을 넣습니다.
# =============================================================
# 02단원 7에서 "빈 칸이 있으면 이렇게 된다"를 말로만 했습니다.
# 오늘 그 파일이 있음. 유압쿨러에는 빈 칸이 6개 있습니다.

# 결측 = 값이 비어 있는 것. 센서가 신호를 못 보냈거나,
# 기록이 누락됐거나, 사람이 안 적었거나. 이유는 여러 가지입니다.
# 영어로는 미싱 벨류
#
# nan = Not a Number. "숫자가 아님" 이라는 뜻의 값입니다.
# nan -> 0이 아님, 빈 문자열도 아님, "여기 값이 없다"를 숫자 자리에 넣어 두는 표시.
# 소수 배열에만 들어갈 수 있습니다.
print("=" * 60)
print("[4] 빈 칸이 있는 파일을 읽으면")

try:
    np.loadtxt(COOL, delimiter=",", skiprows=1, encoding="utf-8-sig")
except ValueError as e:
    print("    loadtxt    :", type(e).__name__, "-", e)
# genfromtxt = loadtxt 의 형. 빈 칸을 만나면 멈추지 않고
#           그 자리에 nan 을 넣고 계속 읽습니다.
#           ★ 손잡이 이름이 다릅니다 - loadtxt 는 skiprows, genfromtxt 는 skip_header 입니다.
#             같은 일(첫 줄 건너뛰기)인데 이름이 달라요. 외우지 말고 틀리면 고치면 됩니다.
cool = np.genfromtxt(COOL, delimiter=",", skip_header=1, encoding="utf-8-sig")
print("    genfromtxt : shape", cool.shape, "/ 읽기 성공")
cycle = cool[:, 0]
oil = cool[:, 1]
vib = cool[:, 2]
eff = cool[:, 3]
power = cool[:, 4]
status = cool[:, 5]
print("    vibration 앞 8개:", vib[:8])
print("    nan 총 개수:", np.isnan(cool).sum())
print("    열별 nan 개수:", np.isnan(cool).sum(axis=0))

# =================================================
# 5. nan 함정 둘 - 평균이 nan 이 되고, == 로는 못 찻습니다.
# =================================================
# 결측이 6개 있다는 걸 알았습니다. 44개는 멀쩡한 값입니다.
# 그럼 평균을 내면 44개의 평균이 나올 것 같습니다. 그렇게 되는지 봅시다.
print("=" * 60)
print("[5] 함정 둘 - nan 이 섞인 배열")

print("    vib.mean() :", vib.mean())
print("    vib.max()  :", vib.max())
print("    vib.sum()  :", vib.sum())
print("    vib.std()  :", vib.std())
print("    오류는 안 났습니다. 프로그램이 멀쩡히 돌았어요.")

# 그럼 nan 을 찾아서 빼면 되겠습니다. 02단원 10번의 불리언 인덱싱을 써 봅니다.
print()
print("[5-1] 그럼 nan 을 찾아 빼면 되겠네 - == 로 찾아보기")
print("    (vib == np.nan).sum() :", (vib == np.nan).sum())
print("    np.nan == np.nan      :", np.nan == np.nan)
print("    np.nan != np.nan      :", np.nan != np.nan)

# isnan = "이거 nan 이야?"를 값마다 물어보는 함수.
# 결과는 True/False 배열입니다.
print()
print("[5-2] np.isnan 으로 찾기")
print("    np.isnan(vib).sum()   :", np.isnan(vib).sum())
print("    빈 칸이 난 시점       :", cycle[np.isnan(vib)].astype(int))


print()
print("[5-3] 조건으로 고를 때도 nan 은 조용히 빠집니다")
print("    (vib <  0.6).sum() :", (vib < 0.6).sum())
print("    (vib >= 0.6).sum() :", (vib >= 0.6).sum())
print("    두 개를 더하면     :", (vib < 0.6).sum() + (vib >= 0.6).sum(), "/ 전체 50")

# ==================================================
# 6. nanmean 으로 피하기 - 다만 몇 개로 나눈 평균인지 보세요.
# =================================================
# nan을 건너뛰고 재 주는 짝 함수들이 있습니다. 이름 앞에 nan을 붙이면 됩니다.
#
# nanmean = nan을 빼고 낸 평균
# nanstd = nan을 빼고 낸 표준편차
# nansum = nan을 빼고 낸 합. -> nan을 0처럼 취급합니다.

print("=" * 60)
print("[6] nan 을 건너뛰고 재는 함수들")

print("    vib.mean()        :", vib.mean())
print("    np.nanmean(vib)   : %.4f" % np.nanmean(vib))
print("    np.nanstd(vib)    : %.4f" % np.nanstd(vib))
print("    np.nansum(vib)    : %.3f" % np.nansum(vib))
print("    np.nanmin/nanmax  : %.2f / %.2f" % (np.nanmin(vib), np.nanmax(vib)))

# nanmean 이 "몇 개로 나눈 평균" 인지 직접 확인합니다.
print()
print("[6-1] 몇 개로 나눈 평균인가")
alive = (~np.isnan(vib)).sum()  # ~ 는 "뒤집기". nan 이 아닌 것의 개수


print("    성한 값의 개수      :", alive, "/ 전체", vib.size)
print("    nansum / 성한 개수  : %.4f" % (np.nansum(vib) / alive))  # nan 을 뺀 평균
print(
    "    nansum / 전체 50    : %.4f" % (np.nansum(vib) / 50)
)  # nan 이 포함된 전체 평균
print("    위 둘 중 nanmean 과 같은 것은 첫 번째입니다")

print()
print("[6-2] 열 전체를 한 번에 - axis 는 02단원 그대로")
print("    cool.mean(axis=0)      :", cool.mean(axis=0))
print("    np.nanmean(cool, axis=0):", np.nanmean(cool, axis=0))

# =====================================================================
# 실습 ① - 진동과 냉각효율을 묶고 결측을 세기
# =====================================================================
# [문제]
#   0번~6번에서 배운 것만 씁니다. 이상 탐지는 아직 안 합니다.
#     ① 유압쿨러의 vibration(2번 열)과 cooling_efficiency(3번 열)를
#        column_stack 으로 묶어 shape 와 ndim 을 찍으세요.
#     ② 묶은 배열의 ★열별 결측 개수를 세세요.
#     ③ 결측이 난 시점(cycle 값)을 찍으세요.
#     ④ 그냥 mean(axis=0) 과 np.nanmean(axis=0) 을 나란히 찍어 비교하세요.
#        표준편차도 np.nanstd 로 같이 찍으세요.
#     ⑤ 진동의 결측을 그 열의 nanmean 으로 채우고, 채운 뒤 평균과 표준편차가
#        채우기 전과 어떻게 다른지 보세요.

# [예상 결과]
#   ① shape (50, 2) / ndim 2
#   ② [6 0]          <- 진동에만 6개
#   ③ [ 6 13 20 27 34 41]
#   ④ 그냥 mean -> [ nan 44.7]  ·  nanmean -> 0.5660 / 44.7038
#   ⑤ 채운 뒤 평균 0.5660(같음) / 표준편차 0.1101(줄었음)

# 문제1
pair = np.column_stack([vib, eff])  # 1 묶기
print(f"① shape {pair.shape} / ndim {pair.ndim}")

# 문제2
print("② 열별 결측 개수:", np.isnan(pair).sum(axis=0))

# 문제3
print("③ 결측이 난 시점:", cycle[np.isnan(pair[:, 0])].astype(int))

# 문제4
print(
    f"④ 그냥 mean -> {pair.mean(axis=0)}  ·  nanmean -> {np.nanmean(pair, axis=0)} / {np.nanstd(pair, axis=0)}"
)

# 문제5
filled = np.where(np.isnan(vib), np.nanmean(vib), vib)
print("⑤", filled)
