---
title: "[Java] Inner Class (내부 클래스)"
date: 2024-06-28 17:07:26 +0900
categories: ["Java", "Java Language"]
tags: ["Anonymous class", "instance class", "local class", "static class"]
render_with_liquid: false
thumbnail: /assets/img/posts/39/thumb.png
description: "내부 클래스는 클래스 내부에 선언된다는 점을 제외하고는 일반적인 클래스와 다르지 않다. 내부 클래스는 사용 빈도가 높지 않아서 내부 클래스의 기본 원리와 특징을 이해하는 정도면 충분할 것이다."
image: /assets/img/posts/39/thumb.png
---

## 내부 클래스란?

내부 클래스는 클래스 내부에 선언된다는 점을 제외하고는 일반적인 클래스와 다르지 않다. 내부 클래스는 사용 빈도가 높지 않아서 내부 클래스의 기본 원리와 특징을 이해하는 정도면 충분할 것이다.

두 클래스가 서로 긴밀한 관계이기 때문에, 클래스 내부에 다른 클래스를 선언한다. 내부에 선언된 클래스를 Inner class라고 하고 이 클래스를 감싼 클래스를 Outer class라한다.

```java
class Outer {
    // ...
    class Inner {
        //...
    }
}
```

**이러한 구조는 Outer 클래스에서 Inner 클래스의 멤버에 쉽게 접근할 수 있게 된다. 그리고 외부에는 불필요한 클래스를 감추어 코드의 복잡성을 줄일수 있다. 즉, 내부 클래스는 외부 클래스를 제외하고 다른 클래스에서는 잘 사용되지 않는다.**

---

## 내부 클래스의 종류와 특징

내부 클래스의 종류는 변수의 선언 위치에 따른 종류와 같다. 내부 클래스는 마치 변수를 선언하는 것과 같은 위치에 선언할 수 있으며, 변수의 선언 위치에 따라 인스턴스 변수, 클래스 변수, 지역변수로 구분되는 것과 같이 내부 클래스도 선언 위치에 따라 비슷하게 구분된다. **따라서 내부 클래스의 유효범위(scope)와 성질도 변수와 유사하다.**

내부 클래스 종류애는 인스턴스 클래스(instance class), 정적 클래스(static class), 지역 클래스(local class), 익명 클래스(anonymous class)가 있다.

- 인스턴스 클래스(instance class): 인스턴스 멤버 변수 선언 위치와 동일하고 외부 클래스의 인스턴스 멤버처럼 다뤄진다. 주로 외부 클래스의 인스턴스 멤버(변수, 메서드)들과 관련된 작업에 사용된다.
- 정적 클래스(static class): 외부 클래스의 멤버변수 선언위치와 동일하고 외부 클래스의 static 멤버처럼 다뤄진다. 주로 외부 클래스의 static 멤버중 특히나 static 메서드에서 사용된다.
- 지역 클래스(local class): 외부 클래스의 메서드나 초기화 블럭안에서 선언되며, 선언된 영역 내부에서만 사용될 수 있다.
- 익명 클래스(anonymous class): 클래스의 선언과 객체를 생성을 동시에 하는 이름이 없고 일회용의 클래스이다.

아래의 예시를 보면, 변수와 마찬가지로 선언 위치에 따라 인스턴스 클래스, 정적 클래스, 지역 클래스로 구분되며, **각 종류의 변수와 성질과 유효범위가 동일히다.**

```java
class Outer {  
    int instanceVariable;  
    static int staticVariable = 10;  

    void method() {  
        int localVariable;
    }  
}

class Outer {  
    class InstanceInner {}  
    static class StaticInner { }  

    void method() {  
        class LocalInner {}  
    }  
}
```

그리고 내부 클래스도 클래스이기 때문에 abstract나 final 같은 제어자를 사용할수 있고 뿐만 아니라, 멤버 변수 처럼 private나 protected 같이 접근 제어자도 쓸수있다.

```java
public class Outer {  
    class InstanceInner {  
        int iv = 10;  
        static int sv = 20;  
        final int fiv = 0;
    }  
    static class StaticInner {  
        int st = 10;  
        static int sv = 20;  
    }  

    void method() {  
        final class LocalInner {  
            static int sv = 20;  
        }  
    }  
}
```

**내부 클래스를 사용하면 Outer 클래스에서 Inner 클래스의 멤버에 쉽게 접근할 수 있다. 그리고 외부에는 불필요한 클래스를 감추어 코드의 복잡성을 줄일수 있다. 그리고 익명 클래스는 클래스 내부에서 일회성으로 사용되는 간단한 클래스를 정의할 때 유용하다.** **이렇게 내부 클래스는 외부 클래스 내에서 로직 수행을 위해서 선언하고 동작하므로 외부 클래스를 제외하고 다른 클래스에서는 잘 사용되지 않는다.**

---

## 내부 클래스의 제어자와 접근성

어렵게 생각할 필요없이, 내부 클래스의 접근의 범위는 기존 클래스의 멤버와 동일하다.

인스턴스 멤버는 외부 클래스(InnnerExample)의 객체 생성 이후에 접근가능하며, static 멤버는 외부 클래스의 객체 생성 전에 접근가능하다. 마찬가지로, 선언된 내부 클래스가 인스턴스 클래스라면 외부 클래스의 인스턴스 멤버와 static 멤버 모두 접근 가능하고, 정적 클래스라면 static 멤버만 접근 가능하다.

