---
title: "전반적인 Spring 생태계 이해 (5) - DB 접근과 JDBC"
date: 2024-07-29 22:37:02 +0900
categories: ["Spring"]
tags: ["Connection Pool", "Connection Pooling", "DriverManager", "JDBC", "JDBC DRIVER", "datasource", "db 접근 기술", "hikariCP", "transaction", "transaction synchronization"]
render_with_liquid: false
thumbnail: /assets/img/posts/61/thumb.png
description: "전반적인 Spring 생태계 이해 (4) - 웹 MVC 글에서 웹 애플레케이션 계층의 모든 클래스를 구현했다. 다음으로 기존으 메모리 저장용 Reposotiory에서 실제 DB 접근 로직을 작성하기 위해, java 애플케이션 서버에서 DB 서버로의 접근에 대한 중요"
image: /assets/img/posts/61/thumb.png
---

[전반적인 Spring 생태계 이해 (4) - 웹 MVC](/posts/전반적인-spring-생태계-이해-4-웹-mvc/) 글에서 웹 애플레케이션 계층의 모든 클래스를 구현했다. 다음으로 기존으 메모리 저장용 Reposotiory에서 실제 DB 접근 로직을 작성하기 위해, java 애플케이션 서버에서 DB 서버로의 접근에 대한 중요 내용을 다루었다.

---

## 여러 종류의 데이터베이스 접근에 따른 문제점과 해결

클라이언트(애플리케이션 서버)에서 데이터베이스 서버와의 상호작용하는 기능은 크게 3가지로 나뉜다.

1. 애플리케이션 서버가 DB 서버로부터 연결된다.
2. 애플리케이션 서버가 DB 서버로 SQL문을 전달하고 DB 서버는 SQL문을 수행한 결과를 애플리케이션 서버에게 응답한다.
3. 애플리케이션 서버가 DB 서버로부터 연결 끊는다.

따라서 위의 기능을 하는 3가지 메서드가 필요할 것이다. 이러한 메서드가 각 데이터베이스 회사마다 다르다면, 애플리케이션 서버에서의 DB 접근 메서드는 데이터베이스 벤더사마다 다르게 작성해야할 것이다.

그러나 애플리케이션 서버에서 데이터베이스 접근에 대한 인터페이스를 정의하고 접근 메서드를 호출하도록 프로그램을 작성하면, 사용하는 데이터베이스의 종류가 변경되어도 프로그램을 변경하지 않아도 된다. 단, 각 데이터베이스 회사에서 DB 접근 인터페이스를 구현한 클래스를 제공해야한다.

여기서 데이터베이스 접근에 대한 인터페이스를 드라이버(Driver)라고 하며, 어떠한 시스템에서 다른 다양한 시스템간의 통신의 통합을 위한 구성 요소이다. 운영 체제와 각기 다른 입출력 디바이스와도 통신할때도 드라이버가 필요했던 경험이 있었을 것이다.

이에 대한 예시로 코드를 작성하였다. 데이터베이스 접근에 대한 인터페이스 DataBaseDriver를 작성하고, 이를 각 DB 벤더사(Mysql, Postresql)마다 구현한 클래스(MySQLDataBaseDriver, PostgreSQLDataBaseDriver)를 제공한다. 그려면 Application에서는 DataBaseDriver의 메서드를 통해서 여러 DB 접근 관련 메서드를 통일시켜 호출할수 있다.

