---
title: "[Programmers] 42842번 - 카펫 (Brute Force)"
date: 2026-01-23 11:05:46 +0900
categories: ["Coding Test", "Exhaustive search"]
tags: ["brute Force"]
render_with_liquid: false
description: "문제 링크: 문제 정의: 노란색 직사각형이 가운데 위치하는 카페트의 가로와 세로를 찾아라. 문제의 제약 파악 (입력값 크기, 상수 조건) 갈색 격자의 수 brown은 8 이상 5,000 이하인 자연수입니다."
---

## 1. 문제 파악

1. 문제 링크: <https://school.programmers.co.kr/learn/courses/30/lessons/42842?language=java>
2. 문제 정의: 노란색 직사각형이 가운데 위치하는 카페트의 가로와 세로를 찾아라.
3. 문제의 제약 파악 (입력값 크기, 상수 조건)
   - 갈색 격자의 수 brown은 8 이상 5,000 이하인 자연수입니다.
   - 노란색 격자의 수 yellow는 1 이상 2,000,000 이하인 자연수입니다.
   - 카펫의 가로 길이는 세로 길이와 같거나, 세로 길이보다 깁니다.

---

## 2. 문제 풀이

#### 1. 문제 접근

1. 직사각형을 나눠떨어지는 약수로 가로와 세로를 정한다.
2. 카펫의 가로 세로는 Y로 만드는 직사각형의 가로 세로 보다 +2 이상 커야한다.
3. 카펫은 Y와 B로 생성할수있다.
4. 따라서 Y로 생성한 직사각형과 B의 개수를 합쳐서 생성할수 있는 직사각형중에서, Y의 가로와 세로보다 +2이상 큰 직사각형을 구해라.(단, 가로>= 세로)

#### 2. 핵심 풀이 접근

1. Y로 생성할수있는 모든 직사각형의 경우의 수를 저장
2. Y와 B로 합쳐서 생성 가능한 가로 >= 세로인 직사각형을 저장
3. 모든 카페트 경우의 숫에서 Y의 가로와 세로보다 +2이상인 직사각형을 반환한다

#### 3. 코드 구현

```java
// 카펫의 가로 세로는 Y로 만드는 직사각형의 가로 세로 보다 +2 이상 커야함
// 카펫은 Y와 B로 생성할수있다.
// 따라서 Y로 생성한 직사각형과 B의 개수를 합쳐서 생성할수 있는 직사각형중에서, Y의 가로와 세로보다 +2이상 큰 직사각형을 구해라.(단, 가로>= 세로)

import java.util.*;

class Solution {
    public int[] solution(int brown, int yellow) {
        // Y로 생성할수있는 모든 직사각형의 경우의 수를 저장
        // Y와 B로 합쳐서 생성 가능한 가로 >= 세로인 직사각형을 저장
        // 모든 카페트 경우의 숫에서 Y의 가로와 세로보다 +2이상인 직사각형을 반환한다.

        List<int[]> yellows = new ArrayList<>();
        List<int[]> carpets = new ArrayList<>();

        for (int i = 1; i <= yellow; i++) {
            if (yellow % i == 0) {
                int w = yellow / i;
                int h = i;
                yellows.add(new int[] { w, h });
            }
        }

        int carpet = brown + yellow;

        for (int i = 1; i <= carpet; i++) {
            if (carpet % i == 0) {
                int w = carpet / i;
                int h = i;
                if (w >= h) {
                    carpets.add(new int[] { w, h });
                }
            }
        }

        for (int[] c: carpets) {
            int cw = c[0];
            int ch = c[1];
            for (int[] y: yellows) {
                int yw = y[0];
                int yh = y[1];
                if (cw >= yw + 2 && ch >= yh + 2) {
                    return new int[] { cw, ch };
                }
            }

        }
        return new int[] {};
    }
}
```

#### 4.입출력 케이스 도출 및 문제 풀이 도출 확인

일단, 부루트 포스 풀이 밖에 없다고 생각해서 시간복잡도를 생각하지 않고 풀었다. 다행히도 문제 풀이는 맞았지만, 시간복잡도를 생각해볼 필요가있다.

이중 for문에서 카페트 직사각형의 모든 경우의 수와 노란색 직사각형의 모든 경우의 수를 곱하는 로직이 있다.

- 카페트의 직사각형의 모든 경우의 수는 brown + yellow 수의 약수의 개수
- 노란 직사각형의 모든 경우의 수는 yellow 수의 약수의 개수

따라서 어떤 수 n에 대한 약수의 개수는 몇이 나올까? 가로 a 세로 b라고 두면 a x b = n이므로, 두 쌍의 경우의 수는 2√n이다. 따라서 (2√brown + yellow) x (2√yellow)

brown + yellow = 2,005,000 = 2 x 10^6 yellow = 2,000,000 = 2 x 10^6

총 시간 복잡도: 2√(2 x 10^6) x 2√(2 x 10^6) = 8 x 10^6 총 시간 복잡도 8 x 10^6은 10^7 보다 작으므로 통과된다.
