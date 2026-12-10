---
title: "[Java] 프로그램의 에러 (Exception,  Error 클래스)"
date: 2024-07-06 11:54:47 +0900
categories: ["Java", "Java Language"]
tags: ["Exception", "checked exception", "error", "runtimeexception", "unchecked exception"]
render_with_liquid: false
thumbnail: /assets/img/posts/41/thumb.png
description: "프로그램 실행 중에 어떤 원인에 의해서 오작동을 하거나 비정상적으로 종료되는 경우가 있다. 이러한 결과를 초래하는 원인을 프로그램 에러라고 한다. 에러의 발생 시점에 따라 컴파일 에러, 런타임 에러로 나뉜다."
image: /assets/img/posts/41/thumb.png
---

## 프로그램의 에러란?

프로그램 실행 중에 어떤 원인에 의해서 오작동을 하거나 비정상적으로 종료되는 경우가 있다. 이러한 결과를 초래하는 원인을 프로그램 **에러**라고 한다.

---

## 에러의 종류

에러의 발생 시점에 따라 컴파일 에러, 런타임 에러로 나뉜다.

**컴파일 에러**는 컴파일 타임에 소스코드에 오타나 잘못된 구문, 자료형 체크 등의 기본적인 검사 수행시 오류가 발견되어서 발생되는 에러이다. 컴파일 에러가 발생되지 않으면, 소스코드는 클래스 파일로 변환되어 실행할 수 있는 파일이 된다.

**런타임 에러**는 프로그램 실행 중에 동작을 멈춘 상태로 지속된다던가 프로그램이 종료되는 경우등이 있다. 런타임 에러는 실행 중에 모든 경우의 수를 다 파악해야지 대비가 가능하다. 이외에도 컴파일과 실행도 잘되지만 의도한 것과 다르게 동작하는 것을 **논리적 에러**라고한다.

컴파일 타임의 에러는 프로그램 실행 전에 발견될 수 있는 다행스러운 에러이다. 문제는 프로그램 실행 이후에 발생되는 에러이다.

---

## 런타임의 에러(Error)와 예외(Exception)

**Java에서는 런타임에 발생할 수 있는 프로그램의 에러를 Error와 Exception로 나뉜다.**

**Error**는 메모리 부족(OutOfMemoryError)이나 스택오버플로우(StackOverfflowError)와 같이 **일단 발생하면 복구할 수 없는 심각한 오류**이고, **Exception**는 발생하더라도 **수습 될수 있는 비교적 덜 심각한 오류**이다.

**에러가 발생하면 프로그램의 비정상적인 종료를 막을 수 없고 발생되어서도 안되지만, 예외는 발생하더라도 프로그래머가 이에 대한 적절히 대응 코드를 미리 작성해 놓음으로써 프로그램의 비정상적인 종료를 막을 수 있다.**

---

## Java 프로그램의 에러 관련 클래스의 계층 구조

#### Exception와 Error 클래스

위에서 설명한대로, java 에서는 런타임시 발생할 수 있는 에러를 Exception과 Error 클래스로 정의하였다. 모든 조상 클래스는 Object이므로 Exception과 Error 클래스도 역시 Object의 자손이다. Java 프로그램의 에러에 대한 클래스의 도식화는 다음과같다.

```
Object
   └──Throwable
          ├── Exception
          │       ├── RuntimeException
          │       ├── ...
          │       └── IOException
          └── Error
                ├── ...
                └── OutOfMemoryError
```

#### Exception 클래스의 계층구조

모든 예외의 최고 조상은 Exception이며, 대표적인 자손 예외 클래스는 IOException, ClassNotFoundException, RuntimeException 등이 있다.

```
Exception
    ├── IOException
    ├── ClassNotFoundException
    ├── ...
    └── RuntimeException
               ├── ArichmeticException
               ├── ClassCastException
               ├── NullPointerException
               ├── ...
               └── IndexOutOfBoundsException
```

