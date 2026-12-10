---
title: "[Java] 예외 처리 (Exception Handling)"
date: 2024-07-06 12:08:39 +0900
categories: ["Java", "Java Language"]
tags: ["AutoCloseable", "Try-catch-finally", "try-with-resources"]
render_with_liquid: false
thumbnail: /assets/img/posts/42/thumb.png
description: "프로그램에서 실행 도중 발생하는 예외는 프로그래머가 사전에 처리해주어야한다. 예외 처리(exception handling)란, 프로그램 실행 시 발생할 수 있는 예기치 못한 예외의 발생에 대비한 코드를 작성하는 것이다."
image: /assets/img/posts/42/thumb.png
---

## 예외 처리 유무에 따른 프로그램 실행 상태

프로그램에서 실행 도중 발생하는 예외는 프로그래머가 사전에 처리해주어야한다.

**예외 처리(exception handling)란, 프로그램 실행 시 발생할 수 있는 예기치 못한 예외의 발생에 대비한 코드를 작성하는 것이다. 이를 통해 예외 발생으로 인하여 프로그램의 비정상 종료를 막고 정상적인 실행상태를 유지 할 수 있다.**

**발생한 예외(exception)를 처리하지 못하면 비정상적으로 종료되고, 처리하지 못한 예외(uncaught exception)은 JVM의 예외처리기(UncaughtExceptionHandler)가 받아서 예외의 원인을 화면에 출력한다.**

---

## try-catch문으로 예외 처리

#### try-catch문의 예외 처리 방식

예외를 처리하기 위해서 try-catch문을 사용해야한다.

```
try {  

} catch (Exception1 e) {  

} catch (Exception2 e) {  

} catch (Exception3 e) {  

}
```

하나의 try 블럭에는 여러 종류의 예외를 처리 할 수 있도록, 하나 이상의 catch 블럭과 함께 사용할 수 있다. **여러개의 catch 블럭 중에서 발생한 예외의 종류와 일치하는 단 한개의 catch 블럭만 수행된다. 발생한 예외의 종류와 일치하는 catch 블럭이 없으면 예외는 처리되지 않는다.**

#### try-catch문의 작성과 유효범위

try 블럭 또는 catch 블럭에 또 다른 try-catch 문이 포함될 수 있다. try 블럭 또는 catch 블럭 내의 코드에서도 예외가 발생할 수 있기 때문이다.

```java
class TryCatch {
    public static void main(String[] args) {  
        try {  
            try { } catch (Exception e) { }  
        } catch (Exception e) {  
            try {  

            } catch (Exception e) { // compile error: 참조변수 e 중복 선언  

            }  
        }  

        try { } catch (Exception e) {}  
    }  
}
```

위의 코드 처럼 catch 블럭 괄호 내에 선언된 변수는 catch블럭 내에서만 유효하기 때문에, 모든 catch 블럭에 참조변수 e 하나만을 사용해도된다.

단, catch 블럭 내의 또 하나의 try-catch문이 포함된 경우에는 같은 이름의 참조변수를 사용해서는 안된다. 각 catch 블럭 내는 참조변수의 영역(scope)이 겹치기 때문이다.

#### 예외 처리의 효과

아래의 코드는 난수가 0 일시에, 정수(x)를 0으로 나누게 되어서 런타임에 ArithmeticException 예외가 발생할 수 있는 코드이다. 그러나 따로 예외처리는 해주지 않았다.

```java
int x = 10;  
int result = 0;  
for (int i = 0; i < 10; i++) {  
    result = x / (int) (Math.random() * 10);  
    System.out.println(result);  
}
```

ArithmeticException 예외가 발생하면, JVM의 예외처리기(UncaughtExceptionHandler)가 잡지 못한 예외(uncaught exception)를 받아서 예외의 원인을 화면에 출력한다. 그리고 예외가 발생하면 프로그램의 수행을 다하지 못하고 프로그램이 비정상 종료된다.