```java
// 데이터베이스 드바이버 관련 인터페이스 정의  
interface DataBaseDriver {  
    void connect();  
    void disconnect();  
    void executeQuery(String query);  
}

// MySQL 데이터베이스 드라이버 구현 클래스  
class MySQLDataBaseDriver implements DataBaseDriver {  
    @Override  
    public void connect() {  
        // MySQL 연결 로직  
        mysqlConnect();  
    }  

    @Override  
    public void disconnect() {  
        // MySQL 연결 해제 로직  
        mysqlDisconnect();  
    }  

    @Override  
    public void executeQuery(String query) {  
        // MySQL 쿼리 실행 로직  
        mysqlExecuteQuery(query);  
    }  

    private void mysqlConnect() {  
        System.out.println("Connecting to MySQL database...");  
    }  

    private void mysqlDisconnect() {  
        System.out.println("Disconnecting from MySQL database...");  
    }  

    private void mysqlExecuteQuery(String query) {  
        System.out.println("Executing query on MySQL database: " + query);  
    }  
}

// PostgreSQL 데이터베이스 드라이버 구현 클래스  
class PostgreSQLDataBaseDriver implements DataBaseDriver {  
    @Override  
    public void connect() {  
        // PostgreSQL 연결 로직  
        postresqlConnect();  
    }  

    @Override  
    public void disconnect() {  
        // PostgreSQL 연결 해제 로직  
        postrsqlDisconnect();  
    }  

    @Override  
    public void executeQuery(String query) {  
        // PostgreSQL 쿼리 실행 로직  
        postrsqlExecuteQuery(query);  
    }  

    private void postresqlConnect() {  
        System.out.println("Connecting to PostgreSQL database...");  
    }  

    private void postrsqlDisconnect() {  
        System.out.println("Disconnecting from PostgreSQL database...");  
    }  

    private void postrsqlExecuteQuery(String query) {  
        System.out.println("Executing query on PostgreSQL database: " + query);  
    }  
}

// 데이터베이스와 연동하는 애플리케이션  
public class Application {  
    private DataBaseDriver database;  

    public Application(DataBaseDriver database) {  
        this.database = database;  
    }  

    public void connect() {  
        database.connect();  
    }  

    public void disconnect() {  
        database.disconnect();  
    }  

    public void executeQuery(String query) {  
        database.executeQuery(query);  
    }  
}

// 데이터베이스 드라이버 테스트
public class DataBaseTest {  
    public static void main(String[] args) {  
        MySQLDataBaseDriver mysqlDBDriver = new MySQLDataBaseDriver();  
        PostgreSQLDataBaseDriver postgreSQLDBDriver = new PostgreSQLDataBaseDriver();  

        Application app1 = new Application(mysqlDBDriver);  
        app1.connect();  
        app1.executeQuery("SELECT * FROM users;");  

        Application app2 = new Application(postgreSQLDBDriver);  
        app2.connect();  
        app2.executeQuery("SELECT * FROM users;");  

        app1.disconnect();  
        app2.disconnect();  
    }  
}
```

이렇게 자바 애플리케이션 서버에서 다양한 데이터베이스 간의 통신의 통합을 위해서 자바 진영에는 JDBC(Java Database Connectivity) 접근 기술이 있다. JDBC 드라이버 인터페이스를 포함한 JDBC API를 사용하여 DB에 접근 작업을 수행할 수 있으며, 각 DB 벤더사는 JDBC 드라이버 인터페이스 구현체를 제공한다.

---

## JDBC(Java Database Connectivity)를 통한 DB 접근

#### JDBC란?

JDBC(Java Database Connectivity)는 java 애플리케이션이 다양한 데이터베이스와 연결할 수 있도록 해주는 표준 API이다. 

![JDBC란?](/assets/img/posts/61/01.png)

JDBC는 표준 인터페이스인 Driver를 정의하고 각 데이터베이스 벤더사에서는 JDBC Driver 인터페이스를 구현한 클래스를 작성해서 제공한다. 그러면 자바 애플리케이션은 여러 데이터베이스와 상호작용하는 방법을 통일할 수 있게된다. 이처럼 각 DBMS에 맞는 JDBC의 Driver 구현체만 변경하면 다른 데이터베이스로 쉽게 전환할 수 있다.

```java
// java/sql/Driver.java
public interface Driver {  

     Connection connect(String url, java.util.Properties info)  
        throws SQLException;  

     boolean acceptsURL(String url) throws SQLException;  

     DriverPropertyInfo[] getPropertyInfo(String url, java.util.Properties info) throws SQLException; 

     int getMajorVersion();  

     int getMinorVersion();  

     boolean jdbcCompliant();  

    //------------------------- JDBC 4.1 -----------------------------------  
     public Logger getParentLogger() throws SQLFeatureNotSupportedException;  
}
```

