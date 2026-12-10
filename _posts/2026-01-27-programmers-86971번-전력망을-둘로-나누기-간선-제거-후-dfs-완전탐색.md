---
title: "[Programmers] 86971번 - 전력망을 둘로 나누기 (간선 제거 후 DFS 완전탐색)"
date: 2026-01-27 14:42:50 +0900
categories: ["Coding Test", "Exhaustive search"]
tags: ["dfs"]
render_with_liquid: false
tistory_url: "https://devjohnpark.tistory.com/entry/Programmers-86971%EB%B2%88-%EC%A0%84%EB%A0%A5%EB%A7%9D%EC%9D%84-%EB%91%98%EB%A1%9C-%EB%82%98%EB%88%84%EA%B8%B0-%EA%B0%84%EC%84%A0-%EC%A0%9C%EA%B1%B0-%ED%9B%84-DFS-%EC%99%84%EC%A0%84%ED%83%90%EC%83%89"
---

## 1. 문제 파악

1. 문제 링크: <https://school.programmers.co.kr/learn/courses/30/lessons/86971>
2. 문제 정의: 트리에서 간선을 하나 끊고 두개로 나눠진 트리의 가장 작은 개수 차이를 구해라.
3. 문제의 제약 파악 (입력값 크기, 상수 조건)
   - n은 2 이상 100 이하인 자연수

---

## 2. 문제 풀이

### 1. 핵심 풀이 접근

일단, 양방향 그래프를 분할했을때의 분할된 두 트래의 개수차가 가장 적은 차를 구해야한다. 그래프 탐색를 해야하고 모든 경로를 탐색하는 완전탐색 문제이다.

이문제에서 핵심은 "**트리 분할을 어떻게 할것인가?**" 였다.

**주어진 간선으로 트리를 끊을 생각을 했어야했다.**

#### 1. 간선을 끊은 트리의 완전 탐색

트리는 일반적인 그래프 탐색이 필요하므로 DFS, BFS 중에 아무거나 쓰면된다. 나는 DFS를 재귀적으로 구현하였다.

- 탐색한 정점을 개수를 반환하기위해서 메서드 호출마다 카운팅을 하고 반환하였다.
- 주어진 간선을 끊기 액션을 하기 위해서 현재 정점에서 인접한 정점으로 탐색을 막기위해 매개변수로 간선 정보를 전달하도록했다.
- private int dfs(List&lt;Integer>[] graph, int start, boolean[] visited, int banU, int banV) { visited[start] = true; int cnt = 1; // 자기 자신 포함 for (int next: graph[start]) { // 끊은 간선이면 스킵 if ((start == banU && next == banV) || (start == banV && next == banU)) continue; if (!visited[next]) { cnt += dfs(graph, next, visited, banU, banV); } } return cnt; }

#### 2. 끊을 간선 지정 후 그래프 탐색

1. 간선이 끊어진 그래프 탐색 후 방문한 개수 세기 (그래프 탐색 dfs()은 완전 탐색하므로 탐색 시작 지점은 어디로 지저하든 상관없다.)
2. 분할된 그래프의 정점 개수 차이 구하기
   - 분할된 그래프의 정점 개수 차이 = 분할된 한쪽 그래프의 정점 개수(cnt) - 분할된 다른쪽 그래프의 정점 개수(n - cnt).
3. 분할된 그래프의 정점 개수 차이 중에서 가장 작은 값 갱신 ```java int minDiff = n;

for (int i = 0; i < wires.length; i++) { int u = wires[i][0]; int v = wires[i][1];

```java
int cnt = dfs(graph, u, new boolean[n+1], u, v); // 시작점은 u (또는 v)
int diff = Math.abs(cnt - (n - cnt)); // | (한쪽 개수) - (다른쪽 개수) |

minDiff = Math.min(minDiff, diff);
```

}

````java
#### 3. 코드 구현

```java
import java.util.*;

class Solution { 

    public int solution(int n, int[][] wires) {
        List<Integer>[] graph = new ArrayList[n+1];
        for (int i = 1; i <= n; i++) {
            graph[i] = new ArrayList<>();
        }
        for (int i = 0; i < wires.length; i++) {
            int u = wires[i][0];
            int v = wires[i][1];
            graph[u].add(v);
            graph[v].add(u);
        }

        int minDiff = n;

        // 끊을 간선을 설정해서
        for (int i = 0; i < wires.length; i++) {
            int u = wires[i][0];
            int v = wires[i][1];

            int cnt = dfs(graph, u, new boolean[n+1], u, v); // 시작점은 u (또는 v)
            int diff = Math.abs(cnt - (n - cnt)); // | (한쪽 개수) - (다른쪽 개수) |

            minDiff = Math.min(minDiff, diff);
        }
        return minDiff;
    }

    private int dfs(List<Integer>[] graph, int start, boolean[] visited, int banU, int banV) {
        visited[start] = true;
        int cnt = 1; // 자기 자신 포함
        for (int next: graph[start]) {
            // 끊은 간선이면 스킵
            if ((start == banU && next == banV) || (start == banV && next == banU)) continue;
            if (!visited[next]) {
                cnt += dfs(graph, next, visited, banU, banV);
            }
        }
        return cnt;
    }
}
````

#### 4.입출력 케이스 도출 및 문제 풀이 도출 확인

아래의 경우를 곱한 시간복잡도이다.

- 인접 리스트로 구현한 그래프 탐색: O(V + E)
- 모든 간선 끊고 O(E) 아닌가?

문제에서 주어진 간선은 **트리**를 나타내므로 간선은 정점의 개수 -1이다.

- 정점: n
- 간선: n -1
- 총 시간 복잡도: n x n-1 -> O(n^2)

공간복잡도는 인접리스트를 사용해서 각 정점의 간선 정보를 저장하므로 O(V + E)이다.

```
1 3 4
2 4
3 1 4
4 1 2 3
```