위의 코드 실행중에 main 스레드에서 / by zero에 의해 java.lang.ArithmeticException 예외가 코드 몇번째 줄에서 발생하였다고 JVM의 예외처리기가 원인을 출력해준다. 해당 예외가 발생하여 for문을 다 돌지 못하고 프로그램이 비정상 종료되었다.

위의 코드에서 ArithmeticException에 대한 예외처리를 적용하여, 프로그램 실행 도중에 예외가 발생하더라도 비정상적으로 종료되지 않도록 아래의 코드로 변경하였다.

```java
int x = 10;  
int result = 0;  
for (int i = 0; i < 10; i++) {  
    try {  
        result = x / (int) (Math.random() * 10);  
        System.out.println(result);  
    } catch (ArithmeticException e) {  
        System.out.println(e.getMessage()); // / by zero 출력  
    }  
}
```

이 코드에서 getMessage() 메서드는 ArithmeticException 클래스 타입의 참조변수 e를 통해서 ArithmeticException 예외 객체 에서 호출된다. getMessage()메서드는 Exception 클래스의 부모인 Throwable 클래스의 메서드이므로, 모든 예외(Exception) 객체 또는 에러(Error) 객체가 상속받는 메서드 이다.

이 예시에서는 ArithmeticException은 정수를 0으로 나눌 때 발생하는 예외로, getMessage() 메서드는 해당 예외에 대한 기본 메시지인 "/ by zero"를 반환한다.

getMessage() 메서드는 예외 객체에서 예외에 대한 설명 메시지를 반환하는 메서드이다. 예외가 발생할 때 예외 객체는 해당 예외에 대한 정보를 포함하며, getMessage() 메서드를 사용하면 그 정보를 문자열로 얻을 수 있다. 그러므로 getMessage() 메서드는 디버깅 및 로그 기록 목적으로 유용하게 사용할 수 있다.

#### try-catch문에서의 실행 흐름

- **try 블럭 내에서 예외가 발생한 경우**
  1. try 블럭에서 예외가 발생 즉시 해당 예외와 일치하는 catch 블럭이 있는지 확인한다. 따라서 예외가 발생하면, try 블럭 내에서 예외가 발생한 코드의 다음 코드는 실행되지 않는다. catch 블럭이 없어서 발생한 예외를 처리하지 못하면 프로그램이 비정상적으로 즉각 종료되므로, 예외 발생시에 즉각적으로 catch 블럭을 찾는것이다.
  2. 일치하는 catch 블럭을 찾으면 블럭 내의 코드를 실행하고 try-catch 문을 빠져나가서 다음 코드를 실행한다. 만일, 일치하는 catch 블럭이 없다면 예외는 처리되지 못하고 비정상 종료된다.
- **try 블럭 내에서 예외가 발생하지 않은 경우**
  1. try블럭의 코드를 모두 실행하고 catch 블럭을 거치지 않고서 try-catch문을 빠져나가서 다음 코드 실행을 계속한다.

아래의 코드는 실제로 발생하는 ArithmeticException 예외이지만, NullPointerException를 예외를 처리하도록 구현하였다. 그리하여 catch 블럭 내의 코드는 실행되지 않는다.

```java
int x = 10;  
int result = 0;  
for (int i = 0; i < 10; i++) {  
    try {  
        result = x / 0;  
        System.out.println(result);
    } catch (NullPointerException e) {  
        System.out.println(e.getMessage()); // / by zero 출력  
    }  
}
```

다음 코드는 위의 코드에서 ArithmeticException 예외를 잡는 catch 블럭을 추가하였다.

```java
int x = 10;  
int result = 0;  
for (int i = 0; i < 10; i++) {  
    try {  
        result = x / 0;  
        System.out.println(result);  
    } catch (NullPointerException e) {  
        System.out.println(e.getMessage());  
    } catch (ArithmeticException e) {  
        System.out.println(e.getMessage()); // / by zero 출력  
    }  
}  
System.out.println("Out try-catch");
```