#### DriverManager를 사용하여 데이터베이스 연결 설정

JDBC DriverManager는 애플리케이션 내에서 여러 JDBC Driver를 관리하고, 데이터베이스 연결 URL, 사용자 이름, 비밀번호 등을 사용하여 일치하는 DB 드라이버 구현체 선택하여 로드한다. 

![DriverManager를 사용하여 데이터베이스 연결 설정](/assets/img/posts/61/02.png)

DriverManager를 통하여 해당 DB의 Driver 구현체를 사용하여 데이터베이스 연결을 설정하고 서버 애플리케이션에 Connection 구현체를 반환한다. 이 커넥션 객체는 특정 데이터베이스와의 TCP 세션을 나타내며, SQL 문을 실행하고 트랜잭션을 관리하는데 사용된다. 커넥션을 통한 모든 요청은 이 세션을 통해서 실행하게 된다. 

![DriverManager를 사용하여 데이터베이스 연결 설정](/assets/img/posts/61/03.png)

사용자의 요청에 의해서 클라이언트(애플리케이션 서버)의 커넥션으로 SQL을 전달하면, 이에 해당하는 DB 커넥션에 연결된 세션이 SQL을 전달받는다. 이후 세션이 데이터베이스 서버의 SQL 엔진에 전달하고, SQL 엔진이 이를 실행한다.   
  
이처럼 세션을 통해 SQL 실행 뿐만아니라, 트랜잭션을 시작하고, 커밋 또는 롤백을 통해 트랜잭션을 종료한다. 그리고 이후에 새로운 트랜잭션을 다시 시작할 수 있다. 이후, 사용자가 커넥션을 닫거나, 또는 DBA(DB 관리자)가 세션을 강제로 종료하면 세션은 종료된다.

DriverManager의 코드에서 Connection con = aDriver.driver.connect(url, info);를 보면, Driver 구현체를 사용하여 데이터베이스 연결을 설정하는 것을 알수 있다.

```java
package java.sql;

public class DriverManager {  
    // List of registered JDBC drivers  
    private static final CopyOnWriteArrayList<DriverInfo> registeredDrivers = new CopyOnWriteArrayList<>();  
    private static volatile int loginTimeout = 0;  
    private static volatile java.io.PrintWriter logWriter = null;  
    private static volatile java.io.PrintStream logStream = null;  
    // Used in println() to synchronize logWriter  
    private static final Object logSync = new Object();  
    // Used in ensureDriversInitialized() to synchronize driversInitialized  
    private static final Object lockForInitDrivers = new Object();  
    private static volatile boolean driversInitialized;  
    private static final String JDBC_DRIVERS_PROPERTY = "jdbc.drivers";  

    /* Prevent the DriverManager class from being instantiated. */  
    private DriverManager(){}  

   @CallerSensitive  
    public static Connection getConnection(String url,  
        java.util.Properties info) throws SQLException {  

        return (getConnection(url, info, Reflection.getCallerClass()));  
    }  

    @CallerSensitiveAdapter  
    private static Connection getConnection(  
        String url, java.util.Properties info, Class<?> caller) throws SQLException {  
        /*  
         * When callerCl is null, we should check the application's     * (which is invoking this class indirectly)     * classloader, so that the JDBC driver class outside rt.jar     * can be loaded from here.     */    ClassLoader callerCL = caller != null ? caller.getClassLoader() : null;  
        if (callerCL == null || callerCL == ClassLoader.getPlatformClassLoader()) {  
            callerCL = Thread.currentThread().getContextClassLoader();  
        }  

        if (url == null) {  
            throw new SQLException("The url cannot be null", "08001");  
        }  

        println("DriverManager.getConnection(\"" + url + "\")");  

        ensureDriversInitialized();  

        // Walk through the loaded registeredDrivers attempting to make a connection.  
        // Remember the first exception that gets raised so we can reraise it.    SQLException reason = null;  

        for (DriverInfo aDriver : registeredDrivers) {  
            // If the caller does not have permission to load the driver then  
            // skip it.        if (isDriverAllowed(aDriver.driver, callerCL)) {  
                try {  
                    println("    trying " + aDriver.driver.getClass().getName());  
                    Connection con = aDriver.driver.connect(url, info);  
                    if (con != null) {  
                        // Success!  
                        println("getConnection returning " + aDriver.driver.getClass().getName());  
                        return (con);  
                    }  
                } catch (SQLException ex) {  
                    if (reason == null) {  
                        reason = ex;  
                    }  
                }  

            } else {  
                println("    skipping: " + aDriver.driver.getClass().getName());  
            }  

        }  

        // if we got here nobody could connect.  
        if (reason != null)    {  
            println("getConnection failed: " + reason);  
            throw reason;  
        }  

        println("getConnection: no suitable driver found for "+ url);  
        throw new SQLException("No suitable driver found for "+ url, "08001");  
    }

}
```

