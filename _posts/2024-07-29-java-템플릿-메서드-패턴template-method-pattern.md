---
title: "[Java] 템플릿 메서드 패턴(Template Method Pattern)"
date: 2024-07-29 22:53:32 +0900
categories: ["Design Pattern"]
tags: ["Template method pattern"]
render_with_liquid: false
thumbnail: /assets/img/posts/63/thumb.png
description: "템플릿이란, 정해진 폼 혹은 틀이란 뜻이다. 템플릿 메서드 패턴은 반복적인 로직을 제거하기 위해, 중복된 로직(알고리즘)을 템플릿화 시켜서 템플릿 클래스로 만든다. 그리하여 이 템플릿 클래스만 사용하면 중복을 제거할 수 있도록하는 것이다."
image: /assets/img/posts/63/thumb.png
---

## 템플릿과 템플릿 메서드 패턴

**템플릿이란, 정해진 폼 혹은 틀이란 뜻이다. 템플릿 메서드 패턴은 반복적인 로직을 제거하기 위해, 중복된 로직(알고리즘)을 템플릿화 시켜서 템플릿 클래스로 만든다. 그리하여 이 템플릿 클래스만 사용하면 중복을 제거할 수 있도록하는 것이다.**

**템플릿 클래스에 여러 메서드르의 조합(알고리즘)을 템플릿화 시켜서 템플릿 메서드로 만든다. 템플릿 메서드의 내부 메서드들 중에서 어디서나 동일하게 쓰이는 메서드는 구현을 하고, 경우에 따라 다른 로직을 구현해야되는 메서드는 추상 메서드로 정의하여서 하위 클래스에서 구현하도록한다. 그리하여 템플릿 클래스도 추상 클래스로 정의한다.**

---

## 템플릿 메서드 패턴의 예제

주문 프로세스에서 상품을 선택하는 로직, 상품을 배송하는 로직, 상품을 결제하는 로직이 존재한다. 이를 템플릿 메서드 패턴을 사용하여 구현한다면, 상품을 선택하는 로직과 상품을 배달하는 로직은 변하지않으므로 상위 클래스(추상 클래스)에서 구현하고, 결제 로직은 카드 결제, 계좌이체 등 결제 방식마다 다르기 때문에 추상 메서드로 정의하여 서브 클래스에서 구현하도록하였다. 그리고 이 로직들을 하나로 묶어 템플릿 메서드로 만든다.

processOrder 메서드는 주문 프로세스에 대한 정해진 알고리즘이며, 템플릿 메서드이다. selectProduct메서드는 상품을 선택하는 로직이며, deliverProduct은 상품을 배송하는 로직이다. 이는 변하지 않으므로 상위 클래스(추상 클래스)인 템플릿 클래스(OrderProcessTemplate)에 구현해주었다. 그리고 makePayment 메서드는 상품을 결제하는 로직이며, 결제 방식마다 다르게 구현해야하므로 추상 메서드로 정의하였다. 이후, 계좌 이체 주문 클래스(BankTransferOrder)와 카드 결제 클래스(CardPaymentOrder)에서 구현하였다.

```java
package TemplateMethodPattern;  

abstract class OrderProcessTemplate {  

    // 템플릿 메서드  
    public final void processOrder() {  
        selectProduct();  
        makePayment();  
        deliverProduct();  
    }  

    // 추상 메서드  
    protected abstract void makePayment();  

    // 기본적으로 제공하는 구현  
    private void selectProduct() {  
        System.out.println("Selecting the product.");  
    }  

    private void deliverProduct() {  
        System.out.println("Delivering product");  
    }  
}

// 계좌 이체
class BankTransferOrder extends OrderProcessTemplate {  

    @Override  
    protected void makePayment() {  
        System.out.println("Processing bank transfer payment.");  
    }  

}

// 카드 결제
class CardPaymentOrder extends OrderProcessTemplate {  

    @Override  
    protected void makePayment() {  
        System.out.println("Processing card payment.");  
    }  
}
```

**이처럼 템플릿 메서드 패턴은 알고리즘의 변하지 않는 부분(template method)을 상위 클래스(추상 클래스)에 두고, 변할 수 있는 부분(protected abstract method)을 각 서브클래스에서 구현함으로써 중복코드를 제거하면서 유연성을 높이도록하는 패턴이다.**

![템플릿 메서드 패턴의 예제](/assets/img/posts/63/01.png)

---

## 템플릿 메서드의 장단점

템플릿 메서드 패턴(Template Method Pattern)은 상위 클래스(추상 클래스)에서 공통적인 알고리즘의 구조를 정의하고, 세부적인 구현은 하위 클래스에서 정의하도록 하는 디자인 패턴이다. 이를 통해 코드 재사용성과 확장성을 높일 수 있다.

#### 장점

1. **코드 재사용성**: 알고리즘의 공통적인 부분을 상위 클래스에서 정의하고, 세부적인 차이점은 하위 클래스에서 처리하도록 하므로, 중복 코드가 줄어든다.
2. **유연한 설계**: 알고리즘의 구조를 변경하지 않고도 하위 클래스에서 개별적인 동작을 정의할 수 있어 유연하게 확장할 수 있다.
3. **알고리즘의 단계별 분리**: 알고리즘의 각 단계를 개별적으로 분리할 수 있으므로 각 단계를 재정의하거나 변경하기가 수월합니다.
4. **개방-폐쇄 원칙(OCP) 준수**: 상위 클래스의 알고리즘은 고정되어 있어서 변경에는 닫혀있고, 하위 클래스에서만 세부 구현을 통해 기능을 확장할 수 있어 변경에 유연하게 대응할 수 있다.

#### 단점

1. **상속의 한계**: 템플릿 메서드 패턴은 상속을 기반으로 하므로, 상속이 무리하게 사용되면 코드 구조가 복잡해지고 유지보수가 어려워질 수 있다. 자바 같은 언어에서는 다중 상속이 불가능해 이 패턴이 제약을 가질 수 있다.
2. **하위 클래스의 종속성 증가**: 하위 클래스가 상위 클래스에 종속되기 때문에, 상위 클래스가 변경되면 하위 클래스에도 영향을 미칠 수 있다.
3. **알고리즘 구조의 고정성**: 상위 클래스에서 알고리즘의 큰 구조가 고정되기 때문에, 큰 구조 자체를 바꾸는 것이 필요할 경우 템플릿 메서드 패턴이 적합하지 않을 수 있다.
4. **설계의 복잡성**: 알고리즘이 단순한 경우, 이 패턴을 사용하면 오히려 코드가 복잡해질수 있다.
