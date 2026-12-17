---
title: "광고 서빙 인덱스 설계: 핵심 API의 쿼리에서 출발하기"
date: 2026-12-15 00:00:00 +0900
render_with_liquid: false
categories: [Database, RDB]
tags: [mysql, index, explain-analyze, performance, lunchcatch]
description: "피드·노출·스와이프의 실제 SQL과 실행 계획을 확인하고, 인덱스를 추가할 근거가 있는지 판단한 과정이다."
---

## 1. 개요

런치캐치는 주변 가게의 선착순 쿠폰을 광고하는 서비스다. 피드는 요청 한 번에 쿠폰 광고 N개를 서빙한다. 사용자는 관심 있는 쿠폰 광고를 찜하거나 관심 없는 광고는 넘길 수 있다. 광고가 화면에 표시되면 노출을 기록하고, 찜하거나 넘긴 행동은 스와이프로 기록한다.

인덱스는 조회를 줄이는 대신 데이터 삽입·삭제와 인덱스 열 변경에 유지 비용이 든다. 기존 인덱스의 효과와 확장에 따른 읽기·쓰기 비용을 비교해보았다.

**쿼리와 설계 이유 → 보조 인덱스 사용·제외 비교 → 커버링 확장 비교** 순서로 확인했다.

## 2. 현재 구조와 인덱스 설계

### 1. 핵심 API의 읽기와 쓰기

`WISH`는 찜, `PASS`는 넘기기를 뜻한다.

| API | 요청 중 읽기 | 요청으로 생기는 쓰기 |
|---|---|---|
| 피드 조회 | 캐시가 없으면 광고 후보·필터·30일 찜 업종을 읽는다 | 쿠폰 광고를 서빙한 기록을 남긴다 |
| 노출 수집 | 서빙 기록을 확인하고 캐시가 없으면 광고 후보를 읽는다 | 쿠폰 광고의 노출 기록을 모아서 저장한다 |
| 스와이프 | 스와이프 중복 여부와 광고 후보를 확인한다 | 스와이프를 기록하고 WISH는 찜 목록에도 저장한다 |

피드 조회는 캐시를 사용하지만, 새로운 스와이프는 DB에 저장한다. 따라서 API 요청 횟수만으로 DB의 읽기와 쓰기 횟수를 판단할 수는 없다.

### 2. 기존 인덱스를 구성한 이유

`business_date`는 서비스 기준 날짜, `campaign_id`는 캠페인 ID, `serve_id`는 회원에게 제공한 쿠폰 광고 한 건의 서빙 ID다.

| 대상 | 기존 인덱스 | 설계 이유 |
|---|---|---|
| 당일 광고 후보 | PK `(business_date, campaign_id)` | 날짜·캠페인 중복을 막고 당일 목록과 단건을 조회한다 |
| 회원 필터 | PK `(member_id)` | 회원별 정렬 설정 한 행을 조회·갱신한다 |
| 회원 필터 업종 | PK `(member_id, category_code)` | 회원별 업종 중복을 막고 선택 업종을 조회·교체한다 |
| 최근 30일 업종별 찜 횟수 | `(member_id, business_date)` | 회원 한 명의 기록에서 최근 30일 범위를 읽는다 |
| 노출 기록 | PK `(serve_id, member_id)` | 같은 회원·서빙 ID의 노출 중복을 막는다 |
| 스와이프 기록 | PK `(serve_id, member_id)` | 같은 회원·서빙 ID의 스와이프 중복을 막는다 |
| 현재 찜 | UNIQUE `(member_id, campaign_id)` | 회원·캠페인별 찜 중복을 막고 단건을 조회한다 |

찜 업종 조회는 **회원으로 범위를 좁힌 뒤 최근 30일을 읽는다.** 인덱스에 없는 찜 여부(`action`)와 업종(`category_code`)은 행 본문에서 읽는다.

### 3. API 조회 외에 사용하는 인덱스

날짜 인덱스는 오래된 서빙·노출·스와이프 기록의 집계와 삭제에 사용한다. `(dispatched_at, created_at)`은 정산에 넘기지 않은 노출을 생성 순서로 찾는다. API 조회 외의 작업도 인덱스 제거 전에 확인해야 한다.