#### DataSource를 사용하여 데이터베이스 연결을 설정

DriverManager와 DataSource는 모두 JDBC API를 사용하여 Java에서 여러 데이터베이스의 커넥션을 설정하는데 사용된다. 허나, DriverManager는 클래스이고 DataSource는 인터페이스이다. 

**DriverManager은 단순한 DB 커넥션을 설정하는데 사용되지만, DataSource는 데이터베이스 연결을 재사용할 수 있도록 커넥션 풀링(Connection Pooling) 구현체를 지원한다. 커넥션 풀링 기능을 제공하는 HikariCP, Apache DBCP, C3P0 등 다양한 커넥션 풀링 라이브러리를 지원하기 위해서 DataSource가 인터페이스인 것이다.** 

![DataSource를 사용하여 데이터베이스 연결을 설정](/assets/img/posts/61/04.png)

다음은 DataSource 코드이며, DB 연결 메서드(getConnection)가 정의되어 있는 인터페이스인 것을 알수 잇다.

```java
// javax/sql/DataSource.java
package javax.sql;

public interface DataSource  extends CommonDataSource, Wrapper {  

  Connection getConnection() throws SQLException;  

  Connection getConnection(String username, String password)  
    throws SQLException;  

  java.io.PrintWriter getLogWriter() throws SQLException;  

  @Override  
  void setLogWriter(java.io.PrintWriter out) throws SQLException;  

  @Override  
  void setLoginTimeout(int seconds) throws SQLException;  

  @Override  
  int getLoginTimeout() throws SQLException;  

  // JDBC 4.3  

  default ConnectionBuilder createConnectionBuilder() throws SQLException {  
        throw new SQLFeatureNotSupportedException("createConnectionBuilder not implemented");  
  };  
}
```

**그리하여 DataSource는 DriverManager 대신 사용되고 DataSourceUtils 클래스를 통해 Spring 프레임워크와 통합된다. 이는 스프링 프레임워크(org.springframework.transaction.support)에서 TransactionSynchronizationManager으로 트랜잭션 동기화를 지원하여, 트랜잭션의 시작부터 끝날 때까지(커밋되거나 롤백될 때까지) 같은 연결(동일한 Connection 구현체) 을 사용하도록 하는 것이다. 이를 통해 애플리케이션의 트랜잭션 처리의 복잡성을 줄이고 안전하게 처리되도록한다.**

![DataSource를 사용하여 데이터베이스 연결을 설정](/assets/img/posts/61/05.png)

다음은 DataSourceUtils 추상 클래스의 코드이며, getConnection 메서드를 통해 연결 객체(Connection)를 가져오는 것을 알수있다. 다만, 실제 연결 객체를 가져오는 doGetConnection 메서드이고, 트랜잭션 동기화 설정이 있을시에, DB 연결을 트랜잭션과 동기화 하여서, 트랜잭션이 완료될 때까지 해당 연결이 적절히 관리되도록 보장하는 코드를 볼수 있다.

