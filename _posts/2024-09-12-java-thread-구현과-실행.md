---
title: "[Java] Thread 구현과 실행"
date: 2024-09-12 23:50:44 +0900
categories: ["Java", "Java Language"]
tags: ["Runnable", "thread"]
render_with_liquid: false
thumbnail: /assets/img/posts/77/thumb.png
description: "스레드를 구현하는 방법은 Thread 클래스를 상속받는 방법과 Runnable 인터페이스를 구현하는 방법 두가지가 있다. Thread 클래스를 상속받으면 다른 클래스를 상속받지 못하기 때문에 Runnable 인터페이스를 구현하는 방법이 일반적이다."
image: /assets/img/posts/77/thumb.png
---

## Thread 구현

#### Thread 구현

스레드를 구현하는 방법은 **Thread 클래스를 상속받는 방법**과 **Runnable 인터페이스를 구현하는 방법** 두가지가 있다. **Thread 클래스를 상속받으면 다른 클래스를 상속받지 못하기 때문에 Runnable 인터페이스를 구현하는 방법이 일반적이다.** Runnable 인터페이스를 구현한 다른 클래스의 인스턴스를 참조할수 있기 때문에 변경에 용이하기도 하다.

Runnable 인터페이스는 오로지 run()만 정의되어 있는 간단한 인터페이스이다. run() 메서드의 구현부만 작성해주면 되는것이다.

위의 두 가지 방법 중에서 어떤 것을 선택할지라도, **스레드를 구현한다는 것은 run() 메서드의 구현부의 로직만 작성하면된다.** 그러나 Thread 클래스를 상속받은 경우와 Runnable 인터페이스를 구현한 경우의 인스턴스를 생성하는 방법은 다르다.

```java
class MyThread1 extends Thread {  
    @Override  
    public void run() {  
        for (int i = 0; i < 10; i++) {  
            System.out.println(getName()); // 조상인 Thread의 getName() 호출  
        }  
    }  
}  

class MyThread2 implements Runnable {  

    @Override  
    public void run() {  
        for (int i = 0; i < 10; i++) {  
            // Thread.currentThread(): 현재 실행중인 스레드 반환  
            System.out.println(Thread.currentThread().getName());  
        }  
    }  
}  

public class ThreadTest {  
    public static void main(String[] args) {  
        MyThread1 thread1 = new MyThread1(); // Thread의 자손 클래스의 인스턴스 생성  

        Runnable r = new MyThread2(); // Runnable을 구현한 클래스의 인스턴스를 생성  
        Thread thread2 = new Thread(r); // 생성자 Thread(Runnable task)

        // "Thread-0"과 "Thread-1"이 무작위로 번갈아가며 각각 10번씩 출력된다.  
        // 멀티스레딩 환경에서 두 스레드는 CPU 스케줄링에 따라 번갈아가며 실행된다.  
        thread1.start();  
        thread2.start();  
    }  
}
```

#### Thread 클래스로 부터 기능 제공 받기

위의 코드를 보사디피, Runnable 인터페이스를 구현한 인스턴스를 생성하고, 이를 Thread 클래스의 생성자의 파라매터로 제공해야한다. **Thread 클래스로부터 기능을 제공받기 위해서이다.**

다음 코드는 실제 Thread 클래스의 소스코드를 이해하기 쉽게 수정한 것이다. Thread 클래스의 필드(task)러 파라매터로 넘어온 인스턴스를 참조하면, Thread의 메서드 구현부에서 인스턴스의 run() 메서드를 호출할수 있게 된다.

```java
public class Thread {
    private Runnable task;

    public Thread(Runnable task) {
        this.task = task;
    }

    public void run() {
        if(r != null) {
            r.run();
        }
    }
}
```

이를 통해, **Thread 클래스의 상속하지 않고도 Thread 클래스로부터 기능을 제공받으며, 자신만의 스레드를 구현해서 스레드가 실행할 작업(run 메서드의 구현부)를 실행시킬수 있다.**

#### Thread 클래스의 task의 의미

Runnable 인터페이스를 구현한 인스턴스는 Thread 클래스의 생성자를 통해 task 파라매터로 전달된다. **Thread 클래스에서 task는 스레드가 실행할 작업을 의미한다.**