**해당 예외가 발생하면, 순차적으로 catch 블럭들의 참조변수(e) 에 예외 클래스의 객체가 할당될 수 있는지 확인한다. 즉, 예외 객체가 참조변수와 동일한 클래스의 타입이거나 하위 클래스의 타입이어야한다.**

try 블럭에서 예외가 발생하고 나서 즉각 catch 블럭을 검사하므로, 예외가 발생한 코드인 result = x / 0;의 밑의 코드인 result 변수 출력 코드는 실행되지 않는다.

catch 블럭에서 해당 조건에 맞는 ArithmeticException 타입의 참조변수를 찾아서 catch 블럭을 수행하고, try-catch 문을 빠져나와 Out try-catch을 출력한다.

#### 예외의 발생시 catch 블럭에서의 객체 검사 과정

위에서 catch 블럭의 예외 클래스 타입의 참조변수를 언급하였는데, 이에 대해 자세히 살펴보자. 예외가 발생하면, 발생한 예외에 해당하는 클래스의 인스턴스가 생성된다.

이후, 첫번째 catch 블럭부터 차례대로 내려가면서 **catch 블럭의 괄호() 내에 선언된 참조변수의 타입과 생성된 예외 클래스의 인스턴스에 instanceof 연산자를 이용하여 내부적으로 검사를 하게된다.**

```java
try {  
    result = x / 0;  
} catch (ArithmeticException e) {  
    System.out.println(e.getMessage());
} 

// catch 블럭의 괄호에서 아래의 타입 검사 수행
if (e instanceof ArithmeticException) {}
```

**이 검사는 catch 블럭의 괄호() 내에 선언된 참조변수가 생선된 예외 클래스의 인스턴스를 참조할 수 있는지 확인하는 것이다. 즉, catch 블럭의 괄호() 내에 선언된 참조변수의 타입과 인스턴스의 타입은 동일한 타입이거나 하위 클래스의 타입이어야한다.**

**검사 결과가 true인 catch 블럭을 만날때까지 검사는 계속된다.** 결과 결과가 true인 catch 블럭을 찾게 되면 블럭에 있는 문장들을 모두 수행한 후에 try-catch문을 빠져나가고 예외가 처리된다. 그러나 결사 결과가 true인 블럭이 하나도 없으면 예외는 처리되지 않는다.

예를 들어, 아래의 코드는 ArithmeticException 예외가 발생한다. 헌데 catch 블럭의 괄호() 내에 선언된 참조변수를 RuntimeException 클래스 타입으로 선언하였다.

```java
try {  
    result = x / 0;  
} catch (RuntimeException e) {  
    System.out.println(e.getMessage());
}
```

위의 코드에서 catch 블럭의 괄호() 내에 선언된 참조변수의 타입은 ArithmeticException 클래스의 상위 클래스인 RuntimeException 클래스이므로, 참조변수와 생성된 예외 클래스의 인스턴스의 타입 검사 결과가 true가 된다. 이후 catch 블럭을 실행하고 try-catch문을 빠져나가고 예외 처리가 된다.

아래의 코드를 통해, 첫번째 catch 블럭부터 차례대로 내려가면서 catch 블럭의 괄호() 내에 선언된 참조변수의 타입과 예외 클래스의 인스턴스에 instanceof 연산자를 이용하여 실제 인스턴스의 타입을 검사를 하는 것을 알 수 있다.

```java
try {  
    result = x / 0;   
} catch (NullPointerException e) {  
    if (e instanceof NullPointerException) {  
        System.out.println(e.getMessage()); // / by zero 출력  
        System.out.println(e.getClass().getName());  
    }  
} catch (RuntimeException e) {  
    if (e instanceof ArithmeticException) {  
        System.out.println(e.getMessage());  
        System.out.println(e.getClass().getName());  
    }  
}
```

위의 코드에서 예외 클래스의 인스턴스는 ArithmeticException 타입이기 때문에, 첫번째 catch문을 지나서 두번째 catch 블럭의 괄호() 내에 선언된 RuntimeException 타입의 참조변수와 예외 클래스의 인스턴스와의 instanceof 연산결과가 true가 되어 catch 블럭 내의 코드가 실행된다.

