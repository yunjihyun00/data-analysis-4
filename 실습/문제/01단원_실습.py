# =====================================================================
#  01단원 데이터 분석이란 - 연습 문제 (총 5문제 - 1~4번 부분 실습 / 5번 종합)
# =====================================================================
#  푸는 법)
#   1. TODO 아래에 코드를 쓰고 실행합니다.  python 실습\문제\01단원_실습.py
#   2. 「이렇게 나오면 맞습니다」 칸과 같으면 맞습니다.
# =====================================================================

import csv
import os

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data"))
# 위 줄은 이미 써 뒀습니다. 지우지 마세요. data 폴더를 작업 폴더로 잡아 줍니다.


# =====================================================================
# [준비] 문제마다 같이 쓰는 것 - 이미 써 뒀습니다. 그냥 두세요
# =====================================================================
with open("17_열처리.csv", encoding="utf-8-sig") as f:
    r = csv.reader(f)
    header = next(r)  # 열 이름 줄
    rows = list(r)  # 데이터 44줄. 칸은 전부 글자(str)

with open("17_열처리_공정.csv", encoding="utf-8-sig") as f:
    r = csv.reader(f)
    dirty_header = next(r)
    dirty = list(r)  # 120줄. 빈 칸이 섞여 있음


# =====================================================================
# [1-1] (1/5) 첫 줄에 숨은 글자 (BOM) + 온도 대신 OP값 - 리스트 컴프리헨션과 서식
# =====================================================================
#  쓰는 것 : open · readline · strip · split · repr · len · 리스트 컴프리헨션 · float · f-string 서식(.2f · 10.1f · >3d · .1%) · sorted · 슬라이싱
#
#  ① 첫 줄에 숨은 글자 (BOM)
#  17_열처리.csv 를 encoding="utf-8" 로 열면 첫 열 이름 앞에 안 보이는 글자가 붙는다.
#  할 일)
#    1. encoding="utf-8" 로 열어 첫 줄을 readline().strip() 해서 repr 로 찍기
#    2. 그 줄을 쉼표로 쪼갠 첫 칸을 repr 로, 글자 수(len)와 같이 찍기
#    3. encoding="utf-8-sig" 로 다시 열어 2번을 똑같이 하기
#    4. 두 첫 칸이 각각 "측정시각" 과 같은지(==) 한 줄에 찍기
#
#  ② 온도 대신 OP값 - 리스트 컴프리헨션과 서식
#  준비 칸의 rows 에서 OP값(번호 3) 44개를 숫자로 모아 요약한다.
#  할 일)
#    5. ops = OP값 44개를 float 로 바꾼 리스트. 앞 4개와 개수 찍기
#    6. 평균을 {:.2f} 로 한 번, {:10.1f} 로 한 번 찍기 (10칸 폭이 보이게 뒤에 | 붙이기)
#    7. 100.0 인 값만 모은 리스트를 만들어 개수({:>3d})와 전체 대비 비율({:.1%}) 찍기
#    8. 줄 세워서 작은 쪽 3개, 큰 쪽 3개 찍기
#
#  ── 힌트 ── print 만으로는 BOM 이 안 보임. repr() 로 감싸야 '\ufeff' 가 보인다.
#  ── 힌트 ── ops[:4] · sorted(ops)[:3] · sorted(ops)[-3:] / 비율은 개수 / len(ops) 를 .1% 로
#
# TODO: 여기에 코드를 쓰세요
print("=" * 60)
with open("17_열처리.csv", encoding="utf-8") as f:
    first = f.readline().strip()
print(repr(first))
a = first.split(",")[0]
print(repr(a), len(a))

with open("17_열처리.csv", encoding="utf-8-sig") as f:
    first2 = f.readline().strip()
b = first2.split(",")[0]
print(repr(b), len(b))
print(a == "측정시각", b == "측정시각")

ops = [float(row[3]) for row in rows]
print(f"{ops[:4]} ...총 {len(ops)}개")
ops_avg = sum(ops) / len(ops)
print(f"평균 {ops_avg:.2f} | 10칸 {ops_avg:10.1f}|")
ops_full = [v for v in ops if v == 100.0]
print(f"100 찍은 줄 {len(ops_full):>3d}개 | 비율 {len(ops_full) / len(ops):.1%}")
print(f"작은 3개: {sorted(ops)[:3]} | 큰 3개: {sorted(ops)[-3:]}")

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    '\ufeff측정시각,배치,온도,OP값,CP값,상태'
#    '\ufeff측정시각' 5
#    '측정시각' 4
#    False True
#    [42.9, 97.6, 89.8, 57.3] ... 총 44 개
#    평균 75.93 | 10칸       75.9|
#    100 찍은 줄   3개 | 비율 6.8%
#    작은 3개: [7.7, 28.5, 42.9] | 큰 3개: [100.0, 100.0, 100.0]
# ---------------------------------------------------------------------