start() 메서드가 호출되면, run() 메서드 안의 코드가 독립적인 실행 흐름으로 동작하며, 그 코드가 수행하는 작업을 task라고 하는 것이다. 마찬가지로, Thread 클래스를 상속받은 인스턴스의 경우에도 run() 메서드 안의 코드가 task가 된다.

이처럼 Thread 클래스는 Runnable을 인터페이스 사용하여, JVM의 멀티스레드 환경에서 여러 task를 동시에 처리할 수 있도록 도와준다.

#### Thread의 참조

위의 코드에서 스레드를 구현한 각 클래스의 run() 메서드를 보면, 이 메서드가 실행되고 있는 스레드의 정보를 얻기 위해서 출력을 수행한다. 이를 위해서 MyThread1에서는 getName()와 MyThread2에서는Thread.currentThread().getName()을 호출하는 것을 알수 있다.

Thread 클래스를 상속받으면, 자손 클래스에서 조상인 Thread 클래스의 인스턴스 메서드를 직접 호출해서, **현재 실행중인 스레드의 정보를 직접 참조**할수 있다. Runnable로 구현하면 Thread 클래스의 static 메서드인 currentThread()를 호출을 통해, **현재 실행중인 스레드에 대한 참조를 간접적으로 얻어내야한다.** (currentThread 메서드는 네이티브 메서드이다.)

- static Thread.currentThread(): 현재 실행중인 스레드의 참조를 반환한다.
- String getName(): 현재 실행중인 스레드의 이름을 반환한다.

참고로 스레드의 이름은 생성자를 통해서도 지정 또는 변경할 수 있고, 스레드의 이름을 정하지 않으면 Thread-번호 포맷으로 이름이 정해진다.

---

## Thread의 실행

#### Thread 클래스의 start() 메서드 실행

스레드를 생성했다고 해서 자동으로 실행되는것은 아니다. 스레드 생성 후에 start() 메서드를 호출해야 스레드가 실행된다.

위의 ThreadTest 클래스에서 main 메서드를 보면, Thread 클래스의 인스턴스를 생성해주고 start() 메서드를 호출하였다. 다만, start() 메서드를 호출한다고 해서 바로 실행되는 것은 아니다. 실행 대기 상태에 있다가 해당 스레드의 차례가 되어야 실행된다. 스레드의 실행 순서는 OS의scheduler가 작성한 schedule에 의해서 결정된다. 자세한 내용은 [[Scheduling and Context Switching]]을 참고하면된다.

다음은 main 메서드를 실행시킨 결과이다. Thread-0과 Thread-1은 스케줄링에 따라 번갈아가며 실행되는 것을 알수 있다. 

![Thread 클래스의 start() 메서드 실행](/assets/img/posts/77/01.png)

MyThread1과 MyThread2의 인스턴스인 두 스레드가 CPU에서 번갈아가면서 실행되는 것이다. 멀티스레딩 환경에서는 스레드 간 실행 순서는 보장되지 않는다.

물론, 멀티 코어 프로세서에서는 동시에 실행될수 있지만, 일반적으로 다른 스레드들이 이미 CPU 코어 개수를 초과하여 사용 중인 경우에는 두 스레드가 번갈아가며 실행된다.

#### Thread의 start()와 run() 메서드

**스레드를 실행시킬 때, run()가 아닌 start()를 호출하는 이유는 무엇일까?**

main 메서드에서 run()을 호출하는 것은 **생성된 스레드를 실행시키는 것이 아니라, 단순히 클래스에 선언된 메서드를 호출**하는 것이다. 

![Thread의 start()와 run() 메서드](/assets/img/posts/77/02.png)

반면에, start()는 새로운 스레드가 작업을 실행하는데 필요한 call stack을 생성하고나서, run()을 호출해서 새로 생성된 call stack에 run()이 첫번째로 push되게 된다.

모든 스레드는 독립적인 작업을 수행하기 위해서 각 스레드마다 고유한 call stack이 필요하다. **따라서 새로운 스레드를 생성하고 실행시킬 때마다 새로운 call stack이 생성되고, 스레드가 종료되면 작업에 사용될 call stack은 소멸된다.**

다음의 위의 ThreadTest의 main 메서드의 실행과정이다. 

![Thread의 start()와 run() 메서드](/assets/img/posts/77/03.png)