#### 에외 처리시 예외 객체의 원인 파악

**예외가 발생했을 때 생성되는 예외 클래스의 인스턴스에는 발생한 예외에 대한 정보가 저장되어 있다.** 그리하여 catch 블럭 괄호()에 선언된 참조변수로 getMessage()메서드를 호출하여 예외 정보를 출력할수 있었다.

예외 객체에서 주로 사용하는 메서드는 printStackTrace()와 getMessage() 메서드가 있다. 해당 메서드들은 모든 에러와 에외 발생시 사용할수 있는 메서드이다. Error 클래스와 Exception 클래스의 부모클래스인 Throwable 클래스에서 정의한 메서드이기 때문이다.

```java
public class ExceptionFlow {  
    public static void main(String[] args) {  
        int x = 10;  
        int result = 0;  
        for (int i = 0; i < 10; i++) {  
            try {  
                result = x / 0;    
            } catch (RuntimeException e) {  
                if (e instanceof ArithmeticException) {  
                    // java.lang.ArithmeticException: / by zero at ExceptionHandle.ExceptionFlow.main(ExceptionFlow.java:11)  
                    e.printStackTrace();         
                    System.out.println("예외 메세지 + "e.getMessage()); // / by zero 출력
                }  
            }  
        }   
    }  
}
```

printStackTrace()는 예외가 발생한 호출 스택(call stack)에 있었던 메서드의 정보와 예외 메세지를 한번에 출력한다. 위의 예시에서는 java.lang.ArithmeticException: / by zero at ExceptionHandle.ExceptionFlow.main(ExceptionFlow.java:11)을 출력하였다.

이처럼 예외를 처리하여 정상적으로 프로그램을 종료하여도, printStackTrace() 메서드를 호출하면 예외가 발생하여 비정상적으로 종료되었을때와 비슷한 결과를 출력할 수 있어서 에외 발생 원인 파악을 할 수 있다.

getMessage()는 발생한 예외 클래스의 인스턴스에 저장된 메세지를 얻을 수 있다. ArithmeticException 클래스의 인스턴스에 저장된 메세지는 / by zero이다. printStackTrace() 메서드 호출시에 출력에도 포함되는 메세지이긴 하나, getMessage()는 printStackTrace() 메서드 보다 간단하게 예외가 발생한 원인을 파악할때는 좋아 보인다.

#### 멀티 catch 블럭

여러 catch 블럭을 or 기호인 |으로, 하나의 catch 블럭으로 합칠수 있다. 대부분 코드를 간단히 하는 정도로 쓴다.

```java
public class MultiCatch {  
    public static void main(String[] args) {  
        int x = 10;  
        int result = 0;  
        for (int i = 0; i < 10; i++) {  
            try {  
                result = x / 0;  
                System.out.println(result);  
            } catch (ArithmeticException | NullPointerException e) {  
                e.printStackTrace();  
            }  
        }    
    }  
}
```

다만, 조상 예외 클래스와 자손 예외 클래스와 | 기호로 연산한다면, 컴파일 에러가 발생한다. 아러한 코드는 조상 클래스만 사용하는 것과 동일하기 때문에, 불필요한 코드를 제거하라는 의미에서 컴파일 에러를 발생시킨다.

그리고 멀티 catch는 하나의 catch 블럭에서 하나의 참조변수로 여러 예외를 처리하는 것이기 때문에, 발생한 예외를 멀티 catch 블럭으로 처리할때, **실제로 어떤 예외가 발생했는지 알 수가 없다**. 그래서 참조변수 e로 멀티 catch 블럭에 | 기호로 연결된 **예외 클래스들의 공통 분모인 조상 예외 클래스에 선언된 멤버만 사용가능하다.**

```
try {  
    //...
} catch (ExceptionA | ExceptionB e) {  
    e.methodA(); // ExceptionA에 선언된 methodA()는 호출불가
}
```

