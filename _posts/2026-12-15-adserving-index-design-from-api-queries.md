---
title: "광고 서빙 인덱스 설계: 핵심 API의 쿼리에서 출발하기"
date: 2026-12-15 00:00:00 +0900
render_with_liquid: false
categories: [Database, RDB]
tags: [mysql, index, explain-analyze, performance, lunchcatch]
description: "피드·노출·스와이프의 실제 SQL과 실행 계획을 확인하고, 인덱스를 추가할 근거가 있는지 판단한 과정이다."
---

인덱스를 설계하려면 테이블보다 **API가 실행하는 쿼리를 먼저 확인해야 한다.** 런치캐치의 광고 서빙에서 피드·노출·스와이프 경로를 따라 SQL을 수집하고, 기존 인덱스로 충분한지 확인했다.

이번 읽기 측정에서는 인덱스를 추가할 근거를 찾지 못했다. 어떤 조회를 확인했고 왜 그렇게 판단했는지 정리한다.

## 1. API에서 쿼리를 찾는다

| API | 요청 중 읽기 | 요청으로 생기는 쓰기 |
|---|---|---|
| 피드 조회 | 회원·후보·필터·30일 찜을 캐시가 없거나 만료됐을 때 읽는다 | 응답 뒤 서빙 로그와 첫 접속 위치를 저장한다 |
| 노출 수집 | Valkey의 serve 기록과 메모리의 후보로 판정한다. 후보 캐시를 갱신할 때 DB를 읽는다 | 응답 뒤 노출을 묶어 저장한다. 같은 트랜잭션에서 저장 키를 조회하고, 릴레이가 나중에 정산으로 넘긴다 |
| 스와이프 | 중복 확인과 당일 후보를 읽는다. WISH면 찜도 저장한 뒤 다시 읽는다 | WISH/PASS를 저장한다. WISH는 찜 저장·중복 처리까지 포함한다 |

피드 목표는 초당 50건이고 노출은 카드 수에 따라 최대 초당 500건이다. 이 숫자가 그대로 DB 쿼리 수는 아니다. 캐시 상태와 묶음 크기에 따라 달라진다. 스와이프의 요청량과 WISH 비율도 이 숫자로부터 임의로 계산하지 않았다.

회원 정보는 다른 도메인의 공개 계약으로 읽는다. 이번 인덱스 검토는 광고 서빙이 소유한 테이블에 한정했다.

## 2. 실제 SQL을 확인한다

애플리케이션을 호출하고 ORM·JDBC 로그에서 SQL을 수집했다. 피드는 카드 10개를 반환하는지, 스와이프는 최초 요청에 `applied=true`, 같은 카드의 재요청에 `false`인지도 확인했다.

예를 들어 스와이프 중복 확인은 다음 SQL이었다. 임의의 `SELECT ... LIMIT 1`로 바꾸지 않고 실제 쿼리로 측정했다.

```sql
SELECT count(*) FROM swipe_log sl1_0
WHERE (sl1_0.member_id, sl1_0.serve_id)=(?, ?);
```

확인한 조회와 인덱스는 다음과 같다. **실제 선택은 EXPLAIN으로 확인했고, `possible_keys`를 새 인덱스 추천 목록으로 해석하지 않았다.**

| 조회 | 사용하는 인덱스 |
|---|---|
| 당일 후보 전체·단건 | `ad_candidate` PK `(business_date, campaign_id)` |
| 회원 필터 | `feed_filter` PK `(member_id)` |
| 회원 업종 목록 | `feed_filter_category` PK `(member_id, category_code)` |
| 회원의 최근 30일 찜 업종 집계 | `idx_swipe_member_date (member_id, business_date)` |
| 저장한 노출 키 묶음 조회 | `impression_log` PK `(serve_id, member_id)` |
| 스와이프 중복 확인 | `swipe_log` PK `(serve_id, member_id)` |
| WISH 후 찜 재조회 | `uk_wishlist_member_campaign (member_id, campaign_id)` |

## 3. 운영 규모의 일부를 재현해 실행 계획을 읽는다

MySQL 8.4.11에 CPU 2개·메모리 1GiB를 제한하고 버퍼 풀은 128MiB로 설정했다. 회원 12만 명, 가게 1만 개, 로그마다 하루 60만 행씩 30일분을 넣었다. 당일 광고 후보 1만 개는 프로젝트의 실제 준비 배치로 적재했다.

앱을 멈춘 뒤 쿼리 하나를 순서대로 3번 실행했다. 동시에 3개를 실행한 시험은 아니다. 아래 시간은 EXPLAIN ANALYZE의 최상위 단계 완료 시간이다. 앞선 조회가 캐시를 데운 조건이며 API 응답 시간과 다르다.

### 당일 후보는 PK의 앞 열로 읽는다

실제 쿼리는 후보의 정해진 열 목록을 조회한다. 본문의 `...`는 SELECT 열 목록만 줄인 표시이며, 그대로 실행하는 명령은 아니다. 실행 가능한 전체 SQL은 글 끝에 첨부했다.

```sql
EXPLAIN ANALYZE
SELECT ac1_0.business_date, ac1_0.campaign_id, ...
FROM ad_candidate ac1_0
WHERE ac1_0.business_date='2026-12-15';
```

아래는 첫 실행의 생략 없는 계획이다.