```java
package org.springframework.jdbc.datasource;

public abstract class DataSourceUtils {  
    public static final int CONNECTION_SYNCHRONIZATION_ORDER = 1000;  
    private static final Log logger = LogFactory.getLog(DataSourceUtils.class);  

    public DataSourceUtils() {  
    }  

    public static Connection getConnection(DataSource dataSource) throws CannotGetJdbcConnectionException {  
        try {  
            return doGetConnection(dataSource);  
        } catch (SQLException var2) {  
            SQLException ex = var2;  
            throw new CannotGetJdbcConnectionException("Failed to obtain JDBC Connection", ex);  
        } catch (IllegalStateException var3) {  
            IllegalStateException ex = var3;  
            throw new CannotGetJdbcConnectionException("Failed to obtain JDBC Connection", ex);  
        }  
    }  

    public static Connection doGetConnection(DataSource dataSource) throws SQLException {  
        Assert.notNull(dataSource, "No DataSource specified");  
        ConnectionHolder conHolder = (ConnectionHolder)TransactionSynchronizationManager.getResource(dataSource);  
        if (conHolder == null || !conHolder.hasConnection() && !conHolder.isSynchronizedWithTransaction()) {  
            logger.debug("Fetching JDBC Connection from DataSource");  
            Connection con = fetchConnection(dataSource);  
            if (TransactionSynchronizationManager.isSynchronizationActive()) {  
                try {  
                    ConnectionHolder holderToUse = conHolder;  
                    if (holderToUse == null) {  
                        holderToUse = new ConnectionHolder(con);  
                    } else {  
                        holderToUse.setConnection(con);  
                    }  

                    holderToUse.requested();  
                    TransactionSynchronizationManager.registerSynchronization(new ConnectionSynchronization(holderToUse, dataSource));  
                    holderToUse.setSynchronizedWithTransaction(true);  
                    if (holderToUse != conHolder) {  
                        TransactionSynchronizationManager.bindResource(dataSource, holderToUse);  
                    }  
                } catch (RuntimeException var4) {  
                    RuntimeException ex = var4;  
                    releaseConnection(con, dataSource);  
                    throw ex;  
                }  
            }  

            return con;  
        } else {  
            conHolder.requested();  
            if (!conHolder.hasConnection()) {  
                logger.debug("Fetching resumed JDBC Connection from DataSource");  
                conHolder.setConnection(fetchConnection(dataSource));  
            }  

            return conHolder.getConnection();  
        }  
    }
}
```

다만, DriverManager 와 마찬가지로 커넥션 풀링 구현체(DataSource 구현체)는 내부적으로 인터페이스인 DB 드라이버를 사용하여 다양한 데이터베이스 Connection 구현체를 생성한다. 그러나 DriverManager에서는 생선된 커넥션 구현체를 바로 애플리케이션 로직에 반환하지만, DataSource를 통한 커넥션 풀링을 사용하면 이 커넥션 구현체를 커넥션 풀에 반환한다. 

![DataSource를 사용하여 데이터베이스 연결을 설정](/assets/img/posts/61/06.png)

그리고 애플리케이션 로직은 커넥션 풀을 통해 이미 생성되어 있는 커넥션 구현체를 참조하여 그냥 가져다 쓰기만 하면 된다. 커넥션 풀에 커넥션을 요청하면 커넥션 풀은 자신이 가지고 있는 커넥션 중에 하나를 반환한다. 

![DataSource를 사용하여 데이터베이스 연결을 설정](/assets/img/posts/61/07.png)

**커넥션 풀링을 사용하는 이유는 Connection 구현체를 생성하는 비용이 비싸기 때문이다. 애플리케이션과 DB의 연결 비용은 다음과 같다.**

