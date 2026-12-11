---
title: "인덱스 원리와 기본 검색 (B+Tree, EXPLAIN)"
date: 2026-12-11 01:53:24 +0900
render_with_liquid: false
categories: [Database, RDB]
tags: [index, b+tree, explain, mysql]
description: "인덱스가 없으면 풀 테이블 스캔(Full Table Scan) 이 일어난다. 첫 행부터 마지막 행까지 하나씩 비교하므로 O(n) 이다. 데이터가 2배로 늘면 검색 시간도 약 2배로 늘어난다. 서비스가 잘될수록 느려지는 구조다."
thumbnail: /assets/img/posts/2026-12-11-인덱스-원리와-기본-검색-btree-explain/01_index_lookup.png
image: /assets/img/posts/2026-12-11-인덱스-원리와-기본-검색-btree-explain/01_index_lookup.png
---

## 1. 인덱스가 필요한 이유

- 인덱스가 없으면 **풀 테이블 스캔(Full Table Scan)** 이 일어난다. 첫 행부터 마지막 행까지 하나씩 비교하므로 **O(n)** 이다.
- 데이터가 2배로 늘면 검색 시간도 약 2배로 늘어난다. 서비스가 잘될수록 느려지는 구조다.
- 참고 수치(행당 1KB, SSD 기준, 환경에 따라 몇 배 이상 차이 날 수 있음)

| 건수 | 크기 | 예상 응답 |
|---|---|---|
| 100만 | 약 1GB | 0.2초 ~ 3초 |
| 1,000만 | 약 10GB | 2초 ~ 30초 |
| 1억 | 약 100GB | 20초 ~ 5분 |

- 실무 원칙
	- WHERE 절에 자주 쓰는 컬럼에는 인덱스를 만든다.
	- 실행 계획(EXPLAIN)으로 의도치 않은 풀 스캔이 없는지 확인한다.
	- 전체 스캔이 꼭 필요한 배치나 통계 작업은 사용자가 적은 새벽에 돌린다.

## 2. 인덱스란

- 책 뒤의 **찾아보기(색인)** 와 같다.
- 원본 테이블과 따로 존재하는 자료 구조이며, **(컬럼 값, 원본 행 위치)** 를 한 쌍으로 저장한다.
- 핵심은 **항상 정렬된 상태를 유지한다**는 점이다. 정렬되어 있으니 빠르게 찾을 수 있다.
- 검색 흐름: 인덱스 탐색 -> 행 위치 확인 -> 원본 테이블로 바로 이동

![item_name 인덱스로 원본 행 찾기](/assets/img/posts/2026-12-11-인덱스-원리와-기본-검색-btree-explain/01_index_lookup.png)

> `item_name` 인덱스에서 '게이밍 노트북'을 찾고, 저장된 위치(item_id 10)로 원본 테이블에 바로 접근한다.

- MySQL의 실제 구현
	- **클러스터 인덱스**: PK 기반이며 원본 데이터를 인덱스 안에 함께 보관한다.
	- **보조 인덱스**: PK 값을 보관하고, 그 PK로 클러스터 인덱스를 다시 조회한다.

## 3. 트리 자료 구조

### 이진 탐색 트리

- 왼쪽 자식은 작은 값, 오른쪽 자식은 큰 값이다. **입력할 때 정렬된 위치에 저장한다.**

![10, 5, 15, 1, 6, 11, 16 순서로 입력한 이진 탐색 트리](/assets/img/posts/2026-12-11-인덱스-원리와-기본-검색-btree-explain/02_bst.png)

### 검색: O(log n)

- 비교할 때마다 남은 데이터의 절반을 버린다.

![35 검색 과정](/assets/img/posts/2026-12-11-인덱스-원리와-기본-검색-btree-explain/03_bst_search.png)

> 15개 데이터에서 35를 찾는 데 4번만 비교한다 (20 -> 40 -> 30 -> 35).

- 1,024건은 10번, 100만 건은 약 20번, 1억 건은 약 27번 비교하면 찾는다.
- 이것이 가능한 이유는 데이터를 **정렬된 상태로 보관**하기 때문이다.

### 순회

- **중위 순회**(왼쪽 -> 자신 -> 오른쪽)를 하면 오름차순으로 읽힌다. 오른쪽부터 순회하면 내림차순이다.

![중위 순회](/assets/img/posts/2026-12-11-인덱스-원리와-기본-검색-btree-explain/04_inorder.png)

