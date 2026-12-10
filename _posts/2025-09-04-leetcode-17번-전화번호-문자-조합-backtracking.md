---
title: "[Leetcode] 17번 - 전화번호 문자 조합 (Backtracking)"
date: 2025-09-04 10:29:37 +0900
categories: ["Coding Test", "Exhaustive search"]
tags: ["Backtracking", "dfs", "graph"]
render_with_liquid: false
tistory_url: "https://devjohnpark.tistory.com/entry/Leetcode-17%EB%B2%88-%EC%A0%84%ED%99%94%EB%B2%88%ED%98%B8-%EB%AC%B8%EC%9E%90-%EC%A1%B0%ED%95%A9"
---

## 1. 문제 파악

1. 문제 링크: <https://leetcode.com/problems/letter-combinations-of-a-phone-number/>
2. 문제 정의: 주어진 문자열 digits의 문자와 매칭되는 String 문자열을 digits의 길이만큼 조합한 문자열을 반환해라.
3. 문제의 제약 파악 (입력값 크기, 상수 조건)
   - 0 <= digits.length <= 4
   - 총 입력크기: digit에 매칭되는 문자열이 최대 길이 ^ digits의 길이 = 4^4

---

## 2. 문제 풀이

#### 1. 핵심 문제 풀이 도출(문제 의도 파악)

- 입력: digits = "23"
- 출력: ["ad","ae","af","bd","be","bf","cd","ce","cf"]

위의 예시를 보면, 문자열 digits길이만큼 각 숫자가 가질 수 있는 문자 조합을 전부 나열해야한다. 그러므로 문자열 digits길이만큼 문자 조합이 가능한 모든 경로를 탐색해야한다. 이때, 문자 경로를 DFS로 탐색하면서 문자를 추가해서 문자열을 만들수있다.

```
      a   b   c
     /|\ /|\ /|\
  d e f d e f d e f
```

DFS로 digits의 문자열간의 문자를 병합하면서 순회할수있다. Ex) "ad"(a->d), "ae"(a->e), "af"(a->f), "bd"(b->d), "be"(b->e), "bf"(b->f), ...

문자열 digits 길이만큼 문자를 추가해서 조합했다면, 더이상 dfs 탐색을 수행하지 않아도된다. 이럴때 문자열 digits 길이만큼 문자를 추가해서 조합했다면, 백트래킹 알고리즘을 통해 이후 경로를 더이상 가지않고 되돌아가서 다른 해를 탐색하는 방법이 있다.

문자를 노드로 치면 깊이 우선 탐색을 하면서 문자를 StringBui

lder에 추가하면서 digits.length에 도달한 문자열을 생성하고 반환 리스트에 추가하면된다.

단, 자식 끝노드 까지 탐색후 다시 올라가서 형제 서브 트리를 탐색해야하므로 깊이 우선 탐색 후에 StringBuilder의 문자를 한개씩 제거해줘야한다. 예를들어, "ab"(a->b)가 성립된 이후에 "ae"(a->e)로 가야하므로 그전에 "a"로 만들어야한다.

#### 2. 입출력 케이스 도출 및 문제 풀이 도출 확인

- 엣지 케이스
  - Input: digits = ""
  - Output: []

#### 

#### 3. 코드 구현

```java
// 문제 정의: 문자열 digits에서 매핑되는 문자열의 조합을 구해라. 단, 문자열 조합의 길이는 digits의 길이만큼이다.
// 시간 복잡도: 문자간의 조합이므로 digits.length ^ digit 최대 문자열 길이 = 4^4이다.
// 문제 풀이:
// 문자를 노드로 치면, 깊이 우선 탐색을 하면서 문자를 StringBuilder에 추가하면서 digits.length에 도달한 문자열을 생성하고 반환 리스트에 추가하면된다.
// 단, 자식 끝노드 까지 탐색후 다시 올라가서 형제 서브 트리를 탐색해야하므로 깊이 우선 탐색 후에 StringBuilder의 문자를 한개씩 제거해줘야한다.
class Solution {
    public List<String> letterCombinations(String digits) {
        List<String> ans = new ArrayList<>();
        if (digits == null || digits.isEmpty()) return ans;
        HashMap<Character, String> digitToLetters = new HashMap<>(); // 인덱스 2부터 시작하므로 편리하게 해시맵으로 매핑된 문자열을 생성
        digitToLetters.put('2', "abc");
        digitToLetters.put('3', "def");
        digitToLetters.put('4', "ghi");
        digitToLetters.put('5', "jkl");
        digitToLetters.put('6', "mno");
        digitToLetters.put('7', "pqrs");
        digitToLetters.put('8', "tuv");
        digitToLetters.put('9', "wxyz");
        backtracking(digits, 0, new StringBuilder(), ans, digitToLetters);
        return ans;
    }

    // backtracking 재귀 메서드
    // "23"일때 두번을 반복했다고 인지해야한다. 따라서 깊이(depth)를 0부터 시작해서 digits.length이면 멈춘다.
    private void backtracking(String digits, int depth, StringBuilder path, List<String> ans, Map<Character, String> digitToLetters) {
        // 재귀 호출 종료 조건
        if (depth == digits.length()) {
            ans.add(path.toString());
            return;
        }

        // 현재 숫자에 매핑된 문자열 가져오기
        String letters = digitToLetters.get(digits.charAt(depth)); // "abc" = digitToLetters.get(2)

        // digits와 매핑되는 문자열을 순회하면서 문자 하나당, 깊이 탐색 재귀 호출로 다음 인덱스를 호출
        for (int i = 0; i < letters.length(); i++) {
            path.append(letters.charAt(i)); // 탐색 전 문자 추가 -> 경로 확장: "ad"(a->d), "ae"(a->e), "af"(a->f), "bd"(b->d), "be"(b->e), "bf"(b->f), ...
            backtracking(digits, depth + 1, path, ans, digitToLetters); // 문자 경로에 추가후에 깊이 탐색 
            path.deleteCharAt(path.length() - 1); // 탐색 후 문자 삭제 -> 경로 되돌리기: "ab"(a->d) -> "a" -> "ae"(a -> e) ...
        }
    }
}
```

#### 4. 복잡도

- 시간 복잡도
  - 최악 그래프 탐색: O(4^4)
- 공간 복잡도
  - 최악 반환 리스트: O(4^4)
