---
title: "[LeetCode] 3번 – 중복 없는 가장 긴 부분 문자열 (Java, 슬라이딩 윈도우 풀이)"
date: 2025-06-25 15:50:14 +0900
categories: ["Coding Test", "String"]
tags: ["HashMap", "LeetCode", "String", "sliding window"]
render_with_liquid: false
tistory_url: "https://devjohnpark.tistory.com/entry/LeetCode-3%EB%B2%88-%E2%80%93-%EC%A4%91%EB%B3%B5-%EC%97%86%EB%8A%94-%EA%B0%80%EC%9E%A5-%EA%B8%B4-%EB%B6%80%EB%B6%84-%EB%AC%B8%EC%9E%90%EC%97%B4-Java-%EC%8A%AC%EB%9D%BC%EC%9D%B4%EB%94%A9-%EC%9C%88%EB%8F%84%EC%9A%B0-%ED%92%80%EC%9D%B4"
---

## 1. 문제 파악

해당 문제 유형은 단순히 구현이나 자료구조와 알고리즘을 아는 것보다 **동작을 추상화해서 수식 또는 알고리즘으로 모델링**하는 것이 핵심이다.

1. 문제 링크: <https://leetcode.com/problems/longest-substring-without-repeating-characters>
2. 문제 정의:
   1. 주어진 문자열의 substring에서 알파벳이 중복되지 않는 문자열 찾기
   2. 중복되지 않는 substring 중에서 제일 긴거를 찾기
3. 문제의 제약 파악 (입력값 크기, 상수 조건)
   - 0 <= s.length <= 5 * 10000: 입력킈가 10000보다 크므로 시간복잡도가 O(NlogN) 이내여야한다.

---

## 2. 문제 풀이

#### 1. 브루트 포스로 문제 풀이 도출

중복 문자가 없는 substring을 찾을려면, 중첩 반복문으로 하나의 문자를 지정하고 나머지 문자들을 확인해야한다. 그러면 n + n-1 + n-2 + ... = n(n+1)/2 이므로 O(n^2)이 나온다. 하지만 문제에서 주어진 입력크기에 대해 시간복잡도에 따라서 시간복잡도가 최소한 O(nlogn)이내로 풀어야한다. 이문제는 최소/최대값을 순차적으로 저장해서 반환하는 문제는 아니므로 O(n)으로 푸는것이다.

**문제 풀이 로직을 단계적으로 수행한다면 다음과 같다.**

- 첫번째로 주어진 문자열에서 중복 문자가 없는 문자열 구간을 정해야한다.
- 두번째로 해당 구간에서 중복 문자가 있는지 없는지 구분해야한다.
- 세번째로 문자열 구간에서 가장 큰 구간의 길이를 업데이트를 한다.
- 네번째로 가장 큰 구간의 길이를 반환한다.

#### 2. 핵심 문제 풀이 도출(문제 의도 파악): 어떻게 하면 시간 복잡도 내로 줄일수 있을까?

**문제는 위에서 첫번째부터 세번째까지의 과정이 배열의 순회시간인 O(N)내로 끝내아한다.** 따라서 다음 두가지의 동작을 배열을 순회함과 동시에 수행을 마쳐야한다.

- substring 구간을 O(1)으로 업데이트해야한다.
- 해당 구간에서 중복 문자의 확인을 O(1)으로 할수있어야한다.

**해결책**

- 문자 배열을 순회하면서 증가하는 right 인덱스와 중복 문자가 포함안되는 시작 인덱스 left를 지정한다. 그리고 문자 배열을 순회하면서 left와 right를 업데이트해나가며 구간을 잡는다. (Sliding Window)
- 중복 문자인지 구분하기 위해서 HashMap에 key를 문자로 두고 value를 인덱스로 둘수있다. (HashMap)

#### 

#### 3. 입출력 케이스 도출 및 문제 풀이 도출 확인

- 엣지 케이스
  - input: pwewki
  - output: 4 (ewki)

pwewki에서 3번 인덱스 w 중복될때, e부터 시작해야한다. 따라서 HashMap에서 중복된 문자의 인덱스의 바로 다음 인덱스로 substirng 시작 인덱스를 업데이트한다.

#### 4. 코드 구현

```java
public int lengthOfLongestSubstring(String s) {
        if (s == null || s.length() == 0) return 0;
        int length = s.length();
        HashMap<Character, Integer> map = new HashMap<>();
        int left = 0;
        int maxLen = 1;
        for (int right = 0; right < length; right++) {
            char c = s.charAt(right);
            Integer idx = map.get(c);
            if (idx != null && idx >= left) {
                // 구간 업데이트
                // rigth가 아니라 hashmap에 중복 저장된 인덱스의 바로 다음 인덱스부터 left로 시작해야한다. left = right (x)
                // ex) pwewki에서 3번 인덱스 w 중복될때, e부터 시작해야함 -> output: 4(ewki)
                left = idx + 1;
            } 
            map.put(c, right); // 다음 구간에서 중복되는 값 찾기 위해 저장
            maxLen = Math.max(maxLen, right - left + 1); // 문자열 길이 업데이트
        }
        return maxLen;
}
```

#### 5. 복잡도

- 시간 복잡도
  - 최종 시간복잡도: 배열 순회 시간인 O(N)
- 공간 복잡도
  - 추가 공간 복잡도: HashMap의 크기인 O(N)
