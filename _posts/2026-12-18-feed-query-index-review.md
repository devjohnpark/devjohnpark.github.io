---
title: "피드 조회 쿼리에서 인덱스 유지·제거·추가 근거 찾기"
date: 2026-12-18 00:00:00 +0900
render_with_liquid: false
categories: [Database, RDB]
tags: [mysql, index, explain-analyze, performance, lunchcatch]
description: "피드 요청의 실제 조회 쿼리로 기존 인덱스의 효과와 추가 후보를 비교한 과정이다."
---

## 1. 개요

런치캐치는 주변 가게의 선착순 쿠폰을 광고하는 서비스다. 피드는 요청 한 번에 쿠폰 광고 N개를 서빙한다.

피드가 읽는 데이터에서 출발해 기존 인덱스를 유지할 이유와 제거할 후보, 추가할 후보를 확인해보았다. 이번 대상은 요청마다 DB에서 조회하는 피드 서빙 v1이다. 캐시를 사용하는 버전을 다룬 이전 글과는 조회 경로와 시험 데이터가 다르다.

## 2. 피드가 읽는 데이터와 기존 인덱스

피드 요청은 회원·프로필, 보여줄 광고 후보, 회원의 필터 설정, 최근 30일 찜 업종을 읽는다. 찜 업종은 회원이 찜한 광고를 업종별로 세어 선호도를 계산하는 데 사용한다.

| 조회 | 기존 인덱스 | 구성한 이유 |
|---|---|---|
| 회원 | PK `(member_id)` | 회원 한 명을 찾는다 |
| 프로필 | UNIQUE `(member_id)` | 회원별 프로필 중복을 막고 한 행을 찾는다 |
| 필터 | PK `(member_id)` | 회원별 정렬 설정을 찾는다 |
| 필터 업종 | PK `(member_id, category_code)` | 회원별 업종 중복을 막고 업종 순서대로 읽는다 |
| 광고 후보 | PK `(business_date, campaign_id)` | 날짜·캠페인 중복을 막고 당일 후보를 읽는다 |
| 광고 후보 | `(business_date, latitude, longitude)` | 당일 후보에서 위치 범위를 좁힌다 |
| 찜 업종 | `(member_id, business_date)` | 회원 한 명의 최근 30일 기록을 읽는다 |

회원·프로필·필터는 키로 한 행을 찾았다. 필터 업종도 기본 키의 회원 ID로 찾고 업종 순서를 얻었다. 이 조회들에는 같은 목적의 보조 인덱스를 추가하지 않았다.

## 3. 시험 조건

| 항목 | 조건 |
|---|---|
| 앱 버전 | `9eca5cc1`에서 실행된 SQL을 사용했다 |
| DB | MySQL 8.4.13·CPU 한도 2 vCPU·메모리 한도 1GB·버퍼 풀 128MB다 |
| 기본 데이터 | 회원 12만 명·가게와 캠페인 각 1만 개·필터 비율 30%다 |
| 과거 기록 | 서빙·노출·스와이프마다 10일치 600만 행이다 |
| 당일 후보 | 광고 후보 1만 개를 준비했다 |

앱과 배치를 멈추고 실제 SQL에 `EXPLAIN ANALYZE`를 실행했다. 구성 순서를 정방향·역방향·정방향으로 바꿔 3회 비교했다. 회차마다 1회를 데운 뒤 7회 측정했고, 풀스캔하는 찜 조회는 3회 측정했다. 아래 표는 반복 측정의 중앙값이다.