```java
public class InnnerExample {  
    private int outerInstanceVariable = 1;  
    static int outerStaticVariable = 1;  

    // 외부 클래스 인스턴스 멤버와 stiac 멤버 모두 접근 가능  
    class InstanceInner {  
        int instanceVariable = outerInstanceVariable;  
        static int staticVariable = outerStaticVariable; //  
    }  

    // 외부 클래스의 static 멤버만 접근 가능  
    static class StaticInner {  
        int instanceVariable = outerStaticVariable;  
        static int staticVariable = outerStaticVariable;  
    }  

    // 인스턴스 멤버간에는 직접 접근 가능  
    InstanceInner instanceInner = new InstanceInner();  

    // static 멤버간에는 직접 접근에 가능  
    StaticInner staticInner = new StaticInner();  

    static void staticMethod() {  
        // static 메서드에서는 인스턴스 멤버에 접근 불가능  
//        InstanceInner instanceInner = new InstanceInner(); // compile error  
        System.out.println(StaticInner.staticVariable);  
        StaticInner staticInner = new StaticInner();  
        System.out.println(staticInner.instanceVariable);  
    }  

    void instanceMethod() {  
        // instance 메서드에서는 인스턴스 멤버와 static 멤버 모두 접근 가능  
        InstanceInner instanceInner = new InstanceInner();  
        System.out.println(instanceInner.instanceVariable);  

        StaticInner staticInner = new StaticInner();  
    }  

    void method() {  
        int localVariable = 0;  
        final int constLocalVariable = localVariable;  

        class LocalInner {  
            int instanceVariable = outerInstanceVariable;  
            static int staticVariable = outerStaticVariable;  
            final int constLocalVariable = localVariable;  
        }  

        LocalInner localInner = new LocalInner();  

        System.out.println(LocalInner.staticVariable);  
        System.out.println(localInner.instanceVariable);  
    }  
}

public class InnerTest {  
    public static void main(String[] args) {  
        InnnerExample.staticMethod();
        InnnerExample innerExample = new InnnerExample();  
        innerExample.method();  
    }  
}
```

static 메서드(staticMethod())에서는 클래스가 로드되고 이후부터 static 멤버 변수에 바로 접근 가능하다. 그러므로 static 메서드는 인스턴스 생성후 접근 가능한 인스턴스 멤버에는 접근 불가능 하다. 그러나 인스턴스 메서드(instanceMethod()는 static 멤버나 인스턴스 멤버에 모두 접근 가능한 것을 알수 있다.

지역 클래스(LocalInner)는 외부 클래스의 인스턴스 멤버와 static 멤버를 모두 사용가능하며, 지역 클래스가 선언된 메서드의 지역변수(localVariable, constLocalVariable)도 사용할수 있다. **단, final이 붙은 지역변수만 접근 가능하다. 메서드가 수행을 마치고 지역변수가 소멸되는 시점에도, 지역 클래스의 인스턴스가 소멸된 지역변수를 참조하려는 경우가 발생할수 있기 때문이다.** 위의 지역 변수 localVariable는 컴파일러가 지역 클래스에서 접근하는 지역 변수 앞에 final을 자동으로 붙여주어서 생략이 가능한 것이다.

내부 클래스가 존재하는 클래스를 컴파일을 하면 외부 클래스명$내부 클래스명.class 형식으로 되어있다. 다만 지역 클래스는 여러 지역 변수에 동일한 클래스명으로 존재하기 때문에 외부 클래스명$[숫자]지역내부클래스명.class이런식으로 숫자가 붙여진다.

내부 클래스에서 외부 클래스의 중복된 변수(value)에 접근할 경우, 외부 클래스명.this를 붙여서 구분도 할 수 있다.

```java
public class Outer {  
    int value = 10;  
    class InstanceInner {  
        static int sv = 20;  

        int value = 10;  

        void method() {  
            int value = 1000;  
            System.out.println(value);  
            System.out.println(this.value);  
            System.out.println(Outer.this.value);  

        }  
    }
}
```

---

## 익명 클래스 (Anonymous Class)

익명 클래스(anonymous class)는 내부 클래스와 달리 이름이 없다. 클래스의 선언과 객체의 생성을 동시에 하기 때문이다. **단 한번만 사용될 수 있고 오직 하나의 객체만을 생성할 수 있는 일회용 클래스이다.**

이름이 없기 때문에 생성자도 가질 수 없다. 조상 클래스의 이름이나 구현하고자 하는 인터페이스의 이름을 사용해서 정의한다. 그리하여 하나의 클래스로 상속받는 동시에 인터페이스를 구현하거나 둘 이상의 인터페이스를 구현할 수 없다. 오직 단 하나의 클래스를 상속받거나, 단 하나의 인터페이스만을 구현할 수 있다.

```java
new 조상클래스명() {

}

new 구현인터페이스명() {

}
```

```java
public class AnnonymousExample {  
    // Annonymous Class  
    Object instanceVariable = new Object() {  
        void method() {  
            System.out.println("AnnonymousExample class method");  
        }  
    };  

    // Annonymous Class  
    static Object staticVariable = new Object() {  
        void method() {  
            System.out.println("AnnonymousExample class method");  
        }  
    };  

    void instanceMethod() {  
        // Annonymous Class  
        Object instanceVariable = new Object() {  
            void method() {  
                System.out.println("AnnonymousExample class method");  
            }  
        };  
    }  
}

public class InnerTest {  
    public static void main(String[] args) {  
        AnnonymousExample annonymousExample = new AnnonymousExample();  

        // class AnnonymousExample$1 출력
        System.out.println(annonymousExample.instanceVariable.getClass());  
    }  
}
```

익명 클래스는 이름이 없기 때문에 외부 클래스명$숫자.class의 형식으로 클래스 파일명이 결정된다.

---

챰고 자료

- 자바의 정석 (남궁성 지음)