> 출력 순서: 1, 5, 6, 10, 11, 15, 16

### 밸런스 트리

- 정렬된 순서(1, 5, 6, 10, 15)로 입력하면 트리가 한쪽으로 치우쳐 최악의 경우 **O(n)** 이 된다. 풀 테이블 스캔과 같다.

![한쪽으로 치우친 트리](/assets/img/posts/2026-12-11-인덱스-원리와-기본-검색-btree-explain/05_skewed_tree.png)

- 균형을 동적으로 다시 맞추는 트리를 **밸런스 트리**라 한다. 최악의 경우에도 O(log n)을 보장한다.

![6을 기준으로 균형을 맞춘 트리](/assets/img/posts/2026-12-11-인덱스-원리와-기본-검색-btree-explain/06_balanced_tree.png)

### 실제 DB는 B-Tree

- 대부분의 RDB는 **B-Tree(또는 B+Tree)** 를 쓴다. 밸런스 트리의 한 종류다.
- 한 노드에 여러 키와 여러 자식을 둘 수 있어 **디스크 I/O 횟수를 크게 줄인다**.

![B-Tree 구조](/assets/img/posts/2026-12-11-인덱스-원리와-기본-검색-btree-explain/11_btree.png)

- B-Tree는 루트, 내부 노드에도 키와 함께 **행 데이터**를 둔다. 리프끼리는 연결되어 있지 않다.
- 그래서 범위를 읽으려면 리프와 부모 노드를 위아래로 오르내려야 한다.
- InnoDB는 이를 개선한 **B+Tree**를 쓴다. 차이는 아래 보충 절에서 본다.

### 보충: InnoDB의 B+Tree

> 강의에서는 "성능 최적화 강의에서 다룬다"며 넘어간 부분이다. MySQL(InnoDB)에서 실제로 어떻게 생겼는지만 그림으로 덧붙인다.

- InnoDB 인덱스는 **B+Tree**다. 노드 하나가 페이지 하나(기본 16KB)다.
- 루트와 내부 페이지에는 **키와 자식 페이지 위치만** 있고, 데이터는 **리프 페이지에만** 있다.
- 리프 페이지끼리 양옆으로 연결되어 있어 범위 검색과 정렬 순서 읽기는 리프만 따라가면 된다.

![InnoDB 클러스터 인덱스 B+Tree](/assets/img/posts/2026-12-11-인덱스-원리와-기본-검색-btree-explain/09_innodb_clustered_index.png)

> **클러스터 인덱스**(PK 기준): 리프에 행 전체가 들어 있다. 테이블 자체가 이 인덱스다.

![보조 인덱스에서 클러스터 인덱스로 이어지는 조회](/assets/img/posts/2026-12-11-인덱스-원리와-기본-검색-btree-explain/10_innodb_secondary_lookup.png)

> **보조 인덱스**: 리프에 (인덱스 컬럼 값, PK)만 있다. `price = 80000`으로 PK 3을 찾고, 클러스터 인덱스를 한 번 더 탐색해 행 전체를 읽는다.

### 보충: 왜 B+Tree를 쓰는가

DB 데이터는 **디스크**에 있고, 디스크는 메모리보다 훨씬 느리다. 그래서 인덱스는 **디스크를 읽는 횟수를 최소로 만드는 구조**여야 하고, 그 목적에 가장 잘 맞는 것이 B+Tree다.

#### (1) 이진 탐색 트리 대신: 트리 높이가 낮다

| | 이진 탐색 트리 | B+Tree (InnoDB) |
|---|---|---|
| 노드 하나에 든 키 | 1개, 자식 2개 | 수백 개, 자식 수백 개 |
| 100만 건일 때 높이 | 약 20 | 3 정도 |
| 디스크 읽기 횟수 | 약 20번 | 3~4번 |

- DB는 디스크를 **페이지(16KB) 단위**로 읽는다. 한 번 읽을 때 키 하나만 가져오면 낭비다.
- B+Tree는 노드 하나를 페이지 하나에 맞추고 키를 수백 개 넣는다. 한 번 읽을 때마다 후보가 1/2이 아니라 **1/수백**으로 줄어든다.
- O(log n)은 같지만 로그의 밑이 2가 아니라 수백이다. 1억 건도 3~4단이면 충분하다.
- 밸런스 트리라서 입력 순서와 상관없이 한쪽으로 치우치지 않는다 (앞에서 본 O(n) 최악 사례가 생기지 않음).