필요하다면, 아래와 같이 instanceof 연산자로 예외 객체가 어떤 예외 클래스의 타입인지 확인하고, 참조변수의 타입캐스팅을 통하여 인스턴스를 참조할수 있다. 다만, 멀티 catch 블럭을 써가면서 이렇게까지 구현할 필요는 없기 때문에, 차라리 일반 catch 블럭을 여러개 쓰는것이 났다.

```java
try {  
    //...
} catch (ExceptionA | ExceptionB e) {  
    if (e instanceof ExceptionA) {
        ExceptionA e1 = (ExceptionA) e;
        e1.methodA();
    }
}
```

---

## finally 블럭

#### try-catch-finally문의 역할과 필요성

finally 블럭은 예외 발생여부에 상관없이 실행되어야할 코드를 실행시킬 목적으로 상용된다. 예외가 발생한 경우에는 try -> catch -> finally 순으로 실행되고, 예외가 발생하지 않은 경우에는 try->finally 순으로 실행된다.

다음 코드에서는 method1 메서드에서 예외가 발생하더라도, method2 메서드를 실행하기 위해서 catch 블럭에서도 method2메서드를 호출하였다.

```java
public class Finally {  
    public static void main(String[] args) {  
            try {  
                method1();  
                method2();
            } catch (Exception e) {  
                e.printStackTrace();  
                method2();
            } 
    }  

    public static void method1() throws Exception {}  

    public static void method2() {}  
}
```



try-catch 문에서 예외 발생했을때와 발생하지 않았을때에도 method2()를 실행하기 위한 중복 코드 제거하기 위해서 finally 블럭안에 중복된 코드를 포함시키면 간단히 해결된다.

```java
public class Finally {  
    public static void main(String[] args) {  
        try {  
            method1();  
        } catch (Exception e) {  
            e.printStackTrace();    
        } finally {  
            method2();  
        }  
    }  

    public static void method1() throws Exception {}  

    public static void method2() {}  
}
```

#### try-catch-finally 문에서의 예외 전파 절차

- method1(), method2(): try 블럭과 finally 블럭에서 두 곳 모두 예외가 발생할 경우에, 호출한 메서드로 하나의 예외만 던질수 있기 때문에 늦게 발생한 finally 블럭의 예외가 try 블럭에서 발생한 예외를 덮어씌우며, 이렇게 덮어씌워진 예외를 호출할 메스드로 던지게된다.
- method3(): try 블럭에서 예외를 던지고 finally 블럭에서 발생한 예외는 해당 블럭 내에 존재하는 catch 블럭에서 예외를 처리한다.
- method4(): try 블럭에서 발생한 예외는 catch 블럭에서 잡고, finally 블럭에서 발생한 예외는 해당 블럭 내에 catch`블럭이 없기 때문에 호출한 메서드로 던진다.

```java
public class TryCatchFinallyThrowNonThrow {  
    public static void main(String[] args) {  
        try {  
//            method1();  
//            method2();  
            method3();  
//            method4();  
        } catch (RuntimeException e) {  
            System.out.println("main: try - catch ");  
            e.printStackTrace();  
        }  
    }  

    // try 블럭과 finally 블럭에서 모두 예외가 발생되지만, 호출한 메서드로 하나의 예외만 던질수 있기 때문에  
    // 늦게 발생한 finally 블럭의 예외가 try 블럭에서 발생한 예외를 덮어씌우며, 이렇게 덮어씌워진 예외를 던진다.  
    public static void method1() throws RuntimeException {  
        try {  
            int[] arr = new int[5];  
            int x = arr[6];  
        } finally {  
            int x = 0;  
            int y = 10 / x;  
        }  
    }  

    // 위와 동일하게 늦게 발생한 finally 블럭의 예외가 try 블럭에서 발생한 예외를 덮어씌우며, 이렇게 덮어씌워진 예외를 던진다.  
    public static void method2() throws RuntimeException {  
        try {  
            int[] arr = new int[5];  
            int x = arr[6];  
        } catch (RuntimeException e) {  
            System.out.println("try - catch");  
            e.printStackTrace();
            throw e;  
        } finally {  
            int x = 0;  
            int y = 10 / x;  
        }  
    }  