버퍼 풀은 비우지 않았다. 따라서 반복 조회의 캐시 영향을 포함하며, 시간은 최상위 실행 단계의 완료 시간이다. API 응답 시간이나 p99를 뜻하지 않는다. [MySQL 공식 문서](https://dev.mysql.com/doc/refman/8.4/en/explain.html)

## 4. 기존 보조 인덱스가 필요한지 확인했다

### 1. 회원의 최근 30일 찜 업종

```sql
SELECT category_code, count(*)
FROM swipe_log
WHERE member_id = 30012001
  AND business_date BETWEEN '2026-11-19' AND '2026-12-18'
  AND action = 'WISH'
GROUP BY category_code;
```

`action='WISH'`는 찜한 기록만 남기는 조건이다. 쿼리는 30일을 조회하지만 준비한 과거 기록은 10일치다.

기존 인덱스는 회원과 날짜로 범위를 줄인 뒤 찜 여부를 거를 것으로 예상했다. 실제 실행 계획은 다음과 같았다.

```text
-> Table scan on <temporary>  (actual time=0.596..0.597 rows=7 loops=1)
    -> Aggregate using temporary table  (actual time=0.595..0.595 rows=7 loops=1)
        -> Filter: (sl1_0.`action` = 'WISH')  (cost=54.7 rows=5) (actual time=0.534..0.581 rows=15 loops=1)
            -> Index range scan on sl1_0 using idx_swipe_member_date over (member_id = 30012001 AND '2026-11-19' <= business_date <= '2026-12-18'), with index condition: ((sl1_0.member_id = 30012001) and (sl1_0.business_date between '2026-11-19' and '2026-12-18'))  (cost=54.7 rows=50) (actual time=0.533..0.577 rows=50 loops=1)

```

아래의 범위 조회(Index range scan)에서 50행을 읽고 필터(Filter)로 찜 15행을 남겼다. 집계(Aggregate)는 업종 7개를 만들었다. 맨 위의 임시 테이블 조회(Table scan on `<temporary>`)는 집계 결과 7행을 읽는 단계이며, 원본 600만 행의 풀스캔(full scan)이 아니다.

`IGNORE INDEX`로 회원·날짜 인덱스만 조회에서 제외했다. 다른 인덱스는 사용할 수 있는 조건이다.

| 구성 | 중앙값(ms) |
|---|---:|
| 현재 인덱스 | 0.0756 |
| 회원·날짜 인덱스 제외 | 1,831 |

인덱스를 제외하자 원본 600만 행의 풀스캔이 선택됐다. 기존 인덱스를 유지할 근거를 확인했다.

### 2. 당일 광고 후보

후보 조회는 당일·서빙 가능 상태·미소진 조건과 위도·경도 범위를 함께 사용한다. 앱은 최대 반경 5km를 덮는 사각 범위를 SQL에 넘긴다. 후보를 받은 뒤 실제 거리와 나머지 조건을 처리한다.

기존 위치 인덱스가 이 범위를 줄이는지 데이터 영역의 중앙과 가장자리에서 비교했다.

| 구성 | 중앙(ms) | 가장자리(ms) |
|---|---:|---:|
| 현재 | 6.85 | 6.88 |
| 위치 인덱스 제외 | 6.82 | 6.90 |

중앙 위치의 실행 계획은 다음과 같았다.

```text
-> Filter: ((ac1_0.campaign_state = 'SERVABLE') and (ac1_0.sold_out_at is null) and (ac1_0.latitude between 37.51133398181377 and 37.60126601818623) and (ac1_0.longitude between 126.86524451449665 and 126.97875548550334))  (cost=7.33 rows=0.608) (actual time=0.0322..6.95 rows=10000 loops=1)
    -> Index lookup on ac1_0 using PRIMARY (business_date=DATE'2026-12-18')  (cost=7.33 rows=4928) (actual time=0.0296..5.03 rows=10000 loops=1)

```

위치 인덱스가 있어도 기본 키의 날짜 범위를 읽었다. 중앙에서는 1만 행을 모두 반환했고 가장자리에서는 6,710행을 반환했다. 위치 인덱스를 제외해도 같은 접근 경로여서 시간 차이가 작았다.

이번 조건에서는 제거 검토 대상이다. 다만 두 위치의 결과만으로 다른 위치와 데이터 분포에서도 불필요하다고 결정하지 않았다.

## 5. 추가할 인덱스가 있는지 확인했다

### 1. 광고 후보의 동등 조건을 앞에 두기

위치 범위 앞에 날짜·상태·소진 여부를 두면 범위를 더 줄일 수 있을 것으로 예상했다. 위도와 경도 중 어느 열을 앞에 두는지도 비교했다.

| 후보 | 중앙(ms) | 가장자리(ms) |
|---|---:|---:|
| 날짜·상태·소진 여부·위도·경도 | 7.01 | 6.64 |
| 날짜·상태·소진 여부·경도·위도 | 7.00 | 6.65 |

두 후보 모두 옵티마이저가 기본 키를 선택했다. 이번 데이터와 조회 범위에서는 인덱스를 추가할 이득을 확인하지 못했다.

### 2. 찜 조건을 날짜 범위 앞에 두기

기존 `(member_id, business_date)`는 기간 안의 기록을 읽은 뒤 찜 여부를 거른다. `(member_id, action, business_date)`로 바꾸면 회원과 찜 여부를 먼저 고정해 읽는 기록을 줄일 수 있을 것으로 예상했다.

추가 후보와 현재 구성을 별도로 교대 측정했다. 앞의 인덱스 제외 비교와는 측정 묶음이 다르다.

| 구성 | 읽은 기록 | 중앙값(ms) |
|---|---:|---:|
| 기존 회원·날짜 | 50행 | 0.1100 |
| 후보 회원·행동·날짜 | 15행 | 0.0725 |

추가 후보의 실행 계획은 다음과 같았다.

```text
-> Table scan on <temporary>  (actual time=0.0754..0.0761 rows=7 loops=1)
    -> Aggregate using temporary table  (actual time=0.0745..0.0745 rows=7 loops=1)
        -> Index range scan on sl1_0 using bench_wish_member_action_date over (member_id = 30012001 AND action = 'WISH' AND '2026-11-19' <= business_date <= '2026-12-18'), with index condition: ((sl1_0.`action` = 'WISH') and (sl1_0.member_id = 30012001) and (sl1_0.business_date between '2026-11-19' and '2026-12-18'))  (cost=19 rows=15) (actual time=0.0536..0.0562 rows=15 loops=1)
```

읽는 기록을 50행에서 15행으로 줄였고 중앙값은 0.0375ms 짧아졌다. 읽기 개선은 확인했지만 절감한 시간이 작다. 이번에는 쓰기 비용을 측정하지 않았으므로 인덱스 변경을 결정하지 않았다.

## 6. 정리

회원·프로필·필터는 기존 키가 조회 조건을 처리했다. 찜 업종의 회원·날짜 인덱스는 풀스캔을 막았고, 행동 조건을 앞에 둔 후보는 읽는 행을 더 줄였다. 광고 후보의 위치 인덱스와 추가 후보는 이번 범위에서 선택되지 않았다.

인덱스가 있다는 이유만으로 효과가 있다고 보지 않았다. 실제 쿼리에서 선택한 접근 경로와 읽은 행을 확인하고, 유지·제거·추가의 근거를 나눠 판단했다. 임시 후보는 측정 후 제거했다.

[실제 SQL](/assets/code/feed-query-index/queries.sql) · [실행 계획 원문](/assets/code/feed-query-index/explain-analyze.txt) · [추가 후보 원문](/assets/code/feed-query-index/additional.json) · [환경과 측정 절차](/assets/code/feed-query-index/protocol.json)