#### (2) 그냥 B-Tree 대신: 데이터를 리프에만 둔다

B-Tree는 내부 노드에도 데이터를 두고, B+Tree는 **리프에만** 둔다.

- 내부 노드에 행 데이터가 없으니 한 페이지에 키가 더 많이 들어가고, 그만큼 트리가 더 낮아진다.
- 리프끼리 연결되어 있다 (위 그림의 `↔`). `price BETWEEN 50000 AND 100000`이라면 시작점까지만 트리를 내려가고, 그다음은 **리프를 옆으로 따라 읽기만** 하면 된다.
- B-Tree였다면 범위를 읽는 동안 트리를 위아래로 오르내려야 한다 (위 B-Tree 그림).
- 뒤에서 볼 `type: range`, filesort 없는 `ORDER BY`, `Backward index scan`이 모두 이 연결 덕분에 가능하다.

#### (3) 해시 인덱스 대신: 정렬을 유지한다

해시는 `=` 검색이면 O(1)로 더 빠르다. 하지만 값을 흩어서 저장하기 때문에 다음이 모두 안 된다.

- 범위 검색: `>`, `<`, `BETWEEN`
- 접두어 검색: `LIKE '게이밍%'`
- 정렬: `ORDER BY`
- 복합 인덱스의 왼쪽 접두어 활용

실제 쿼리에는 이런 조건이 아주 많다. 그래서 `=`에서 조금 느리더라도 **모든 경우에 두루 쓸 수 있는 B+Tree**를 기본으로 쓴다.

#### 정리

| 요구          | B+Tree의 해결 방식            |
| ----------- | ------------------------ |
| 디스크 읽기를 적게  | 노드 = 페이지, 키 수백 개, 높이 3~4 |
| 최악의 경우도 빠르게 | 밸런스 트리라서 항상 O(log n)     |
| 범위 검색, 정렬   | 리프에만 데이터, 리프끼리 연결        |
| 다양한 조건 지원   | 정렬된 상태를 유지 (해시는 불가)      |

> 결국 강의의 핵심인 **"인덱스는 정렬된 상태를 유지한다"** 를 디스크 위에서 가장 효율적으로 구현한 구조가 B+Tree다.

## 4. 인덱스 생성, 조회, 삭제

```sql
CREATE INDEX idx_items_item_name ON items (item_name);  -- 생성
SHOW INDEX FROM items;                                  -- 조회
DROP INDEX idx_items_item_name ON items;                -- 삭제
```

- 이름 규칙은 보통 `idx_테이블명_컬럼명` 을 쓴다.
- **MySQL은 PRIMARY KEY, FOREIGN KEY, UNIQUE 제약조건에 인덱스를 자동으로 만든다.**
	- PRIMARY KEY에 인덱스가 붙는 이유: 가장 흔한 조회인 PK 조회와 PK 범위 조회를 가장 빠르게 만들기 위해서다.
	- FOREIGN KEY에 인덱스가 붙는 이유: 부모 행을 지우거나 바꿀 때 참조하는 자식 행이 있는지 풀 스캔 없이 확인하기 위해서다.
	- UNIQUE에 인덱스가 붙는 이유: INSERT나 UPDATE 때마다 중복 검사를 빠르게 하기 위해서다.
- SHOW INDEX 주요 항목
	- `Non_unique`: 1이면 중복 허용, 0이면 고유 인덱스
	- `Cardinality`: 고유 값 개수의 추정치이며 높을수록 중복이 적어 인덱스 효율이 좋다.

### MySQL vs PostgreSQL

MySQL(InnoDB)은 테이블 자체를 PK 기준 B+Tree(클러스터 인덱스)로 저장한다. PostgreSQL은 그렇지 않다. 이 저장 구조 차이가 두 DB의 장단점으로 이어진다.

#### 저장 구조 차이

| | MySQL (InnoDB) | PostgreSQL |
|---|---|---|
| 테이블 저장 | PK 순서로 정렬된 B+Tree (클러스터 인덱스) | 힙: 순서 없이 빈자리에 저장 |
| 보조 인덱스가 가리키는 것 | PK 값 | 행의 물리 주소 |
| UPDATE 방식 | 제자리에서 수정 | 새 버전 행을 새로 쓰고, 옛 버전은 VACUUM이 청소 |

#### 장단점