    // try 블럭에서 예외를 던지고 finally 블럭에서 발생한 예외는 catch 블럭에서 예외를 처리한다.  
    public static void method3() throws RuntimeException {  
        try {  
            int[] arr = new int[5];  
            int x = arr[6];  
        } finally {  
            try {  
                int x = 0;  
                int y = 10 / x;  
            } catch (RuntimeException e) {  
                System.out.println("finally - try - catch");  
                e.printStackTrace();
            }  
        }  
    }  

    // try 블럭에서 발생한 예외는 catch 블럭에서 잡고, finally 블럭에서 발생한 예외는 호출한 메서드로 던진다.  
    public static void method4() throws RuntimeException {  
        try {  
            int[] arr = new int[5];  
            int x = arr[6];  
        } catch (RuntimeException e) {  
            System.out.println("try - catch");  
            e.printStackTrace();  
        } finally {  
            int x = 0;  
            int y = 10 / x;  
        }  
    }  
}
```

---

## 자동 자원 반환 예외 처리

#### 객체 사용 후 자원 반환이 필요한 경우

주로 입출력(I/O)에 사용되는 클래스 중에서는 사용한 후에 꼭 닫아 줘야 하는 것들이 있다. 그래야 사용했던 자원(resource)를 반환하기 때문이다.

자바에서 파일을 read() 후에 close() 메서드를 호출해야 한다. 파일을 열은 후에 닫지 않으면 자원 누수(Resource Leak)가 발생하여 시스템 성능과 안정성에 악영향을 미칠 수 있기 때문이다.

만일, 파일을 열은 후에 닫지 않으면 참조되던 파일 시스템의 자원이 메모리에서 해제되지 않아서 자원 누수(Resource Leak)가 발생할 수 있다. 자원이 누수되면 프로세스나 시스템에 열 수 있는 파일의 수가 줄어들며, 결국 새 파일을 열 수 없게 될수 있다. 자세한 내용은 [리눅스의 I/O 자원 관리](/posts/linux-리눅스의-파일-io-자원-관리/) 설명하였다.

#### try-with-resources문의 역할과 필요성

다음은 이전의 코드에서 파일을 읽는 코드만 가져왔다. 해당 코드는 파일로부터 데이터를 읽는 코드이다. new FileReader(fileName)에서 파일명으로 파일을 열때 예외(FileNotFoundException)가 발생할 수 있으며, 텍스트 파일의 문자를 읽기 위해서 read()메서드 실행시에 파일을 여는데 예외(IOException)가 발생할수 있어서 try 블럭에 코드를 작성하였다. 그리고 finally 블럭안에 try-catch문의 파일을 닫기 위해서 close()메서드 실행시, 발생할 수 있는 예외(IOException)도 처리하고 있다.

```java
// 파일을 읽고 내용을 반환하는 메서드 (예외를 던질 수 있음)  
public static String readFile(String fileName) throws IOException {  
    StringBuilder content = new StringBuilder();  
    FileReader reader = null;  
    try {  
        reader = new FileReader(fileName); // FileNotFoundException이 발생할 수 있음  
        int character;  
        while ((character = reader.read()) != -1) { // IOException이 발생할 수 있음  
            content.append((char) character);  
        }  
    } finally {  
        try {  
            if (reader != null) {  
                reader.close(); // IOException이 발생할 수 있음  
            }  
        } catch (IOException e) {  
            e.printStackTrace();  
        }  
    }  
    return content.toString();  
}
```

이는 try문 내에 try-catch문이 중첩되면서 finally 블럭 내에 들여쓰기가 추가되므로 가독성이 좋지않다. 이를 해결하기 위해서 finally 블럭 내에 try-catch문을 제거하여, finally 블럭 내에서 발생하는 예외를 호출한 메서드로 던지게 하였다.

```java
// 파일을 읽고 내용을 반환하는 메서드 (예외를 던질 수 있음)  
public static String readFile(String fileName) throws IOException {  
    StringBuilder content = new StringBuilder();  
    FileReader reader = null;  
    try {  
        reader = new FileReader(fileName); // FileNotFoundException이 발생할 수 있음  
        int character;  
        while ((character = reader.read()) != -1) { // IOException이 발생할 수 있음  
            content.append((char) character);  
        }  
    } finally {  
        if (reader != null) {  
            reader.close(); // IOException이 발생할 수 있음  
        }  
    }  
    return content.toString();  
}
```

그러나 위의 코드에 크리티컬한 문제가 생긴다. 첫번째 try 블럭에서 예외를 던지고 finally 블럭 내에서도 예외를 던질 경우에, 첫번째 try블럭내의 예외가 finally 블럭 내의 예외로 덮어씌워진다. 두 개의 예외가 호출한 메서드로 하나의 예외만 던질수 있기 때문이다.

이후, finally 블럭 내의 예외만 호출한 메서드로 던져진다. 이로 인해 try블럭에서 파일 열거나 파일 텍스트를 읽어다가 발생한 예외를 호출한 메서드로 던지지 못한다.

이를 개선하기 위해 try-with-resources문을 사용하여, try-with-resources문의 괄호() 안에 객체를 생성하는 문장을 넣으면, 이 객체는 따로 close()를 호출하지 않아도 try 블럭을 벗어나는 순간 자동적으로 close()가 호출된다.

```java
// 파일을 읽고 내용을 반환하는 메서드 (try-with-resources 사용)  
public static String readFile(String fileName) throws IOException {  
    StringBuilder content = new StringBuilder();  

    // try-with-resources 구문을 사용하여 FileReader 자원을 자동으로 해제  
    try (FileReader reader = new FileReader(fileName)) { // FileNotFoundException이 발생할 수 있음  
        int character;  
        while ((character = reader.read()) != -1) { // IOException이 발생할 수 있음  
            content.append((char) character);  
        }  
    }  

    return content.toString();  
}
```

try-with-resources 블록 안에서 생성되거나 할당한 객체를 resource로 취급하여서, 객체를 블록이 종료될 때까지만 유효하도록 하여 자원이 더 이상 필요하지 않은 시점에 자동으로 닫히도록 하는 것이다.

#### 자동 리소스 반환 구현 인터페이스 (AutoCloseable)

다음으로 위의 try-with-resources 문에 의해 자동으로 객체의 close()가 호출될 수 있을려면, 클래스가 AutoCloseable이란 인터페이스를 구현한 것이어야한다.

```java
public interface AutoCloseable {
    void close() throws Exception;
}
```

위의 인터페이스는 각 클래스에서 적절히 파일과 같은 자원 반환작업을 하도록 구현되어 있다. close()메서드를 보면 Exception 에외를 던지는 메서드인것을 알 수 있다. 한번 close()메서드에서 예외가 발생하면 어떻게 예외 처리가 될지 살펴보자.

AutoCloseable를 구현한 클래스 TryWithResource를 정의하고, 해당 클래스에서 try-with-resources문을 사용하여 try 블럭을 벗어나는 순간 자동적으로 close()가 호출되게 하였다.

```java
class WorkException extends Exception {  
    WorkException(String message) { super(message); }  
}  