1. 메인 스레드에서 main 메서드를 호출한다.
2. main 메서드에서 thread1.start()를 호출한다.
3. 새로운 스레드(MyThread1)를 생성하고, 스레드의 작업을 위한 call stack을 생성한다.
4. 새로 생성된 call stack에서 run()이 호출되어, 스레드가 독립된 공간에서 작업을 수행한다.
5. thread1.start() 메서드가 pop된다.
6. main 메서드에서 thread2.start()를 호출한다.
7. 새로운 스레드(MyThread2)를 생성하고, 스레드의 작업을 위한 call stack을 생성한다.
8. 새로 생성된 call stack에서 run()이 호출되어, 스레드가 독립된 공간에서 작업을 수행한다.
9. thread2.start() 메서드가 pop된다.

**이후, Call Stack이 3개이므로 3개의 스레드가 스케줄러가 정한 순서에 의해서 번갈아 가면서 실행된다.**

Call Stack에서 top에 있는 메서드가 현재 실행중인 메서드이고, 나머지 메서드들은 대기 상태인 것이다. 위의 그림처럼 스레드가 두개 이상일 때는 call stack의 top에 있는 메서드일지라도 대기 상태에 있을 수 있다. 한정된 CPU 자원을 사용하기엔 스레드 개수가 많을수 있기때문이다.

OS의 스케줄러는 실행 대기 중인 스레드들의 우선순위를 고려하여 실행순서와 실행시간을 결정하는데, 각 스레드들은 작성된 스케줄에 따라 자신의 순서가 되면 지정된 시간동안 작업을 수행한다. 이때, 주어진 시간동안 작업을 마치지 못한 스레드는 다시 자신의 차례가 돌아올때까지 대기 상태로 있게된다. run() 메서드의 수행이 종료되어 작업을 마친 스레드는 call stack이 모두 비워지고, 이때 스레드가 사용하던 call stack이 사라진다.

**start()와 run()를 호출했을때, 새로운 스레드가 생성되는지 확인하기 위한 코드이다. 예외를 발생시켜, 예외가 발생한 시점에서의 호출 스택을 볼수 있다.**

```java
public class ThreadThrow extends Thread {  
    @Override  
    public void run() {  
        throwException();  
    }  

    public void throwException() {  
        try {  
            throw new Exception();  
        } catch (Exception e) {  
            e.printStackTrace();  
        }  
    }  
}

public class ThreadStartTest {  
    public static void main(String[] args) {  
        ThreadThrow thread = new ThreadThrow();  
        thread.start();  
    }  
}

public class ThreadRunTest {  
    public static void main(String[] args) {  
        ThreadThrow thread = new ThreadThrow();  
        thread.run();  
    }  
}
```

ThreadStartTest 클래스에서 start()호출 결과, run 메서드가 스택의 최하단에 존재하는 것을 알수 있다. 즉, 새로운 스레드가 생성되고 스레드의 작업을 위한 call stack에 run()이 호출되었다는 것을 확인할수 있다.

```
java.lang.Exception
    at thread.startrun.ThreadThrow.throwException(ThreadThrow.java:11)
    at thread.startrun.ThreadThrow.run(ThreadThrow.java:6)
```

ThreadRunTest 클래스에서 run()호출 결과, main메서드가 스택의 최하단에 존재하는 것을 알수 있다. 즉, 새로운 스레드가 생성되지 않고 기존의 main 스레드에 run()이 호출되었다는 것을 확인할수 있다.

```
java.lang.Exception
    at thread.startrun.ThreadThrow.throwException(ThreadThrow.java:11)
    at thread.startrun.ThreadThrow.run(ThreadThrow.java:6)
    at thread.startrun.ThreadRunTest.main(ThreadRunTest.java:6)
```

#### main 스레드

앞에서도 언급했지만, main 메서드의 작업을 수행하는 스레드가 main 스레드이다. 프로그램이 실행되기 위해서 기본적으로 하나의 메인 스레드를 생성한다.

main 메서드가 수행을 마치더라도 다른 스레드가 아직 작업을 미치지 않은 상태라면 프로그램이 종료되지 않는다. 다음 코드에서 main 메서드에 마지막 코드라인에 "main thread end" 출력하도록 하였다.