| 작업                    | 유리한 쪽      | 이유                                       |
| --------------------- | ---------- | ---------------------------------------- |
| PK 조회, PK 범위 조회·정렬    | MySQL      | 트리 한 번에 행 도착, 행이 붙어 있어 순차 읽기             |
| 보조 인덱스 조회             | PostgreSQL | MySQL은 보조 인덱스 → PK 트리, 두 번 탐색            |
| 랜덤 PK(UUID v4) INSERT | PostgreSQL | MySQL은 행이 트리 중간에 끼어들어 page split         |
| 인덱스 많은 테이블의 잦은 UPDATE | MySQL      | PostgreSQL은 행 주소가 바뀌어 인덱스 전부를 갱신 (쓰기 증폭) |

- 사례: Uber는 2016년에 PostgreSQL의 UPDATE 쓰기 증폭(복제 트래픽 증가 포함)을 주된 이유로 꼽으며 MySQL로 옮겼다.
- 그래서 MySQL은 **PK를 작고 증가하는 값**(`AUTO_INCREMENT`)으로 설계하는 것이 중요하다.
	- 증가하는 PK는 항상 트리 맨 오른쪽에 붙어 page split이 거의 없다.
	- 보조 인덱스마다 PK를 들고 있으니 PK가 작을수록 모든 인덱스가 작아진다.
- PK가 없으면 InnoDB는 첫 `NOT NULL UNIQUE` 컬럼을 쓰고, 그것도 없으면 숨겨진 6바이트 `DB_ROW_ID`를 만들어 클러스터 인덱스로 쓴다.

### EXPLAIN 읽는 법

| 항목              | 의미                                               |
| --------------- | ------------------------------------------------ |
| `type`          | 접근 방식. `ALL`은 풀 스캔, `ref`는 동등 비교, `range`는 범위 검색 |
| `possible_keys` | 사용할 수 있는 인덱스 후보                                  |
| `key`           | 실제로 사용한 인덱스 (NULL이면 미사용)                         |
| `rows`          | 읽을 것으로 예측한 행 수 (통계 기반 추정치)                       |
| `filtered`      | 읽은 행 중 조건을 만족할 것으로 예측한 비율                        |
| `Extra`         | 추가 정보 (아래 표 참고)                                  |

- 옵티마이저는 인덱스가 있어도 풀 스캔이 더 빠르다고 판단하면 인덱스를 쓰지 않는다. 데이터가 적을 때 특히 그렇다.
- `FORCE INDEX` 로 강제할 수 있지만 옵티마이저의 선택을 막으므로 실무에서는 권장하지 않는다.

#### 자주 나오는 `Extra` 값

| 값                          | 뜻                                        | 좋고 나쁨                   |
| -------------------------- | ---------------------------------------- | ----------------------- |
| `NULL` (비어 있음)             | 추가 작업 없이 인덱스로 찾은 행을 그대로 읽음               | 좋음                      |
| `Using where`              | 읽어 온 행을 WHERE 조건으로 다시 거름                 | `type: ALL` 과 같이 나오면 나쁨 |
| `Using index condition`    | 인덱스 단계에서 조건을 먼저 거른 뒤 테이블에 접근             | 보통                      |
| `Using index`              | 테이블에 가지 않고 인덱스만 읽고 끝냄 (커버링 인덱스)          | 아주 좋음                   |
| `Using where; Using index` | 인덱스만 읽으면서 인덱스 안에서 조건을 거름                 | 아주 좋음                   |
| `Using filesort`           | 인덱스 순서를 쓰지 못해 결과를 따로 정렬함                 | 데이터가 많으면 나쁨             |
| `Backward index scan`      | 인덱스를 거꾸로 읽어 DESC 정렬을 처리함                 | 좋음 (정렬 작업 없음)           |
| `Using temporary`          | 중간 결과를 임시 테이블에 담음 (GROUP BY, DISTINCT 등) | 데이터가 많으면 나쁨             |


## 5. 인덱스가 쓰이는 세 가지 상황

### (1) 동등 비교 `=`

```sql
EXPLAIN SELECT * FROM items WHERE item_name = '게이밍 노트북';
```

| 상태     | type | key                 | rows | Extra       |
| ------ | ---- | ------------------- | ---- | ----------- |
| 인덱스 없음 | ALL  | NULL                | 25   | Using where |
| 인덱스 있음 | ref  | idx_items_item_name | 1    | NULL        |

### (2) 범위 검색 `BETWEEN`, `>`, `<`