### 4. 기존에 제거한 인덱스

조회에 쓰이지 않는 서빙 로그의 회원·캠페인 인덱스와 노출 로그의 캠페인 인덱스는 제거했다. 광고 후보의 위치 인덱스도 제거했다. 위치 필터링은 메모리에서 수행하므로 삽입 시 유지 비용만 들었기 때문이다.

---

## 3. 실행 계획으로 조회 범위 확인

### 1. 시험 환경

애플리케이션을 호출해 ORM·JDBC 로그에서 SQL을 수집하고, EXPLAIN ANALYZE로 실행 계획을 확인했다.

Docker의 MySQL 8.4.11 컨테이너를 CPU 한도 2 vCPU·메모리 한도 1GB로 제한하고 버퍼 풀은 128MB로 설정했다. 회원 12만 명, 가게 1만 개, 로그마다 하루 60만 행씩 30일분을 넣었다. 당일 광고 후보는 1만 개를 준비했다.

앱을 멈추고 SQL마다 EXPLAIN ANALYZE를 3회 순차 실행했다. 시간은 DB 내부 실행 시간이며 반복 조회의 캐시 영향을 포함한다.

### 2. 당일 광고 후보 조회

PK의 첫 열이 `business_date`이므로 별도 날짜 인덱스 없이 당일 후보를 조회할 것으로 예상했다. 첫 실행 계획은 다음과 같다.

```text
-> Index lookup on ac1_0 using PRIMARY (business_date=DATE'2026-12-15')  (cost=1014 rows=9856) (actual time=0.0727..5.21 rows=10000 loops=1)
```

PK로 당일 후보 10,000개를 읽었다. `rows=9856`은 예상치, `actual`의 `rows=10000`은 실제 행 수다. 위치·상태는 메모리에서 거르므로 현재 SQL에는 공간 인덱스를 추가할 근거가 없다.

### 3. 최근 30일 찜 업종 조회

피드는 찜 업종 캐시가 없을 때 회원의 최근 30일 기록을 업종별로 집계한다. 약 1,800만 행이 있는 `swipe_log`에서 회원 한 명의 기록을 찾는 쿼리다.

```sql
EXPLAIN ANALYZE
SELECT sl1_0.category_code, count(*) FROM swipe_log sl1_0
WHERE sl1_0.member_id=30012001
  AND sl1_0.business_date BETWEEN '2026-11-16' AND '2026-12-15'
  AND sl1_0.action='WISH'
GROUP BY sl1_0.category_code;
```

첫 실행의 EXPLAIN ANALYZE 원문은 다음과 같다.

```text
-> Table scan on <temporary>  (actual time=0.812..0.812 rows=7 loops=1)
    -> Aggregate using temporary table  (actual time=0.804..0.804 rows=7 loops=1)
        -> Filter: (sl1_0.`action` = 'WISH')  (cost=181 rows=15.2) (actual time=0.182..0.695 rows=46 loops=1)
            -> Index range scan on sl1_0 using idx_swipe_member_date over (member_id = 30012001 AND '2026-11-16' <= business_date <= '2026-12-15'), with index condition: ((sl1_0.member_id = 30012001) and (sl1_0.business_date between '2026-11-16' and '2026-12-15'))  (cost=181 rows=152) (actual time=0.17..0.657 rows=152 loops=1)
```

실행 계획은 들여쓰기가 깊은 아래 단계부터 읽는다.

1. **범위 조회(Index range scan):** 회원·날짜 조건으로 152행을 읽는다.
2. **필터(Filter):** WISH인 46행을 남긴다.
3. **집계(Aggregate using temporary table):** 업종별로 묶어 임시 테이블에 7행을 만든다.
4. **결과 조회(Table scan on `<temporary>`):** 임시 테이블의 7행을 반환한다.

맨 위의 스캔은 집계 결과 7행을 읽는다. 원본 1,800만 행의 풀스캔(full scan)이 아니다. 상위 시간에는 하위 시간이 포함되므로 합산하지 않는다.

### 4. 반복 조회 결과

노출 저장 후에는 중복을 제외하고 실제 저장된 기록을 확인하는 조회도 실행한다. 이 조회를 포함한 반복 측정 결과는 다음과 같다.