```java
public static void main(String[] args) {  
    MyThread1 thread1 = new MyThread1(); // Thread의 자손 클래스의 인스턴스 생성  

    Runnable r = new MyThread2(); // Runnable을 구현한 클래스의 인스턴스를 생성  
    Thread thread2 = new Thread(r);  

    // "Thread-0"과 "Thread-1"이 무작위로 번갈아가며 각각 10번씩 출력된다.  
    // 멀티스레딩 환경에서 두 스레드는 CPU 스케줄링에 따라 번갈아가며 실행된다.  
    thread1.start();  
    thread2.start();  
    System.out.println("main thread end");  
}
```

thread2 스레드의 작업을 실행하기 전에 "main thread end"을 출력하고 main 메서드는 작업을 마쳤다. 하지만 프로그램을 모든 스레드 들이 종료되고 난 뒤에 "Process finished with exit code 0"가 콘솔에 출력된것을 알수 있다. 

![main 스레드](/assets/img/posts/77/04.png)

생성한 두 스레드가 asynchronous로 실행되어서, 메인 스레드의 call stack이 비워지고 call stack이 사라져도 프로그램이 종료되지 않은것이다. 

![main 스레드](/assets/img/posts/77/05.png)

**결국, 모든 스레드가 종료되어 하나도 없어야 프로그램을 종료되는 것이다.**

#### Thread의 실행시 유의할점

다음 코드를 실행시키면, IllegalThreadStateException 예외가 발생한다. 스레드를 생성하고 실행을 마치면 종료되기 때문이다. 즉, 하나의 스레드에 대해서 start() 메서드를 한번만 호출할수 있다.

```java
MyThread thread = new MyThread1(); // Thread의 자손 클래스의 인스턴스 생성  
thread.start();
thread.start();
```

스레드가 terminated 상태가 되면, OS의 scheduler는 스레드의 상태 정보를 나타내는 PCB를 scheduling queue에서 제거된다.

따라서 다시 스레드의 작업을 실행시키고 싶다면, 아래의 코드처럼 다시 스레드를 생성해서 실행해야한다.

```java
MyThread thread = new MyThread1(); // Thread 생성  
thread.start();

MyThread thread = new MyThread1(); // Thread 생성  
thread.start();
```

---

## Thread 클래스 살펴보기

다음 코드는 실제 Thread 클래스의 코드 일부이다.