class CloseException extends Exception {  
    CloseException(String message) { super(message); }  
}  

class CloseableResource implements AutoCloseable {  
    public void exceptionWork(boolean exception) throws WorkException {  
        System.out.println("exceptionWork 호출됨");  
        if (exception) {  
            throw new WorkException("Work Exception 발생");  
        }  
    }  

    //  AutoCloseable 인터페이스의 close() 메서드 오버라이딩  
    public void close() throws CloseException {  
        System.out.println("close 호출됨");  
        throw new CloseException("CloseException 발생");  
    }  
}

class TryWithResource {  
    public static void main(String[] args) {  
        try (CloseableResource cr = new CloseableResource()) {  
            cr.exceptionWork(false); // WorkException 예외 언직
        } catch (WorkException e) {  
            e.printStackTrace();  
        } catch (CloseException e) { // 예외 처리 됨  
            e.printStackTrace();  
        }  
        System.out.println();  

        try (CloseableResource cr = new CloseableResource()) {  
            cr.exceptionWork(true);  
        } catch (WorkException e) { // 예외 처리 됨  
            e.printStackTrace();  
        } catch (CloseException e) { // 예외 처리 됨  
            e.printStackTrace();  
        }  
    }  
}
```

**위의 Overriding한 close()메서드에 자원을 반환할 코드를 작성하면, try 블럭을 벗어나는 순간 자동적으로 close()가 호출되므로 자동으로 자원을 반환할 수 있게된다.**

main 메서드에서 try 블럭을 두번 사용하여 예외를 발생시키는 메서드를 호출하였다. 첫번째 자동적으로 호출되는 close메서드에 대한 예외인 CloseException을 던지도록 유도하고, 두번째는 WorkException 예외와 CloseException 예외를 던지도록 유도하였다.

```
exceptionWork 호출됨
close 호출됨