| 조회 | 1회 / 2회 / 3회 (ms) |
|---|---:|
| 당일 후보 10,000개 | 5.210 / 5.230 / 5.320 |
| 회원의 30일 찜 업종 | 0.812 / 0.279 / 0.282 |
| 저장된 노출 기록 10건 조회 | 0.0540 / 0.0390 / 0.0442 |
| 저장된 노출 기록 500건 조회 | 0.859 / 0.771 / 0.779 |

찜 업종 조회는 반복 실행에서 약 0.28ms로 짧아졌다. 캐시 영향이 가능하지만 원인을 분리해 측정하지는 않았다. 다른 단건 조회도 PK나 유일 인덱스를 사용했다.

---

## 4. 기존 보조 인덱스의 효과 비교

### 1. 비교 방법

보조 인덱스를 사용하는 찜 업종 집계와 찜 단건 조회를 비교했다. 나머지 핵심 조회는 PK를 사용한다.

`IGNORE INDEX`로 대상 인덱스만 조회에서 제외했다. 다른 인덱스는 사용할 수 있다. 실제 삭제가 아니므로 쓰기 비용과 중복 방지 기능은 비교 대상이 아니다.

같은 DB 설정에서 사용·제외 조건을 번갈아 3회 실행했다. 앞 절과 별도 측정이며 캐시를 초기화하지 않았다. 풀스캔이 이후 캐시에 영향을 줄 수 있어 읽는 경로와 행 수를 중심으로 비교했다.

### 2. 회원·날짜 인덱스를 제외한 찜 업종 집계

앞서 사용한 찜 업종 집계 SQL에서 다음과 같이 인덱스만 제외했다.

```sql
EXPLAIN ANALYZE
SELECT sl1_0.category_code, count(*)
FROM swipe_log sl1_0 IGNORE INDEX (idx_swipe_member_date)
WHERE sl1_0.member_id=30012001
  AND sl1_0.business_date BETWEEN '2026-11-16' AND '2026-12-15'
  AND sl1_0.action='WISH'
GROUP BY sl1_0.category_code;
```

| 구성 | 읽는 경로와 행 수 | 1회 / 2회 / 3회 (ms) |
|---|---|---:|
| 기존 인덱스 사용 | 회원·날짜 범위 조회, 152행 | 7.760 / 2.490 / 2.400 |
| 회원·날짜 인덱스 제외 | 풀스캔(full scan), 약 1,810만 행 | 5,170 / 5,229 / 5,466 |

인덱스를 제외한 첫 실행의 계획은 다음과 같다.

```text
-> Table scan on <temporary>  (actual time=5170..5170 rows=7 loops=1)
    -> Aggregate using temporary table  (actual time=5170..5170 rows=7 loops=1)
        -> Filter: ((sl1_0.`action` = 'WISH') and (sl1_0.member_id = 30012001) and (sl1_0.business_date between '2026-11-16' and '2026-12-15'))  (cost=1.9e+6 rows=6.54) (actual time=1566..5170 rows=46 loops=1)
            -> Table scan on sl1_0  (cost=1.9e+6 rows=17.9e+6) (actual time=1.02..3970 rows=18.1e+6 loops=1)
```

날짜 인덱스는 남아 있지만 조회 기간이 저장 날짜 대부분에 걸친다. 옵티마이저는 약 1,810만 행을 풀스캔해 WISH 46행을 남겼다. **회원·날짜 인덱스를 사용하면 같은 결과를 152행만 읽어 얻는다.**

### 3. 회원·캠페인 인덱스를 제외한 찜 단건 조회

`(member_id, campaign_id)` 유일 인덱스를 제외하면 캠페인 인덱스를 사용할 것으로 예상했다. 첫 실행 계획은 다음과 같다.

```text
-> Filter: (w1_0.member_id = 30012001)  (cost=126 rows=0.05) (actual time=24.4..24.4 rows=1 loops=1)
    -> Index lookup on w1_0 using idx_wishlist_campaign (campaign_id=30000040)  (cost=126 rows=126) (actual time=12.7..24.3 rows=126 loops=1)
```

