---
title: "[Java] 추상 클래스와 메서드 (Abstract)"
date: 2024-06-23 21:25:29 +0900
categories: ["Java", "Java Language"]
tags: ["abstract"]
render_with_liquid: false
thumbnail: /assets/img/posts/37/thumb.png
description: "클래스를 설계도에 비유한다면, 추상 클래스는 큰 틀에서의 규격만 잡아놓은 설계도에 가깝다. 이는 구현부가 작성되지 않은 메서드를 포함할수 있다는 의미이다. 추상 클래스는 상속을 통해서 하위 클래스에서 구현할 수 있다. 추상 클래스는 클래스로서의 역할을 다"
image: /assets/img/posts/37/thumb.png
---

## 추상 클래스

**클래스를 설계도에 비유한다면, 추상 클래스는 큰 틀에서의 규격만 잡아놓은 설계도에 가깝다. 이는 구현부가 작성되지 않은 메서드를 포함할수 있다는 의미이다.**

추상 클래스는 상속을 통해서 하위 클래스에서 구현할 수 있다. 추상 클래스는 클래스로서의 역할을 다 못하지만, 새로운 클래스를 작성하는데 있어서 기저가 되는 설계도이다. **예를들면, 기능 차이에 따라 여러 모델의 냉장고가 있더라도 설계도는 거의 동일할 것이다. 이러한 공통적인 부분에 대한 설계도를 그려놓으면, 해당 설계도를 바탕으로 각 모델에 맞게 설계도를 완성 후에 실제 제품을 생상할 수 있다.**

---

## 추상 메서드

메서드는 선언부와 구현부로 구현되있고, 추상 메서드는 선언부만 작성한다. 즉, 설계만 해놓고 실제 수행될 내용을 작성하지 않는다. 실제 수행될 내용인 구현부는 상속 받는 클래스에 따라 달라질 수 있기 때문이다. **따라서 추상 메서드에 어떤 기능을 수행할 목적으로 작성 되었는지 주석을 통해 알려주고, 수행될 내용을 상속받은 클래스에 맞게 구현하는 것이다.**

**추상 클래스로부터 상속 받는 자식 클래스는 오버라이딩을 통해 추상 클래스의 추상 메서드를 모두 구현해야한다.** 만일, 자식 클래스에서 추상 메서드를 구현하지 않은 메서드가 하나라도 존재하면, 이 또한 추상 클래스이기 때문에 추상 클래스로 지정해야한다.

**메서드 구현부보다 메서드 선언부가 더 중요하다. 메서드가 수행하는 작업에 대한 네이밍, 해당 작업 수행에 필요한 매개변수의 타입과 이름과 반환타입을 명확히 결정해야하기 때문이다. 이를 통해, 메서드를 구현하는 쪽에서는 명확한 메서드 선언부만을 보고도 어떤 기능을 수행하도록 구현할지 알수 있기 때문이다**.

---

## 추상 클래스의 작성

추상화는 클래스간의 공통점을 찾아내서 공통의 상위 클래스를 만드는 작업이다.

구체화는 상속을 통해 클래스를 구현, 확장하는 작업이다.

상위 계층의 클래스를 올라갈수록 추상화가 심해지고 하위 계층의 클래스로 내려갈수록 구체화가 심해진다. 즉, 상위 클래스로 올라갈수록 공통적인 요소가 남게되고 하위 클래스로 갈수록 세분화된다.

아래의 예시 코드는 추상 클래스인 Player이다. 해당 클래스는 CDPlayer나 AudioPlayer 클래스를 생성할때 좋은 설계도로써 쓸수 있을 것이다.

```java
abstract class Player {  
    boolean pause;  // 일시 정지 상태를 저장하기 위한 변수  
    protected int currentPos; // 현재 play 되고 있는 위치를 저장하기 위한 변수  

    // 추상 클래스도 멤버 변수가 존재하기 때문에 생성자 필요  
    Player() {  
        pause = false;  
        currentPos = 0;  
    }  

    /* 지정된 위치인 pos에서 재생을 시작하는 기능이 수행되도록 작성 필요  */    
    abstract void play(int pos);  

    /* 재생을 즉시 멈추는 기능을 수행하도록 작성 필요 */
    abstract void stop();  

    void play() {  
        play(currentPos); // 메서드 내에 추상 메서드를 사용할 수 있다.  
    }  

    void pause() {  
        if (pause) {  
            pause = false;  
            play(currentPos);  
        } else {  
            pause = true;  
            stop();  
        }  
    }  

}

class CDPlayer extends Player {  
    @Override  
    void play(int pos) {  
        currentPos = pos; // 현재 위치 갱신  
    }  

    @Override  
    void stop() {  

    }  

    int currentTrack;  

    void nextTrack() {  
        currentTrack++;  
    }  

    void prevTrack() {  
        if (currentTrack > 1) {  
            currentTrack--;  
        }  
    }  
}
```

위의 추상 클래스 Player 에서 play(int pos)과 stop() 메서드를 추상 메서드가 아닌, 아래 처럼 일반 클래스에 구현부의 코드가 없는 일반 메서드로 정의할 수도 있다. 그러나 추상 메서드는 하위 클래스가 반드시 오바라이딩하여 구현해야하는 메서드로 간주되지만, 일반 메서드로 정의하고 body에 코드가 존재하지 않으면 자식 클래스는 메서드가 온전히 구현된것으로 인식한다. 그래서 해당 메서드를 오버라이딩 하지 않을수 있다. **즉, 추상 메서드는 하위 클래스에서 메서드의 구현을 강제하기 위하여 지정하는 것이다.**

```java
class Player {  
    //...

    void play(int pos) { }
    void stop() { }
}
```

아래의 코드 예시는 Marine, Tanek, Dropship는 모두 추상 클래스 Unit을 상속한 클래스이다. Unit은 구체화할 필요가 없는 추상 클래스로 정의하는 것이 올바르고, 하위 클래스는 상위 객체로부터 추상 메서드를 모두 물려받아 동일한 동작을 수행할 수 있도록한다. 추상 메서드 move(int x, int y)를 각 유닛의 특성에 맞게 움직이는 속도나 보폭을 구체화 시킬수 있다.

```java
abstract class Unit {  
    int x, y;  
    abstract void move(int x, int y);  
    abstract void stop();  
}  

class Marine extends Unit {  
    @Override  
    void move(int x, int y) {  }  

    @Override  
    void stop() {  }  

    void stimPack() {}  
}  

class Tank extends Unit {  
    @Override  
    void move(int x, int y) {  

    }  
    @Override  
    void stop() {  }  

    void changeMode() { }  
}  

class Dropship extends Unit {  
    @Override  
    void move(int x, int y) {  }  

    @Override  
    void stop() {  }  

    void load() { }  
    void unload() { }  
}

public class UnitTest {  
    public static void main(String[] args) {  
        Unit[] units = new Unit[3];  
        units[0] = new Dropship();  
        units[1] = new Marine();  
        units[2] = new Tank();  

        for (Unit unit : units) {  
            unit.move(100, 100);  
        }  
    }  
}
```

그리고 공통 상위 클래스인 Unit 클래스 타입의 배열을 선언하여 여러 유닛 객체들을 저장할 수 있다. Unit 클래스 타입의 배열 참조변수로 각 유닛의 move(int x, int y) 메서드를 호출하여, 여러 유닛들을 드래그해서 한번에 동일한 지점까지 움직이게하는 기능도 구현할 수 있다.

---

챰고 자료

- 자바의 정석 (남궁성 지음)