```sql
EXPLAIN SELECT * FROM items WHERE price BETWEEN 50000 AND 100000;
```

| 상태     | type  | key             | rows | Extra                 |
| ------ | ----- | --------------- | ---- | --------------------- |
| 인덱스 없음 | ALL   | NULL            | 25   | Using where           |
| 인덱스 있음 | range | idx_items_price | 5    | Using index condition |

![price 인덱스 범위 검색](/assets/img/posts/2026-12-11-인덱스-원리와-기본-검색-btree-explain/07_range_scan.png)

> 1. 50000 이상인 첫 위치를 이진 탐색으로 찾는다 (60000).
> 2. 다음 행으로 넘어가며 100000 초과인지 확인한다 (70000, 80000, 90000, 95000).
> 3. 100000 초과(120000)를 만나면 종료한다.

- 결과가 인덱스 키(price) 순서로 나올 수 있지만 **보장되지는 않는다**. 정렬이 필요하면 `ORDER BY` 를 명시한다.

### (3) LIKE 검색

| 조건 | 인덱스 사용 |
|---|---|
| `LIKE '게이밍%'` | O (range) |
| `LIKE '%게이밍'` | X (ALL) |
| `LIKE '%게이밍%'` | X (ALL) |

![LIKE '게이밍%' 범위 검색](/assets/img/posts/2026-12-11-인덱스-원리와-기본-검색-btree-explain/08_like_scan.png)

> '게이밍'으로 시작하는 첫 위치를 찾고, '게이밍'으로 시작하지 않는 값이 나올 때까지만 읽는다. 국어사전에서 '게'로 시작하는 단어를 찾는 원리와 같다.

- `%` 가 앞에 오면 시작점을 정할 수 없어 정렬된 인덱스를 쓸 수 없다.
- 포함 검색이 필요하면 **전문 검색(Full-Text Search)** 의 `MATCH ... AGAINST` 를 쓴다.

## 6. 인덱스와 정렬

- `ORDER BY` 가 인덱스를 못 쓰면 `Extra: Using filesort` 가 나온다. 별도로 정렬하는 무거운 작업이다 (이름과 달리 파일 시스템과는 무관하다).

```sql
EXPLAIN SELECT * FROM items ORDER BY stock_quantity;
-- type=ALL, Extra=Using filesort
```

- WHERE 조건과 ORDER BY 기준이 같은 인덱스를 쓰면 **filesort 없이** 인덱스를 순서대로 읽기만 하면 된다.

```sql
EXPLAIN SELECT * FROM items WHERE price BETWEEN 50000 AND 100000 ORDER BY price;
-- type=range, Extra=Using index condition (filesort 없음)
```

- **내림차순(`DESC`)**: 단일 컬럼 인덱스는 거꾸로 읽어서 해결한다 -> `Backward index scan`
	- 하드웨어의 미리 읽기(prefetching) 때문에 정방향이 아주 조금 더 빠르지만, 실무에서는 무시해도 되는 수준이다.
- **내림차순 인덱스** (MySQL 8.0부터 정식 지원)

```sql
CREATE INDEX idx_items_price_desc ON items (price DESC);
```

- 정렬 방향이 쿼리와 일치하므로 정방향 스캔만 하면 된다. `Backward index scan`이 사라진다.
- `ORDER BY category ASC, registered_date DESC` 처럼 방향이 섞인 **복합 인덱스**에서 진가가 나온다.

| 인덱스        | 쿼리                      | Extra                                      |
| ---------- | ----------------------- | ------------------------------------------ |
| 없음         | ORDER BY stock_quantity | Using filesort                             |
| price ASC  | ORDER BY price          | Using index condition                      |
| price ASC  | ORDER BY price DESC     | Using index condition; Backward index scan |
| price DESC | ORDER BY price DESC     | Using index condition                      |

## 7. 한 줄 요약

> 인덱스는 **정렬된 (값, 위치) 쌍**을 B-Tree로 관리해서 검색을 O(n)에서 O(log n)으로 줄이고, `=`, 범위, 앞부분이 고정된 LIKE, ORDER BY 에 쓰인다. 실제로 쓰이는지는 항상 **EXPLAIN의 type, key, Extra** 로 확인한다.

## 참고

- [김영한, 실전 데이터베이스 - 기본편 (인프런)](https://www.inflearn.com/course/김영한-실전-데이터베이스-기본편) 8장