기존 인덱스는 한 행을 직접 찾았지만, 제외하면 캠페인이 같은 126행을 읽고 회원 조건으로 걸렀다. 반복 시간은 0.288ms, 0.260ms였다. 기존 계획은 실행 전에 행을 찾는 `Rows fetched before execution`이므로 표시 시간으로 전체 SQL의 성능 배수를 계산하지 않았다. 유일 인덱스는 중복 찜도 막는다.

두 쿼리 모두 사용·제외 시 반환 결과는 같았다. 다음에는 찜 업종 인덱스를 확장할 이득이 있는지 확인했다.

---

## 5. 커버링 인덱스 적용 전후 비교

### 1. 예상한 효과

`action`과 `category_code`를 추가하면 행 본문 없이 조회할 수 있다. 읽기 절감과 WISH·PASS 저장 시 더 큰 인덱스를 유지하는 비용을 비교했다.

| 구성 | `idx_swipe_member_date`의 열 |
|---|---|
| 현재 | `(member_id, business_date)` |
| 커버링 | `(member_id, business_date, action, category_code)` |

### 2. 측정 결과

동일 데이터에서 읽기와 WISH/PASS API를 각각 순차 측정했다. 표는 구성별 두 회차의 평균(ms)이다. WISH에는 찜 저장·재조회가 포함된다. 횟수와 순서는 첨부 절차에 남겼다.

| 작업 | 현재 | 커버링 | 차이 |
|---|---:|---:|---:|
| 최근 30일 업종별 찜 집계 | 0.205 | 0.068 | −0.138 |
| WISH API | 15.163 | 16.207 | +1.044 |
| PASS API | 9.601 | 10.070 | +0.470 |

**읽기는 약 67%(0.138ms) 줄었고 인덱스는 648.98MB에서 915.98MB로 늘었다.** 쓰기 평균도 증가했지만 회차별 변동이 있어 인덱스만의 영향으로 확정할 수는 없다.

### 3. 읽기와 쓰기 횟수를 함께 고려

광고 10개에 찜 3건·넘기기 7건을 보내는 시험에서 **읽기 1회·WISH 3회·PASS 7회**를 관측했다. 운영 비율이 아닌 이 시험 비율로 평균을 합산했다.

```text
읽기 평균 + WISH 평균 × 3 + PASS 평균 × 7
현재 112.90ms → 커버링 119.18ms (+6.28ms)
```

읽기는 DB 실행 시간, 쓰기는 HTTP 처리 시간이므로 합산은 비교용 추정치이며 실제 API 지연이나 p99가 아니다.

---

## 6. 정리

**기존 인덱스를 유지하기로 했다.** 보조 인덱스는 읽는 범위를 줄였다. 커버링 인덱스로 읽기는 빨라졌지만, 읽기·쓰기 비용을 함께 고려한 전체 이득은 확인하지 못했다.

이번 결과는 30일분의 시험 데이터에서 SQL과 단건 API를 순차 실행해 얻었다. 동시 요청이 몰리는 상황이나 데이터가 더 쌓였을 때의 성능까지 확인한 결과는 아니다.

실행 가능한 SQL과 측정 원문은 다음에 첨부한다.

- [측정한 전체 SQL](/assets/code/adserving-index-design/actual-queries.sql)
- [조회별 3회 EXPLAIN ANALYZE 원문](/assets/code/adserving-index-design/explain-analyze.txt)
- [전체 반복 측정값](/assets/code/adserving-index-design/measurements.json)
- [커버링 비교 조건과 측정 경계](/assets/code/adserving-index-design/covering-comparison/protocol.json)
- [커버링 비교의 회차별 평균·p95·p99](/assets/code/adserving-index-design/covering-comparison/summary.json)
- [현재·커버링 실행 계획 원문](/assets/code/adserving-index-design/covering-comparison/explain-analyze.txt)
- [보조 인덱스 사용·제외 비교 SQL](/assets/code/adserving-index-design/secondary-comparison/queries.sql)
- [보조 인덱스 비교 실행 계획 원문](/assets/code/adserving-index-design/secondary-comparison/explain-analyze.txt)
- [보조 인덱스 비교 측정값](/assets/code/adserving-index-design/secondary-comparison/measurements.json)
- [보조 인덱스 비교 조건](/assets/code/adserving-index-design/secondary-comparison/protocol.json)
