---
title: "[Java] 상수(Constant)와 리터럴(Literal)"
date: 2024-05-26 16:07:11 +0900
categories: ["Java", "Java Language"]
tags: ["Constant", "literal"]
render_with_liquid: false
description: "상수(constant)는 변수(variable)와 마찬가지로 값을 저장할 수 있는 공간이지만, 변수와 달리 한번 값을 저장하면 다른 값으로 변경이 불가하다. 상수를 final 키워드 앞에 붙여서 선언하며, final은 지정된 저장 공간의 마지막 쓰기 값이란 뜻이다."
---

## 상수 (Constant)

#### 상수란?

상수(constant)는 변수(variable)와 마찬가지로 값을 저장할 수 있는 공간이지만, 변수와 달리 한번 값을 저장하면 다른 값으로 변경이 불가하다. 상수를 final 키워드 앞에 붙여서 선언하며, final은 지정된 저장 공간의 마지막 쓰기 값이란 뜻이다.

```java
final int MAX_INT = 1000;
```

상수는 선언과 동시에 반드시 초기화해야한다. 선언 이후에 값을 변경하지 못하므로 의미가 없기때문이다. 또한 상수명은 대문자(upper case)로 하는게 암묵적인 관례이다.

---

## 리터럴 (Literal)

#### 리터럴이란?

수학에서는 변하지 않고 항상 일정한 수가 상수이다. 그러므로 1, 3, 'A' 값들은 상수이다. 프로그래밍에서는 '상수를 값을 한번 저장하면 변경 할 수 없는 공간'이다. 따라서 int num = 3;에서 3을 상수 말고 다른 이름으로 불러야했다. 그것이 리터럴(Literal)이며, 상수를 다른 말로 표현한 것일뿐이다.

```
int max_int = 1000; // literal  
char ch = 'A'; // literal
```

#### 상수가 필요한 이유

상수와 리터럴를 비교하면, 상수는 값이 바뀌는 것을 예방하고 여러 곳에서 값을 읽을 경우에 상수값만 변경해주어 수정이 편리하다. 또한 변수의 이름으로 의미를 이해할수 있어 가독성이 좋아진다.

```java
final int width = 10;  
final int height = 10;  

int rectangleAreaLiteral = 10 * 10;  
int rectangleAreaConst = width * height;
```

#### 리터럴의 타입과 접미사

변수의 타입이 있는 것처럼 리터럴에도 타입이 있다. 변수의 타입은 '저장될 값의 타입'에 의하여 결정된다. 그러므로 리터럴도 '저장될 값의 타입'에 따라서 타입이 결정된다. 그러므로 리터럴의 타입을 표현하기 위하여, 접미사가 붙는다.

```java
boolean b = false // 접미사 없음

// int 접미사 없음
int octNum = 0101; // 8진수  
int hexNum = 0x10; // 16진수  
int binNum = 0b10; // 2진수 (0010도 가능)  

// 접미사 L
long big = 100_000_000_000L;  
long hex = 0xffff_ffff_ffff_ffffL;  

float pi1 = 3.14f; // 접미사 f가 붙지 않으면 생략 가능한 double으로 간주하여, 컴파일 에러 발생  
double pi2 = 3.14d; // 실수형의 기본 자료형이라 d 생략 가능

// 문자 리터럴, 문자열 리터럴  
char ch2 = 'd'; // 접미사 없음

// String은 클래스이므로, new 연산자를 통해 문자열 객체를 생성해야하지만 리터럴은 new 연산자 없이 저장이 허용된다.  
String str = ""; // 접미사 없음
```

---

챰고 자료

- 자바의 정석 (남궁성 지음)