exceptionWork 호출됨
close 호출됨

exceptionhandle.closeable.CloseException: CloseException 발생
    at exceptionhandle.closeable.CloseableResource.close(CloseableResource.java:22)
    at exceptionhandle.closeable.TryWithResource.main(TryWithResource.java:9)

exceptionhandle.closeable.WorkException: Work Exception 발생
    at exceptionhandle.closeable.CloseableResource.exceptionWork(CloseableResource.java:15)
    at exceptionhandle.closeable.TryWithResource.main(TryWithResource.java:17)
    Suppressed: exceptionhandle.closeable.CloseException: CloseException 발생
        at exceptionhandle.closeable.CloseableResource.close(CloseableResource.java:22)
        at exceptionhandle.closeable.TryWithResource.main(TryWithResource.java:16)
```

실행결과 콘솔창에서 두 번의 try-catch문을 실행하여, 메서드 exceptionWork와 close 메서드 모두 2번씩 잘 호출되었다. 그리고 예상대로 첫번째는 CloseException 예외만 던져지고, 두번째는 WorkException 예외와 CloseException 예외가 던져졌다.

만일 기존의 try-catch 문을 사용했다면, 두번째에서 먼저 발생한 WorkException은 덮어씌워져 무시되고 마지막으로 발생한 CloaseException에 대한 내용만 던져져서 출력되었을것이다.

첫번째는 일반적인 예외가 발생했을 때와 동일하지만, 두번째의 마지막에 발생한 예외는 'Suppressed' 이라는 머리말이 붙여있다. 두개의 예외가 호출한 메서드로 하나의 예외만 던질수 있기 때문에, 실제 발생한 예외를 WorkException으로 하고, CloseException은 'Suppressed' 예외로 다룬다. 'Suppressed' 예외에 대한 정보는 실제로 발생한 예외인 WorkException에 저장된다.

Throwable에는 'Suppressed' 예외와 관련된 다음과 같은 메서드가 정의되어 있다.

```java
void addSuppressed(Throwable exception) // 리소스를 닫는 동안 발생한 억제된 예외를 실제로 발생한 예외에 추가하는 데 사용
Throwable[] getSuppressed() // 실제로 발생한 예외에 포함된 억제된 예외 배열을 반환
```

getSuppressed() 메서드로 실제 발생한 타입의 예외 객체에서 Suppressed Exception 객체 배열을 가져올수도 있다.

```java
try (CloseableResource cr = new CloseableResource()) {  
    cr.exceptionWork(true);  
} catch (WorkException e) { // 예외 처리 됨  
    Throwable[] supppressedArray = e.getSuppressed();
    for (Throwable throwable : supppressedArray) {  
        throwable.printStackTrace();  // exceptionhandle.closeable.CloseException
    }
} catch (CloseException e) { // 예외 처리 됨  
    e.printStackTrace();  
}
```

---

챰고 자료

- 자바의 정석 (남궁성 지음)