# =====================================================================
# [1-2] (2/5) 딕셔너리로 세고 검산 + 빠진 측정 한 건 찾기
# =====================================================================
#  쓰는 것 : 딕셔너리 · .get(키, 0) · for · .values() · sum · set · sorted · 튜플 · in / not in · 이중 for
#
#  ① 딕셔너리로 세고 검산
#  배치별로 몇 줄인지, 상태별로 몇 줄인지 센다. 센 합이 전체랑 맞는지도 본다.
#  할 일)
#    1. 배치(번호 1)별 줄 수를 딕셔너리로 세서 찍기
#    2. 상태(번호 5)별 줄 수를 딕셔너리로 세서 찍기
#    3. 검산: 두 딕셔너리 값의 합과 전체 줄 수를 한 줄에 찍기
#
#  ② 빠진 측정 한 건 찾기
#  측정시각 종류 x 배치 종류 = 있어야 할 줄 수. 실제 줄 수가 하나 모자란다.
#  곱셈으로 끝내지 말고 어떤 칸이 빠졌는지 직접 찾는다.
#  할 일)
#    4. times = 측정시각 종류(정렬), lots = 배치 종류(정렬)
#    5. 「측정시각 N 종 x 배치 M 종 = 곱 / 실제 줄 수」 찍기
#    6. (측정시각, 배치) 짝을 set 으로 모아 두고, 모든 조합을 돌면서 없는 짝을 찍기
#
#  ── 힌트 ── cnt[키] = cnt.get(키, 0) + 1 / 합은 sum(cnt.values())
#  ── 힌트 ── have = set((row[0], row[1]) for row in rows) 다음 if (t, lot) not in have
#

# TODO: 여기에 코드를 쓰세요
print("=" * 60)
lot_cnt = {}
for row in rows:
    lot_cnt[row[1]] = lot_cnt.get(row[1], 0) + 1
state_cnt = {}
for row in rows:
    state_cnt[row[5]] = state_cnt.get(row[5], 0) + 1
print("배치별: ", lot_cnt)
print("상태별: ", state_cnt)
print(f"검산: {sum(lot_cnt.values())} / {sum(state_cnt.values())} / 전체 {len(rows)}")

times = sorted(set(row[0] for row in rows))
lots = sorted(set(row[1] for row in rows))
print(
    f"측정시각 {len(times)} 종 x 배치 {len(lots)} 종 = {len(times) * len(lots)} / 실제 {len(rows)}"
)
have = set((row[0], row[1]) for row in rows)
for t in times:
    for lot in lots:
        if (t, lot) not in have:
            print("빠진 측정:", lot, t)

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    배치별: {'로트A': 15, '로트B': 15, '로트C': 14}
#    상태별: {'정상': 42, '승온': 2}
#    검산: 44 / 44 / 전체 44
#    측정시각 15 종 x 배치 3 종 = 45 / 실제 44
#    빠진 측정: 로트C 09:00
# ---------------------------------------------------------------------


# =====================================================================
# [1-3] (3/5) stat() 함수로 배치별 OP값 비교 + 라벨 안 보고 CP값으로 수상한 줄 찾기
# =====================================================================
#  쓰는 것 : def · return 딕셔너리 · round · abs · 조건 붙은 리스트 컴프리헨션 · 평균 · 흔들림 · f-string 폭
#
#  ① stat() 함수로 배치별 OP값 비교
#  원본 6번은 온도로 했다. 같은 걸 OP값으로 한다. 평균만 보지 말고 흔들림도 같이 본다.
#  할 일)
#    1. stat(values) 함수 만들기: 개수 · 평균 · 최대 · 최소 · 범위 · 흔들림을 딕셔너리로 돌려주기
#       (평균 · 범위 · 흔들림은 round(값, 2). 흔들림 = 평균에서 떨어진 거리(abs)의 평균)
#    2. 로트A · 로트B · 로트C 순서로 OP값 stat 찍기 (앞에 배치 이름)
#    3. 흔들림만 꺼내서 가장 큰 배치 이름 찍기
#
#  ② 라벨 안 보고 CP값으로 수상한 줄 찾기
#  상태 칸은 조건에 쓰지 않는다. CP값 숫자만으로 「평균에서 흔들림의 k 배보다 먼 줄」을 고른다.
#  상태는 출력할 때만 같이 찍어서 나중에 맞춰 본다.
#  할 일)
#    4. CP값(번호 4) 44개로 평균 cp_avg 와 흔들림 cp_spread 구해서 round(값, 4) 로 찍기
#    5. k = 3, 5 두 번 돌면서 「흔들림 k배 초과: N건」 찍기
#    6. 걸린 줄마다 배치 · 측정시각 · CP값 · 상태를 한 줄로 찍기 (앞에 공백 4칸)
#
#  ── 힌트 ── stat(...)["흔들림"] 처럼 키로 꺼냄. 최대 찾기는 max(딕셔너리, key=딕셔너리.get)도 되고 if 로 비교해도 됨
#  ── 힌트 ── far = [row for row in rows if abs(float(row[4]) - cp_avg) > k * cp_spread]
#