```text
-> Index lookup on ac1_0 using PRIMARY (business_date=DATE'2026-12-15')  (cost=1014 rows=9856) (actual time=0.0727..5.21 rows=10000 loops=1)
```

`business_date`가 PK의 앞 열이므로 그날 후보 10,000개를 읽는다. 위치와 상태는 메모리에서 거른다. SQL에 없는 위치 조건을 이유로 공간 인덱스를 더할 근거는 없다.

### 1,800만 행에서 회원의 152행으로 범위를 줄인다

피드는 찜 캐시가 없을 때 다음 집계를 실행한다.

```sql
EXPLAIN ANALYZE
SELECT sl1_0.category_code, count(*) FROM swipe_log sl1_0
WHERE sl1_0.member_id=30012001
  AND sl1_0.business_date BETWEEN '2026-11-16' AND '2026-12-15'
  AND sl1_0.action='WISH'
GROUP BY sl1_0.category_code;
```

<details markdown="1">
<summary>첫 실행의 EXPLAIN ANALYZE 원문</summary>

```text
-> Table scan on <temporary>  (actual time=0.812..0.812 rows=7 loops=1)
    -> Aggregate using temporary table  (actual time=0.804..0.804 rows=7 loops=1)
        -> Filter: (sl1_0.`action` = 'WISH')  (cost=181 rows=15.2) (actual time=0.182..0.695 rows=46 loops=1)
            -> Index range scan on sl1_0 using idx_swipe_member_date over (member_id = 30012001 AND '2026-11-16' <= business_date <= '2026-12-15'), with index condition: ((sl1_0.member_id = 30012001) and (sl1_0.business_date between '2026-11-16' and '2026-12-15'))  (cost=181 rows=152) (actual time=0.17..0.657 rows=152 loops=1)
```

</details>

실행 계획은 들여쓰기가 가장 깊은 아래 단계부터 읽는다. 위 단계는 아래 단계가 반환한 행을 받아 처리한다.

1. **범위 조회(Index range scan):** 회원·날짜 조건으로 152행을 읽는다.
2. **필터(Filter):** WISH인 46행을 남긴다.
3. **집계(Aggregate using temporary table):** 업종별로 묶어 임시 테이블에 7행을 만든다.
4. **결과 조회(Table scan on `<temporary>`):** 임시 테이블의 7행을 반환한다.

마지막 단계는 집계 결과를 읽는다. 원본 로그 1,800만 행의 풀스캔(full scan)이 아니다.

각 단계는 행을 전달받으며 처리할 수 있다. 상위 단계의 시간에는 하위 단계의 처리 시간도 포함되므로 시간을 모두 더하지 않는다.

## 4. 시간과 읽는 범위를 함께 판단한다

| 조회 | 1회 / 2회 / 3회 (ms) |
|---|---:|
| 당일 후보 10,000개 | 5.210 / 5.230 / 5.320 |
| 회원의 30일 찜 업종 | 0.812 / 0.279 / 0.282 |
| 저장한 노출 키 10개 | 0.0540 / 0.0390 / 0.0442 |
| 저장한 노출 키 500개 | 0.859 / 0.771 / 0.779 |

다른 단건 조회도 PK나 유일 인덱스로 처리됐다. 실행 전에 행을 찾는 계획에서 나온 아주 작은 시간 차이는 개선 근거로 쓰지 않았다.

찜 업종 조회에 `(action, category_code)`를 더하면 커버링 조회를 기대할 수 있다. 하지만 현재 범위는 152행이고 반복 조회도 짧다. 이 읽기 이득을 위해 **모든 스와이프 삽입에서 더 큰 인덱스를 유지할 이유가 있는지**부터 따져야 한다. 이번 결과만으로 확장하지 않았다.

노출의 일별 집계를 빠르게 하는 인덱스도 API가 직접 읽는 조건과 구분했다. 집계가 빨라졌다는 이유만으로 노출 수집 API가 빨라졌다고 결론 내릴 수 없다.

또한 API가 직접 읽지 않는 인덱스도 바로 제거하지 않는다. `serve_log`의 날짜 인덱스는 만료 삭제에 사용한다. 변경할 후보가 생기면 해당 인덱스를 공유하는 릴레이·집계·만료 삭제도 함께 확인해야 한다.

## 5. 이번에 내린 결정

**현재 읽기 결과로는 기존 인덱스를 유지한다.** 후보가 필요하면 API의 실제 쿼리에서 비용을 찾고, 기대하는 읽기 이득과 쓰기·공간 비용을 비교한다.

이번 시험은 반복 SQL 조회에 한정한다. 30일 데이터와 제한된 회원 분포를 사용했고, 500개 키는 과거에 저장된 행을 읽었다. 실제 저장 직후의 캐시 상태나 13개월 보관 규모를 그대로 대표하지 않는다. 동시 요청의 API p99·쓰기 지연·유실은 검증하지 않았으므로 운영 성능 개선으로 주장하지 않는다.

실행 가능한 SQL과 측정 원문은 다음에 첨부한다.

- [측정한 전체 SQL](/assets/code/adserving-index-design/actual-queries.sql)
- [조회별 3회 EXPLAIN ANALYZE 원문](/assets/code/adserving-index-design/explain-analyze.txt)
- [전체 반복 측정값](/assets/code/adserving-index-design/measurements.json)