```java
public class Thread implements Runnable {
    public Thread(Runnable task) {  
        this(null, null, 0, task, 0, null);  
    }

    private final FieldHolder holder;

    @SuppressWarnings("removal")  
    Thread(ThreadGroup g, String name, int characteristics, Runnable task,  
           long stackSize, AccessControlContext acc) {  

        Thread parent = currentThread();  
        boolean attached = (parent == this);   // primordial or JNI attached  

        if (attached) {  
            if (g == null) {  
                throw new InternalError("group cannot be null when attaching");  
            }  
            this.holder = new FieldHolder(g, task, stackSize, NORM_PRIORITY, false);  
        } else {  
            SecurityManager sm = System.getSecurityManager();  
            if (g == null) {  
                // the security manager can choose the thread group  
                if (sm != null) {  
                    g = sm.getThreadGroup();  
                }  

                // default to current thread's group  
                if (g == null) {  
                    g = parent.getThreadGroup();  
                }  
            }  

            // permission checks when creating a child Thread  
            if (sm != null) {  
                sm.checkAccess(g);  
                if (isCCLOverridden(getClass())) {  
                    sm.checkPermission(SecurityConstants.SUBCLASS_IMPLEMENTATION_PERMISSION);  
                }  
            }  

            int priority = Math.min(parent.getPriority(), g.getMaxPriority());  
            this.holder = new FieldHolder(g, task, stackSize, priority, parent.isDaemon());  
        }  

        if (attached && VM.initLevel() < 1) {  
            this.tid = 1;  // primordial thread  
        } else {  
            this.tid = ThreadIdentifiers.next();  
        }  
        this.name = (name != null) ? name : genThreadName();  

        if (acc != null) {  
            this.inheritedAccessControlContext = acc;  
        } else {  
            this.inheritedAccessControlContext = AccessController.getContext();  
        }  

        // thread locals  
        if (!attached) {  
            if ((characteristics & NO_INHERIT_THREAD_LOCALS) == 0) {  
                ThreadLocal.ThreadLocalMap parentMap = parent.inheritableThreadLocals;  
                if (parentMap != null && parentMap.size() > 0) {  
                    this.inheritableThreadLocals = ThreadLocal.createInheritedMap(parentMap);  
                }  
                if (VM.isBooted()) {  
                    this.contextClassLoader = contextClassLoader(parent);  
                }  
            } else if (VM.isBooted()) {  
                // default CCL to the system class loader when not inheriting  
                this.contextClassLoader = ClassLoader.getSystemClassLoader();  
            }  
        }  

        // special value to indicate this is a newly-created Thread  
        // Note that his must match the declaration in ScopedValue.    this.scopedValueBindings = NEW_THREAD_BINDINGS;  
    }

    // Additional fields for platform threads.  
    // All fields, except task, are accessed directly by the VM.
    private static class FieldHolder {  
        final ThreadGroup group;  
        final Runnable task;  
        final long stackSize;  
        volatile int priority;  
        volatile boolean daemon;  
        volatile int threadStatus;  

        FieldHolder(ThreadGroup group,  
                    Runnable task,  
                    long stackSize,  
                    int priority,  
                    boolean daemon) {  
            this.group = group;  
            this.task = task;  
            this.stackSize = stackSize;  
            this.priority = priority;  
            if (daemon)  
                this.daemon = true;  
        }  
    }

    @Override  
    public void run() {  
        Runnable task = holder.task;  
        if (task != null) {  
            Object bindings = scopedValueBindings();  
            runWith(bindings, task);  
        }  
    }

    @Hidden  
    @ForceInline  
    final void runWith(Object bindings, Runnable op) {  
        ensureMaterializedForStackWalk(bindings);  
        op.run();  
        Reference.reachabilityFence(bindings);  
    }

    /**  
     * Schedules this thread to begin execution. The thread will execute * independently of the current thread. * * <p> A thread can be started at most once. In particular, a thread can not  
     * be restarted after it has terminated. * * @throws IllegalThreadStateException if the thread was already started  
     */
     public void start() {  
        synchronized (this) {  
            // zero status corresponds to state "NEW".  
            if (holder.threadStatus != 0)  
                throw new IllegalThreadStateException();  
            start0(); // JVM이 OS의 네이티브 스레드를 생성 요청
        }  
    }

    private native void start0();
}
```

이전의 설명했다시피, Runnable 인터페이스를 구현한 인스턴스는 Thread 클래스의 생성자를 통해 task 파라매터로 전달되는 것을 알수 있다.

Thread 클래스의 여러 필드를 하나의 객체로 묶어서 관리하기위한 내부 클래스 FieldHolder의 인스턴스에서, Runnable 인터페이스를 구현한 인스턴스를 참조한다.

Thread의 run() 메서드 구현부에서 FieldHolder의 인스턴스를 참조하여, Runnable 인터페이스를 구현한 인스턴스의 run() 메서드를 호출하게 된다.

start() 메서드를 보면, Thread 객체가 생성(NEW) 상태가 아니라면, IllegalThreadStateException 애외를 발생하는 것을 알수 있다. 그리고 스레드가 생성(NEW) 상태라면, 네이티브 메서드인 start0()를 호출한다.

Thread 클래스의 start() 메서드를 호출하면 유저 스레드 생성을 하고, JVM의 JNI(Java Native Interface)를 통해서 네이티브 메서드(c, c++) start0()을 호출한다. 그러면 커널모드 전환을 위해서 링킹된 glibc 라이브러리(예: Linux)에서 시스템 콜의 wrapper 함수를 호출한다. 이후 OS의 Scheduler가 커널 스레드를 생성하고 유저 스레드와 1:1로 매핑한다. 그리고나서 커널 스레드가 OS의 스케줄러에 의해 ready에서 running 상태로 변경될때 run() 메서드가 호출되어 구현부 코드(task)를 실행한다. 

![Thread 클래스 살펴보기](/assets/img/posts/77/06.png)

Java에서는 커널 스레드와 유저 스레드가 1:1로 매핑되는 스레드 타입을 platform thread라 부른다. 각 유저 스레드는 커널 스레드의 관리 하에 들어가므로 **OS가 제공하는 스케줄링 및 자원 할당의 기능**을 그대로 제공받을수 있다.

---

- 참고
  - 자바의 정석 (남궁성 지음)