RuntimeException 클래스와 그 자손 클래스들은 주로 프로그래머의 잘못된 프로그램 작성에 의해서 발생될 수 있는 예외이다. 예를들어, 배열의 범위를 벗어나서 발생한 ArrayIndexOutOfBoundsException, 값이 null인 참조변수의 멤버를 참조하여 발생한 NullPointerException, 클래스간의 형변환을 잘못하여 발생한 ClassCastException, 정수를 0으로 나눠서 발생한 ArithmeticException 등의 경우가 있다.

RuntimeException 이외의 나머지 Exception 클래스의 자손 클래스들은 주로 **외부의 영향**으로 발생하며, **사용자의 동작**에 의해서 발생하는 경우가 많다. 존재하지 않는 파일의 이름을 입력하여 발생한 FileNotFoundException, 실수로 클래스의 이름을 잘못 적어서 발생한 ClassNotFoundException, 입력한 데이터 형식이 잘못되어 발생한 DataFormatException등이 있다.

---

## Exception의 종류

#### Checked Exception

다음 코드는 파일을 읽기 위해서 파일 경로를 인자로 할당하여 FileReader 객체를 생성하는 코드이다.

```java
public class Checked {  
    public static void main(String[] args) {  
        // 체크 예외 처리 예제  
        try {  
            FileReader file = new FileReader("nonexistentfile.txt");  // FileNotFoundException 발생 가능
        } catch (FileNotFoundException e) {  
            e.printStackTrace();  
        } catch (IOException e) {  
            e.printStackTrace(); 
        }  
    }  
}
```

위의 코드에서는 특정 경로에 지정된 파일이 존재하지 않을 때 발생하는 예외(FileNotFoundException)가 발생할 수 있다. 이러한 예외는 파일을 읽는 작업이 발생할 때 생기므로 컴파일러가 인지할 수 있다.

FileNotFoundException 예외와 같이 명시적인 특정 작업에 의해 발생되는 예외는 Exception 클래스의 자손 예외 클래스중에서 RuntimeException 이외의 클래스들이다. 말그대로 런타임이 아닌 시점에 발생되는 컴파일 타임 시점의 예외이다.

**이러한 예외는 주로 프로그램 외부의 환경 또는 사용자의 입력으로 인해 발생되므로, 명시적인 특정 작업에 의해서 발생되는 것이다. 따라서 예외가 발생할수 있는 특정 작업에 대해서 예외 처리해주지 않으면 컴파일 에러가 발생하게된다. 이렇게 컴파일 시점에서 확인되는 예외이므로 체크 예외(Checked Exception)라고 불린다.**

#### Unchecked Exception

다음 코드는 배열을 생성하고 배열을 가리키는 참조변수가 있다.

```java
try {  
    int[] arr = new int[5];  
    System.out.println(arr[6]);  // ArrayIndexOutOfBoundsException 발생

//      int[] arr = null;  
//      System.out.println(arr[0]); // NullPointerException 발생
} catch (ArrayIndexOutOfBoundsException e) {  
    e.printStackTrace();  
} catch (NullPointerException e) {  
    e.printStackTrace();  
}
```

위의 코드처럼 배열을 생성한다면 배열의 요소에 접근할 것이다. 이때, 배열의 인덱스 범위를 초과하여 접근하는 예외(ArrayIndexOutOfBoundsException)가 발생할 수 있다. 또한, int 타입의 배열 객체의 멤버에 참조해야 하는 상황에서 해당 객체가 null인 경우에 NullPointerException도 발생할 수 있다. 이러한 예외들은 RuntimeException의 자손 예외 클래스이며, **말그대로 런타임에 발생되는 예외이다.**

**위의 예외는 주로 프로그래머의 잘못된 프로그램 작성에 의해서 발생될 수 있는 예외이므로, 어떠한 코드로 인해 에러가 발생할지 모른다. 그리므로 예외처리하지 않아도 코드가 컴파일된다. 이를 컴파일러가 인지하지 못하기 때문이다.**

**이러한 예외는 실제로 프로그램이 동작하여야 발생되는 오류이다. 따라서 런타임에 발생하여 컴파일러가 예외 처리 코드가 있는지 확인하지 못하므로 언체크 예외(Unchecked Exception)라고 부른다.**

---

챰고 자료

- 자바의 정석 (남궁성 지음)