1. **네트워크 통신**: 애플리케이션과 데이터베이스 서버 간의 TCP/IP 네트워크 연결을 설정하는 데 시간 소요 발생한다.
2. **인증 및 권한 확인**: 연결을 설정하는 과정에서 데이터베이스 서버는 클라이언트의 인증 정보를 확인하고 권한을 검사해야하므로 CPU와 메모리 자원을 소모한다.
3. **TCP/IP 소켓 생성**: 소켓은 운영 체제의 리소스를 사용하므로 많은 수의 소켓을 생성 및 관리는 시스템에 부담이 된다.
4. **초기화 및 설정**: 세션 설정, 트랜잭션 격리 수준 설정 등 초기화 작업에서 자원을 소모한다.
5. **데이터베이스 리소스 할당**: 데이터베이스 서버는 각 연결에 대해 메모리, 스레드 등 다양한 리소스를 할당 비용이 발생한다.

그리하여 커넥션 풀링을 사용해서 미리 일정 수의 연결을 생성해 두고, 애플리케이션에서 필요할 때마다 이를 재사용한다. 이를 통해, 새로운 연결을 생성하는 비용을 절감하고 애플리케이션의 성능을 향상시킬 수 있다. 

![DataSource를 사용하여 데이터베이스 연결을 설정](/assets/img/posts/61/08.png)

현대 애플리케이션에는 대부분 커넥션 풀링을 쓰고, 스프링 부트에 기본으로 내장되어 있는 HikariCP 커넥션 풀링 라이브러리를 사용한다.

다음은 HikariCP 라이브러리의 HikariDataSource 클래스이며, 이 코드를 보면 위의 내용이 이해가 갈것이다.

```java
package com.zaxxer.hikari;

public class HikariDataSource extends HikariConfig implements DataSource, Closeable {  
    private static final Logger LOGGER = LoggerFactory.getLogger(HikariDataSource.class);  
    private final AtomicBoolean isShutdown = new AtomicBoolean();  
    private final HikariPool fastPathPool;  
    private volatile HikariPool pool;  

    public HikariDataSource() {  
        this.fastPathPool = null;  
    }  

    public HikariDataSource(HikariConfig configuration) {  
        configuration.validate();  
        configuration.copyStateTo(this);  
        LOGGER.info("{} - Starting...", configuration.getPoolName());  
        this.pool = this.fastPathPool = new HikariPool(this);  
        LOGGER.info("{} - Start completed.", configuration.getPoolName());  
        this.seal();  
    }  

    public Connection getConnection() throws SQLException {  
        if (this.isClosed()) {  
            throw new SQLException("HikariDataSource " + this + " has been closed.");  
        } else if (this.fastPathPool != null) {  
            return this.fastPathPool.getConnection();  
        } else {  
            HikariPool result = this.pool;  
            if (result == null) {  
                synchronized(this) {  
                    result = this.pool;  
                    if (result == null) {  
                        this.validate();  
                        LOGGER.info("{} - Starting...", this.getPoolName());  

                        try {  
                            this.pool = result = new HikariPool(this);  
                            this.seal();  
                        } catch (HikariPool.PoolInitializationException var5) {  
                            HikariPool.PoolInitializationException pie = var5;  
                            if (pie.getCause() instanceof SQLException) {  
                                throw (SQLException)pie.getCause();  
                            }  

                            throw pie;  
                        }  

                        LOGGER.info("{} - Start completed.", this.getPoolName());  
                    }  
                }  
            }  

            return result.getConnection();  
        }  
    }  

    public Connection getConnection(String username, String password) throws SQLException {  
        throw new SQLFeatureNotSupportedException();  
    }
}
```

HikariDataSource은 DataSource 구현한 빈이며, 스프링에 컨테이너에 의해 자동으로 의존성 주입된다. HikariDataSource 객체는 데이터베이스 연결을 관리하고, 필요할 때마다 커넥션 풀(HikariPool)에서 커넥션을 제공하며, 사용을 마친 커넥션을 풀로 반환한다.

HikariConfig는 HikariCP 커넥션 풀의 설정을 관리하는 데 사용되는 객체이며, 설정이 완료된 HikariConfig 객체를 HikariDataSource 생성자에 전달하여 커넥션 풀을 초기화한다.

---

**참고**

- 김영한 스프링 입문 - 코드로 배우는 스프링 부트, 웹 MVC, DB 접근 기술
