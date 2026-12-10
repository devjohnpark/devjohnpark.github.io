---
title: "[Leetcode] 5번 - 최대길이 palindromic 부분 문자열"
date: 2025-07-02 12:49:43 +0900
categories: ["Coding Test", "String"]
tags: ["LeetCode", "Palindromic", "String", "substring"]
render_with_liquid: false
tistory_url: "https://devjohnpark.tistory.com/entry/Leetcode-5%EB%B2%88-%EC%B5%9C%EB%8C%80%EA%B8%B8%EC%9D%B4-palindromic-%EB%B6%80%EB%B6%84-%EB%AC%B8%EC%9E%90%EC%97%B4"
---

문제 링크: <https://leetcode.com/problems/longest-palindromic-substring/description/>

#### 1. 문제 파악

- 문제를 나눠서 정의: 주어진 문자열의 substring 중에서 대칭되는 것중에서 가장 긴것 찾기
  1. 주어진 문자열에서 좌우 대칭되는 substring 찾기
  2. 좌우 대칭되는 substring 중에서 제일 긴 것 찾기
     - 시간복잡도 파악: 1 <= s.length <= 1000 범위로 보아 시간복잡도는 O(N^2) 일것으로 예상

#### 2. 핵심 문제 풀이 도출

**문제를 나눈것에 대해 풀이를 도출**해본다.

1. 좌우 대칭되는 문자열의 중앙값 부터 시작해서 양쪽으로 이동하면서 문자가 일치/불일치를 판단 -> 불일치될때까지 반복하면 대칭되는 문자열을 찾을수 있다. -> O(N)
2. 모든 substring에서 가장 긴 좌우 대칭 문자열을 찾아야하기 때문에, 주어진 문자열의 모든 문자를 중앙값으로 두고 대칭 문자열 탐색이 필요함 -> O(N)

위의 핵심 알고리즘은 2번 로직이 실행될때마다 1번을 로직을 실행하므로 시간복잡도는 O(N) x O(N) = O(N^2)에 풀수있다.

#### 3. 입출력 케이스 도출

- 일반 케이스
  - babad -> bab (aba 포함)
  - cbbd -> bb
- 엣지 케이스
  - babab -> babab (bab, aba 포함)
  - abb -> bb (substring 짝수)
  - abbb -> bbb (substring 홀수)

#### 

#### 4. 핵심 문제 풀이가 케이스에 알맞게 입출력 될수 있는지 대략적으로 확인

**주어진 문자열의 모든 문자를 중앙값으로 두고 대칭 문자열을 탐색하므로** 입력값이 babab이어도 bab, aba, babab을 출력해낼수있다.

중앙값을 기준으로 탐색 왼쪽 포인터와 오른쪽 포인터를 두고, 왼쪽 포인터는 1씩 감소하고 오른쪽 포인터는 1씩 추가하면서 문자 일치/불일치를 확인해서 좌우 대칭 문자열을 판별할수 잇다.

abb에서 bb 같이 palindrome이 짝수일때는 탐색 왼쪽 포인터를 중앙 인덱스로 두고 탐색 오른쪽 포인터를 중앙 인덱스 + 1로 둔다. abbb에서 bbb와 같이 palindrome이 홀수일때는 탐색 왼쪽 포인터와 탐색 오른쪽 포인터를 동일하게 중앙 인덱스로 둔다.

**따라서 Palindrome을 찾기 전까지는 palindrome이 홀수인지 짝수인지 모르기때문에 substring을 탐색할때, 홀수일 경우와 짝수일 경우의 수를 모두 탐색해야한다.**

#### 5. 어떤 자료구조와 알고리즘을 사용할지?

자료구조는 기존의 문자 배열인 문자열을 그대로 사용해서 탐색하면 되고, 알고리즘은 사실상 핵심 문제 풀이와 같다.

#### 6. 코드로 문제 풀이 구현

다음은 전역 변수를 사용하지 않고 문자열을 반환해서 처리하도록 구현한것이다. 실행시간은 18ms가 나왔다.

```java
class Solution {
    public String longestPalindrome(String s) {
        int len = s.length();
        String maxStr = s.substring(0, 1);
        for (int i = 0; i < len - 1; i++) {
            // 홀수: 양쪽 탐색 포인터 동일하게 중앙 값으로 설정
            // ex) abbb -> 2, 2
            String oddStr = findPalindromic(s, i, i);

            // 짝수: 왼쪽 탐색 포인터는 중앙 값으로 설정, 오른쪽 탐색 포인터는 왼쪽 포인터 + 1로 설정
            // ex) abb -> 1, 2
            String evenStr = findPalindromic(s, i, i + 1); 

            if (maxStr.length() < oddStr.length()) {
                maxStr = oddStr;
            }

            if (maxStr.length() < evenStr.length()) {
                maxStr = evenStr;
            }
        }
        return maxStr;
    }

    private String findPalindromic(String s, int left, int right) {
        int len = s.length();

        // 양쪽의 문자가 비대칭 할때까지 반복
        while(left >= 0 && right < len && s.charAt(left) == s.charAt(right)) {
            left--;
            right++;
        }
        return s.substring(left + 1, right); // "hamburger".substring(4, 8) returns "urge"
    }
}
```

다음은 Palindromic을 찾는 메서드에서 최대값 업데이트를 빠르게 수행하기 위해 전역 변수를 사용하였다. 그러므로 실행시간이 13ms 나왔다.

```java
class Solution {
    private int resultLeft = 0, resultLen = 1;

    public String longestPalindrome(String s) {
        int len = s.length();
        for (int i = 0; i < len - 1; i++) {
            // 홀수: 양쪽 탐색 포인터 동일하게 중앙 값으로 설정
            // ex) abbb -> 2, 2
            findPalindromic(s, i, i); 

            // 짝수: 왼쪽 탐색 포인터는 중앙 값으로 설정, 오른쪽 탐색 포인터는 왼쪽 포인터 + 1로 설정
            // ex) abb -> 1, 2
            findPalindromic(s, i, i + 1); 
        }
        return s.substring(resultLeft, resultLeft + resultLen); 
    }

    private void findPalindromic(String s, int left, int right) {
        int len = s.length();

        // 양쪽의 문자가 비대칭 할때까지 반복
        while(left >= 0 && right < len && s.charAt(left) == s.charAt(right)) {
            left--;
            right++;
        }

        // 최대 길이(반환할 결과값) 업데이트 
        int curLen = right - left - 1; // 비대칭 했을때 종료했으므로 right/left는 +1/-1 연산되었다.
        if (resultLen < curLen) {
            resultLeft = left + 1; // 비대칭 했을때 종료했으므로 1 더한다.
            resultLen = curLen; 
        }
    }
}
```
