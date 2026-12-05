# =====================================================================
#  03단원 NumPy 센서데이터와 이상탐지 - 연습 문제 (총 5문제)
# =====================================================================
#  푸는 법)
#   1. TODO 아래에 코드를 쓰고 실행합니다.  python 실습\문제\03단원_실습.py
#   2. 「이렇게 나오면 맞습니다」 칸과 같으면 맞습니다.
# =====================================================================

import os

import numpy as np

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data"))
# 위 줄은 이미 써 뒀습니다. 지우지 마세요. data 폴더를 작업 폴더로 잡아 줍니다.


# =====================================================================
# [준비] 문제마다 같이 쓰는 것 - 이미 써 뒀습니다. 그냥 두세요
# =====================================================================
np.set_printoptions(precision=2, suppress=True)  # 소수 2자리까지만 보이게. 값은 그대로

die = np.loadtxt(
    "11_diecasting_series.csv", delimiter=",", skiprows=1, encoding="utf-8-sig"
)
tick = die[:, 0]  # 시점 1~50
ct = die[:, 1]  # 사이클타임
cyl = die[:, 2]  # 실린더압력
inj = die[:, 3]  # 주조압력
clamp = die[:, 4]  # 형체력

cool = np.genfromtxt(
    "11_hydraulic_cooler.csv", delimiter=",", skip_header=1, encoding="utf-8-sig"
)
cycle = cool[:, 0]  # 1~50
oil = cool[:, 1]  # oil_temperature
vib = cool[:, 2]  # vibration (nan 6개)
eff = cool[:, 3]  # cooling_efficiency
power = cool[:, 4]  # cooling_power
status = cool[:, 5]  # 고장이면 1


# =====================================================================
# [문제 1] 진동의 빈 칸(nan) 찾기   (1/5)
# =====================================================================
#  할 일) vib 에서 nan 개수와, nan 이 난 cycle 번호(정수)를 한 줄에 찍어요.
#  쓰는 것) np.isnan · sum · 불리언 인덱싱 · astype(int)
#  힌트) vib == np.nan 으로는 하나도 못 찾아요 (nan == nan 은 False).
#        cycle[np.isnan(vib)] 처럼 조건을 cycle 에 걸어요.
#  vib = cool 2번 열 (11_hydraulic_cooler.csv 의 'vibration')

# TODO: 여기에 코드를 쓰세요
print("=" * 60)
gap = np.isnan(vib)  # vib = 11_hydraulic_cooler.csv 의 'vibration' 열
print(gap.sum(), cycle[gap].astype(int))


# ── 이렇게 나오면 맞습니다 ─────────────────────────────
#    6 [ 6 13 20 27 34 41]
# ──────────────────────────────────────────────────────


# =====================================================================
# [문제 2] nan 을 평균으로 채우기   (2/5)
# =====================================================================
#  할 일) vib 의 nan 을 nanmean 으로 채운 vib_f 를 만들고,
#         vib_f 의 nan 개수와 평균을 "%.4f" 로 한 줄에 찍어요.
#  쓰는 것) np.nanmean · np.where(조건, A, B) · np.isnan
#  힌트) np.where(np.isnan(vib), np.nanmean(vib), vib)
#        그냥 vib.mean() 은 nan 이 나와요.
#  vib = cool 2번 열 (11_hydraulic_cooler.csv 의 'vibration')

# TODO: 여기에 코드를 쓰세요
print("=" * 60)
vib_f = np.where(np.isnan(vib), np.nanmean(vib), vib)  # vib = 'vibration' 열
print(np.isnan(vib_f).sum(), "%.4f" % vib_f.mean())


# ── 이렇게 나오면 맞습니다 ─────────────────────────────
#    0 0.5660
# ──────────────────────────────────────────────────────


# =====================================================================
# [문제 3] 3시그마로 냉각효율 이상 고르기   (3/5)
# =====================================================================
#  할 일) eff 의 |Z| 가 3 넘는 개수와 cycle(정수)을 한 줄에 찍고,
#         그 cycle 이 status == 1 인 cycle 과 같은지(np.array_equal) 찍어요.
#  쓰는 것) mean · std · np.abs · 불리언 인덱싱 · np.array_equal
#  힌트) z = np.abs(eff - eff.mean()) / eff.std()
#  eff = cool 3번 열 ('cooling_efficiency') · status = cool 5번 열 (11_hydraulic_cooler.csv)

# TODO: 여기에 코드를 쓰세요
print("=" * 60)
z = np.abs(eff - eff.mean()) / eff.std()  # eff = 'cooling_efficiency' 열
print((z > 3).sum(), cycle[z > 3].astype(int))
print(np.array_equal(cycle[z > 3], cycle[status == 1]))  # status = 'status' 열


# ── 이렇게 나오면 맞습니다 ─────────────────────────────
#    4 [47 48 49 50]
#    True
# ──────────────────────────────────────────────────────


# =====================================================================
# [문제 4] 사분위수(IQR)로 사이클타임 이상 고르기   (4/5)
# =====================================================================
#  할 일) ct 의 IQR 경계(아래 · 위)를 "%.2f" 로 찍고,
#         경계 밖 개수와 시점(tick, 정수)을 다음 줄에 찍어요.
#  쓰는 것) np.percentile · | · 불리언 인덱싱
#  힌트) q1, q3 = np.percentile(ct, [25, 75]) / iqr = q3 - q1
#        경계는 q1 - 1.5*iqr ~ q3 + 1.5*iqr
#  ct = die 1번 열 (11_diecasting_series.csv 의 '사이클타임')

# TODO: 여기에 코드를 쓰세요
print("=" * 60)
q1, q3 = np.percentile(ct, [25, 75])  # ct = 11_diecasting_series.csv 의 '사이클타임' 열
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
print("%.2f ~ %.2f" % (low, high))
far = (ct < low) | (ct > high)
print(far.sum(), tick[far].astype(int))


# ── 이렇게 나오면 맞습니다 ─────────────────────────────
#    -1.75 ~ 58.65
#    4 [43 46 48 50]
# ──────────────────────────────────────────────────────


# =====================================================================
# [문제 5] 종합 - 네 센서 투표로 고장 시점 찾기   (5/5)
# =====================================================================
#  할 일) oil · vib_f · eff · power 네 열을 묶어 열마다 |Z| > 3 을 보고,
#         2개 이상 센서에 걸린 cycle(정수)과 그게 status == 1 과 같은지 한 줄에 찍어요.
#  쓰는 것) np.where · np.column_stack · mean(axis=0) · std(axis=0) · sum(axis=1)
#  힌트) vib_f 는 2번처럼 nan 을 nanmean 으로 채운 것 (여기서 다시 만들어요).
#        z4 = np.abs((four - four.mean(axis=0)) / four.std(axis=0)) / votes = (z4 > 3).sum(axis=1)
#  oil·vib·eff·power = cool 1·2·3·4번 열 (11_hydraulic_cooler.csv)

# TODO: 여기에 코드를 쓰세요
print("=" * 60)
vib_f = np.where(np.isnan(vib), np.nanmean(vib), vib)
four = np.column_stack([oil, vib_f, eff, power])  # oil_temperature · vibration · cooling_efficiency · cooling_power
z4 = np.abs((four - four.mean(axis=0)) / four.std(axis=0))
votes = (z4 > 3).sum(axis=1)  # 시점마다 걸린 센서 수
print(cycle[votes >= 2].astype(int), np.array_equal(cycle[votes >= 2], cycle[status == 1]))


# ── 이렇게 나오면 맞습니다 ─────────────────────────────
#    [47 48 49 50] True
# ──────────────────────────────────────────────────────