# TODO: 여기에 코드를 쓰세요
print("=" * 60)


def stat(values):
    m = sum(values) / len(values)
    return {
        "개수": len(values),
        "평균": round(m, 2),
        "최대": max(values),
        "최소": min(values),
        "범위": round(max(values) - min(values), 2),
        "흔들림": round(sum(abs(v - m) for v in values) / len(values), 2),
    }


shake = {}
for lot in ("로트A", "로트B", "로트C"):
    s = stat([float(row[3]) for row in rows if row[1] == lot])
    print(lot, s)
    shake[lot] = s["흔들림"]
print(f"흔들림 가장 큰 배치: {max(shake, key=shake.get)}")

cps = [float(row[4]) for row in rows]
cp_avg = sum(cps) / len(cps)
cp_spread = sum(abs(v - cp_avg) for v in cps) / len(cps)
print(f"평균 {round(cp_avg, 4)} / 흔들림 {round(cp_spread, 4)}")
for k in (3, 5):
    far = [row for row in rows if abs(float(row[4]) - cp_avg) > k * cp_spread]
    print(f"흔들림 {k}배 초과: {len(far)}건")
    for row in far:
        print(f"    {row[1]} {row[0]}  CP값 {row[4]}  상태={row[5]}")


# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    로트A {'개수': 15, '평균': 81.91, '최대': 100.0, '최소': 42.9, '범위': 57.1, '흔들림': 12.51}
#    로트B {'개수': 15, '평균': 75.84, '최대': 96.5, '최소': 28.5, '범위': 68.0, '흔들림': 13.73}
#    로트C {'개수': 14, '평균': 69.62, '최대': 94.6, '최소': 7.7, '범위': 86.9, '흔들림': 15.7}
#    흔들림 가장 큰 배치: 로트C
#    평균 0.4542 / 흔들림 0.0086
#    흔들림 3배 초과: 2건
#        로트A 10:40  CP값 0.607  상태=정상
#        로트C 09:10  CP값 0.482  상태=정상
#    흔들림 5배 초과: 1건
#        로트A 10:40  CP값 0.607  상태=정상
# ---------------------------------------------------------------------


# =====================================================================
# [1-4] (4/5) key=lambda 로 줄 세우기 + 빈 칸 섞인 파일 - 소입로온도2존
# =====================================================================
#  쓰는 것 : sorted · key=lambda · reverse=True · 슬라이싱 · 삼항 연산자 · 이중 for · if · try / except ValueError · append · round
#
#  ① key=lambda 로 줄 세우기
#  줄(row) 통째로 줄 세운다. 기준 칸은 key 로 알려 준다.
#  할 일)
#    1. CP값 큰 순으로 rows 를 줄 세워 위 3줄의 [측정시각, 배치, CP값] 찍기
#    2. 온도 낮은 순으로 줄 세워 위 3줄의 [측정시각, 배치, 온도, 상태] 찍기
#    3. 온도 범위(최대-최소)가 10 넘으면 "넓다" 아니면 "좁다" 를 범위(round 1)와 같이 찍기
#
#  ② 빈 칸 섞인 파일 - 소입로온도2존
#  준비 칸의 dirty(17_열처리_공정.csv, 120줄)는 빈 칸이 섞여 있다.
#  원본 실습은 OP값이었고 여기선 소입로온도2존(번호 2)으로 한다.
#  할 일)
#    4. 열마다 빈 칸("") 개수를 세서 빈 칸이 있는 열만 「열이름: 빈 칸 N개」 로 찍기
#    5. 소입로온도2존을 방어 없이 전부 float 해서 나는 ValueError 메시지 찍기
#    6. 빈 칸 건너뛰기 / 빈 칸 0.0 으로 채우기 두 방법으로 개수와 평균(round 2) 찍기
#    7. 두 평균 차이(round 2)와 검산(건너뛴 개수 + 빈 칸 수 = 전체) 찍기
#
#  ── 힌트 ── sorted(rows, key=lambda row: float(row[4]), reverse=True)[:3]
#  ── 힌트 ── 0 채우기 쪽은 if row[2] == "": append(0.0) else: append(float(row[2]))
#

# TODO: 여기에 코드를 쓰세요
print("=" * 60)
by_cp = sorted(rows, key=lambda row: float(row[4]), reverse=True)[:3]
for row in by_cp[:3]:
    print([row[0], row[1], row[4]])
