---
title: "[Programmers] 42839번 - 소수 찾기 (Backtracking)"
date: 2026-01-19 14:18:49 +0900
categories: ["Coding Test", "Exhaustive search"]
tags: ["Backtracking"]
render_with_liquid: false
tistory_url: "https://devjohnpark.tistory.com/entry/Programmers-42839%EB%B2%88-%EC%86%8C%EC%88%98-%EC%B0%BE%EA%B8%B0-%EB%B0%B1%ED%8A%B8%EB%9E%98%ED%82%B9"
---

## 1. 문제 파악

1. 문제 링크: <https://school.programmers.co.kr/learn/courses/30/lessons/42839>
2. 문제 정의: n자리수애서 각 자리수의 조합으로 만드는 모든 소수를 판별해서 카운팅
3. 문제의 제약 파악 (입력값 크기, 상수 조건)
   - numbers는 길이 1 이상 7 이하인 문자열
   - numbers는 0~9까지 숫자만으로 이루어져 있습니다.
   - "013"은 0, 1, 3 숫자가 적힌 종이 조각이 흩어져있다는 의미

---

## 2. 문제 풀이

#### 1. 문제 접근

나는 문제를 다음의 4가지로 크게 나누었다.,

1. 모든 자리수의 조합 찾는 로직
2. 문자열을 숫자로 변환하는 로직
3. 소수 찾는 로직
4. 소수를 카운팅하는 로직

완전 탐색 문제란것은 알았지만, 곧바로 백트래킹으로 풀생각을 못했다.

아래와 같이 조합하는 경우의 수를 나열해보면서, 조합된 문자열이 다시 이전으로 돌아가서 다른 경로로 탐색하는 것이 효율적일것이라고 알아챘다. ex) 1 -> 17 -> 1 -> 11

```
171

# 1로 시작하는 조합 경우의 수
1
17
11
171
117

# 7로 시작하는 조합 경우의 수
7
71
71
711
711
```

#### 2. 입출력 케이스 도출 및 문제 풀이 도출 확인

엣지 케이스: [0, 1, 1]으로는 소수 [11, 101]를 만들 수 있습니다.

- 11과 011은 같은 숫자로 취급합니다.

문자를 숫자로 변환할때, 11과 011가 동일한 숫자로 변환되는지 확인해볼 필요가있다.

#### 3. 핵심 문제 풀이 도출(문제 의도 파악)

1. 탐색한 정점은 방문 표시를 해서 다시 못 탐색하도록 막아야 자리수 중복이 발생하지 않는다.
2. 특정 경로에 대해 탐색을 마쳤다면, 다른 경로에서 정점을 탐색하기 위해 방문 표시를 해제하여 원상복귀
3. 정점을 탐색할때마다 자리수의 조합을 업데이트에서 인자값으로 전달한다.

```java
private void backtracking(String cur, boolean[] visited, String numbers) {

    for (int i = 0; i < numbers.length(); i++) {
        if (!visited[i]) {
            visited[i] = true; 
            backtracking(cur + numbers.chatAt(i), visited, numbers);
            visited[i] = false;
        }
    }
}
```

1. 입력값이 171이라면, 71과 711이 겹칠수있다. 따라서 HashSet에 자리수 조합을 저장해서 중복을 제거한다.

   ```java
   private void backtracking(String cur, boolean[] visited, String numbers, HashSet<Integer> hashSet) {
    if(cur.length() != 0) {
        int num = toInt(cur);
        if (isPrime(num)) {
            hashSet.add(num);
        }
    }

    for (int i = 0; i < numbers.length(); i++) {
        if (!visited[i]) {
            visited[i] = true; 
            backtracking(cur + numbers.charAt(i), visited, numbers, hashSet);
            visited[i] = false;
        }
    }
   }
   ```
2. # 7로 시작하는 조합 경우의 수 7 71 71 711 711
3. 조합된 자리수를 숫자로 변환하고 소수인지 판별한다. ```java private int toInt(String str) { int num = 0; for (int i = 0; i < str.length(); i++) {} return num; }
4. num *= 10; num += str.charAt(i) - '0';

private boolean isPrime(int num) { if (num == 0 || num == 1) return false; for (int i = 2; i < num - 1; i++) { if (num % i == 0) return false; } return true; }

````java
#### 4. 코드 구현

```java
import java.util.*;

class Solution {
    public int solution(String numbers) {
        HashSet<Integer> hashSet = new HashSet<>();
        boolean[] visited = new boolean[numbers.length()];
        backtracking("", visited, numbers, hashSet);
        return hashSet.size();
    }

    private void backtracking(String cur, boolean[] visited, String numbers, HashSet<Integer> hashSet) {
        if(cur.length() != 0) {
            int num = toInt(cur);
            if (isPrime(num)) {
                hashSet.add(num);
            }
        }

        for (int i = 0; i < numbers.length(); i++) {
            if (!visited[i]) {
                visited[i] = true; 
                backtracking(cur + numbers.charAt(i), visited, numbers, hashSet);
                visited[i] = false;
            }
        }
    }

    private int toInt(String str) {
        int num = 0;
        for (int i = 0; i < str.length(); i++) {
            num *= 10;
            num += str.charAt(i) - '0';
        } 
        return num;
    }

    private boolean isPrime(int num) {
        if (num == 0 || num == 1) return false;
        for (int i = 2; i < num - 1; i++) {
            if (num % i == 0) return false;
        } 
        return true;
    }
}
````

#### 5. 복잡도

- 시간 복잡도
  1. 순열 생성 O(n x n!): numbers의 각 자리 숫자를 사용하여 만들 수 있는 모든 순열 생성 (n x n x n -1 x n -2 ...)
  2. 소수 판별 O(n): 생성된 각 숫자가 소수인지 확인
  3. 총 시간 복잡도: O(n^2 x n !) = O(n^2 x n !)
  4. n = 7, O(7^2 x 7!) = 49 × 5,040 = 250000 = 10^5 x 4 < 10^8 이므로 통과
- 공간 복잡도
  - 모든 자리수가 다른 경우에 조합은 n x n!개가 생겨서 HashSet에 O(n x n!) 만큼 저장 필요
  - 총 공간 복잡도: O(7 x 7!):