by_temp = sorted(rows, key=lambda row: float(row[2]))
for row in by_temp[:3]:
    print([row[0], row[1], row[2], row[5]])
temps = [float(row[2]) for row in rows]
span = max(temps) - min(temps)
print(round(span, 1), "넓다" if span > 10 else "좁다")


for i in range(len(dirty_header)):
    blank = 0
    for row in dirty:
        if row[i] == "":
            blank += 1
    if blank > 0:
        print(f"{dirty_header[i]}: 빈 칸 {blank}개")

try:
    t2 = [float(row[2]) for row in dirty]
except ValueError as e:
    print("ValueError:", e)

skip = []
zero = []
for row in dirty:
    if row[2] == "":
        zero.append(0.0)
    else:
        skip.append(float(row[2]))
        zero.append(float(row[2]))
m_skip = sum(skip) / len(skip)
m_zero = sum(zero) / len(zero)
print(f"건너뛰기: {len(skip)}개 평균 {round(m_skip, 2)}")
print(f"0 채우기: {len(zero)}개 평균 {round(m_zero, 2)}")
print(
    f"차이 {round(m_skip - m_zero, 2)} / 검산 {len(skip)} + {len(zero)} - {len(skip)} = {len(dirty)}"
)


# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    ['10:40', '로트A', '0.607']
#    ['09:10', '로트C', '0.482']
#    ['10:30', '로트A', '0.463']
#    ['10:10', '로트A', '852.1', '승온']
#    ['11:00', '로트A', '854.3', '승온']
#    ['10:50', '로트A', '857.1', '정상']
#    13.5 넓다
#    소입로온도2존: 빈 칸 8개
#    CP값: 빈 칸 6개
#    OP값: 빈 칸 6개
#    세정기: 빈 칸 5개
#    ValueError: could not convert string to float: ''
#    건너뛰기: 112 개 평균 860.01
#    0 채우기: 120 개 평균 802.68
#    차이 57.33 / 검산 112 + 8 = 120
# ---------------------------------------------------------------------


# =====================================================================
# [1-5] (5/5) 종합 - 라인별 CP값과 이상 비율 표
# =====================================================================
#  쓰는 것 : 함수 · 딕셔너리 · 빈 칸 방어 · f-string 표 · 검산
#
#  dirty 를 라인(번호 6, 주간/야간)으로 나눠서 CP값(번호 3)과 result(번호 7)를 같이 본다.
#  CP값에도 빈 칸이 있다. 건너뛰고 잰다.
#
#  할 일)
#    1. 라인별로: 줄 수 · CP값 유효 개수 · CP값 빈 칸 수 · CP값 평균(.4f) · result 「이상」 건수 · 이상 비율(.1%)
#    2. f-string 으로 표 머리 한 줄 + 라인마다 한 줄 찍기 (칸 폭은 정답 칸 모양대로)
#       머리: f"{'라인':<4}{'줄':>4}{'유효':>5}{'빈칸':>5}{'CP평균':>9}{'이상':>5}{'비율':>8}"
#       값  : f"{line:<4}{n:>5}{len(vals):>6}{blank:>6}{avg:>10.4f}{bad:>6}{bad / n:>9.1%}"
#    3. 검산: 라인별 줄 수 합 = 전체, 라인별 이상 건수 합 = 전체 이상 건수
#
#  ── 힌트 ── 라인 이름은 sorted(set(row[6] for row in dirty)) 로 뽑으면 순서가 고정됨 (야간, 주간)
#

# TODO: 여기에 코드를 쓰세요
print("=" * 60)
line_names = sorted(set(row[6] for row in dirty))
print(f"{'라인':<4}{'줄':>4}{'유효':>5}{'빈칸':>5}{'CP평균':>9}{'이상':>5}{'비율':>8}")
n_sum = 0
bad_sum = 0
for line in line_names:
    part = [row for row in dirty if row[6] == line]
    vals = [float(row[3]) for row in part if row[3] != ""]
    blank = len(part) - len(vals)
    avg = sum(vals) / len(vals)
    bad = len([row for row in part if row[7] == "이상"])
    n = len(part)
    print(f"{line:<4}{n:>5}{len(vals):>6}{blank:>6}{avg:>10.4f}{bad:>6}{bad / n:>9.1%}")
    n_sum += n
    bad_sum += bad
print(
    f"검산: 줄 {n_sum} / {len(dirty)} | 이상 {bad_sum} / {len([row for row in dirty if row[7] == "이상"])}"
)


# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    라인     줄   유효   빈칸     CP평균   이상      비율
#    야간     60    57     3    0.4519     8    13.3%
#    주간     60    57     3    0.4501     3     5.0%
#    검산: 줄 120 / 120 | 이상 11 / 11
# ---------------------------------------------------------------------
