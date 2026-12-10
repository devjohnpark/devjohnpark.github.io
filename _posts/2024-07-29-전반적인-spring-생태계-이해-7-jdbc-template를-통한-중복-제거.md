---
title: "전반적인 Spring 생태계 이해 (7) - JDBC Template를 통한 중복 제거"
date: 2024-07-29 22:57:16 +0900
categories: ["Spring"]
tags: ["JDBC TEMPLATE", "Template method pattern", "callback interface", "callback method"]
render_with_liquid: false
tistory_url: "https://devjohnpark.tistory.com/entry/%EC%A0%84%EB%B0%98%EC%A0%81%EC%9D%B8-Spring-%EC%83%9D%ED%83%9C%EA%B3%84-%EC%9D%B4%ED%95%B4-7-JDBC-Template%EB%A5%BC-%ED%86%B5%ED%95%9C-%EC%A4%91%EB%B3%B5-%EC%A0%9C%EA%B1%B0"
---

[전반적인 Spring 생태계 이해 (6) - JDBC를 통한 DB 접근 로직 구현](https://devjohnpark.tistory.com/entry/%EC%A0%84%EB%B0%98%EC%A0%81%EC%9D%B8-Spring-%EC%83%9D%ED%83%9C%EA%B3%84-%EC%9D%B4%ED%95%B4-5-DB-%EC%A0%91%EA%B7%BC%EA%B3%BC-JDBC) 글에서 JDBC를 사용하여 DB 접근 로직을 작성하였다. 하지만 반복되는 중복 코드로 인해 생산성이 떨어졌다. 이를 해결하기 위해 JDBC Template 라이브러리를 도입해보도록한다. JDBC Template는 실무에서도 많이 쓰인다고 한다. 참고로 JDBC Template은 Mybatis와 비슷한 라이브러리라고 한다.

---

## JDBC Template

위에서 순수 JDBC로 DB 변경 작업을 하였을때, JDBC API 호출 코드에서 반복적인 코드를 제거해준다. 메서드마다 Connection, PreparedStatement, ResultSet, close()을 사용한 코드가 반복적으로 작성했었는데, 스프링 프레임워크에서 제공하는 JDBC Temaplate 라이브러리로 이를 제거를 할수 있다. JDBC Temaplate 라이브러리는 [템플릿 메서드 패턴(Template Method Pattern)](https://devjohnpark.tistory.com/entry/%ED%85%9C%ED%94%8C%EB%A6%BF-%EB%A9%94%EC%84%9C%EB%93%9C-%ED%8C%A8%ED%84%B4Template-Method-Pattern)을 사용하여 반복적인 코드를 제거하면서도 유연하게 구현하였기 때문이다. 허나, JDBC Template을 사용하여도 SQL문은 개발자가 직접 작성해야한다.

#### 스프링 부트 애플리케이션에 JDBC 라이브러리 추가 설정

JDBC Template는 JDBC 라이브러리에 포함되어있다. build.gradle 파일에 아래의 의존성 스크립트 추가해주면 된다.

```nginx
dependencies {
    implementation 'org.springframework.boot:spring-boot-starter-jdbc'
}
```

다음은 이전의 순수 JDBC로 구현한것을 JDBC Template를 사용하여 구현한것이다.

```java
package com.hello_spring.hello_spring.repository;  

import com.hello_spring.hello_spring.domain.Member;  
import org.springframework.beans.factory.annotation.Autowired;  
import org.springframework.jdbc.core.JdbcTemplate;  
import org.springframework.jdbc.core.RowMapper;  
import org.springframework.jdbc.core.namedparam.MapSqlParameterSource;  
import org.springframework.jdbc.core.simple.SimpleJdbcInsert;  
import org.springframework.stereotype.Repository;  

import javax.sql.DataSource;  
import java.util.HashMap;  
import java.util.List;  
import java.util.Map;  
import java.util.Optional;  

public class JdbcTemplateMemberRepository implements MemberRepository {  

    private final JdbcTemplate jdbcTemplate;  

    // 스프링이 자동으로 DataSource 구현체 주입 해줌 (생성자 매개변수 하나일때 @Autowired 생략 가능)  
    public JdbcTemplateMemberRepository(DataSource dataSource) {  
        this.jdbcTemplate = new JdbcTemplate(dataSource);  
    }  

    @Override  
    public Member save(Member member) {  
        // SimpleJdbcInsert에 jdbcTemplate 넣어 사용하면, 쿼리문을 작성안해도된다.  
        SimpleJdbcInsert jdbcInsert = new SimpleJdbcInsert(jdbcTemplate);  
        jdbcInsert.withTableName("member").usingGeneratedKeyColumns("id");  
        Map<String, Object> parameters = new HashMap<>();  
        parameters.put("name", member.getName());  
        Number key = jdbcInsert.executeAndReturnKey(new  
                MapSqlParameterSource(parameters));  
        member.setId(key.longValue());  
        return member;  
    }  

    @Override  
    public Optional<Member> findById(Long id) {  
        // jdbcTemplate는 SQL 쿼리를 실행하고 RowMapper를 사용하여 결과를 리스트로 매핑
        List<Member> result = jdbcTemplate.query("select * from member where id = ?", memberRowMapper(), id);  
        return result.stream().findAny();  
    }  

    @Override  
    public List<Member> findAll() {  
        return jdbcTemplate.query("select * from member", memberRowMapper());  
    }  

    @Override  
    public Optional<Member> findByName(String name) {  
        List<Member> result = jdbcTemplate.query("select * from member where name = ?", memberRowMapper(), name);  
        return result.stream().findAny();  
    }

    // RowMapper는 쿼리 실행 결과(ResultSet)를 특정 객체로 매핑하는 역할을 한다.
    // RowMapper는 ResultSet의 각 행을 지정된 객체로 매핑하며, 여러 행이 존재하는 경우 각 행마다 매핑된 객체가 List에 추가된다.  
    private RowMapper<Member> memberRowMapper() {  
        return (rs, rowNum) -> {  
            Member member = new Member();  
            member.setId(rs.getLong("id"));  
            member.setName(rs.getString("name"));  
            return member;  
        };  
    }  
}
```

1. jdbcTemplate.query: SQL 쿼리를 실행하고 RowMapper 구현체를 사용하여 결과를 리스트로 매핑한다. 이를 통해, 쿼리 실행 결과를 자바 객체로 쉽게 변환하고 작업 효율이 높아진다.
2. RowMapper: RowMapper는 쿼리 실행 결과(ResultSet)의 각 행을 지정된 객체로 매핑하며, 여러 행이 존재하는 경우 각 행마다 매핑된 객체가 List에 추가된다.
3. SimpleJdbcInsert: jdbcTemplate 넣어 사용하면, 쿼리문을 작성하지 않고 쉽게 데이터를 삽입할 수 있다.

기존의 JDBC로만 코드를 작성했을때는 Connection, PreparedStatement, ResultSet 등의 구현체와 관련해서 연결 설정, SQL 실행, 결과 처리, 예외 처리, 리소스 해제 등 많은 코드를 작성해야했다.

반면에, 스프링 프레임워크의 일부인 JdbcTemplate 라이브러리는 내부적으로 Connection, Statement, ResultSet 등의 리소스를 자동으로 관리하고 데이터베이스 작업을 간단하게 수행할 수 있도록 하여서 반복적인 코드가 줄어들고, 코드가 간결해졌다.

아래의 JdbcTemplate 클래스에서 query나 execute를 메서드를 보면, 기존의 JDBC를 사용하여 직접 작성해줬던 코드를 대신 처리해주는 것을 알 수 있다.

```java
package org.springframework.jdbc.core;

public class JdbcTemplate extends JdbcAccessor implements JdbcOperations {  
    private static final String RETURN_RESULT_SET_PREFIX = "#result-set-";  
    private static final String RETURN_UPDATE_COUNT_PREFIX = "#update-count-";  
    private boolean ignoreWarnings = true;  
    private int fetchSize = -1;  
    private int maxRows = -1;  
    private int queryTimeout = -1;  
    private boolean skipResultsProcessing = false;  
    private boolean skipUndeclaredResults = false;  
    private boolean resultsMapCaseInsensitive = false;

    public JdbcTemplate(DataSource dataSource) {  
        this.setDataSource(dataSource);  
        this.afterPropertiesSet();  
    }

    public <T> List<T> query(String sql, RowMapper<T> rowMapper, @Nullable Object... args) throws DataAccessException {  
        return (List)result((List)this.query((String)sql, (Object[])args, (ResultSetExtractor)(new RowMapperResultSetExtractor(rowMapper))));  
    }

    @Nullable  
    public <T> T query(final String sql, final ResultSetExtractor<T> rse) throws DataAccessException {  
        Assert.notNull(sql, "SQL must not be null");  
        Assert.notNull(rse, "ResultSetExtractor must not be null");  
        if (this.logger.isDebugEnabled()) {  
            this.logger.debug("Executing SQL query [" + sql + "]");  
        }  

        class QueryStatementCallback implements StatementCallback<T>, SqlProvider {  
            QueryStatementCallback() {  
            }  

            @Nullable  
            public T doInStatement(Statement stmt) throws SQLException {  
                ResultSet rs = null;  

                Object var3;  
                try {  
                    rs = stmt.executeQuery(sql);  
                    var3 = rse.extractData(rs);  
                } finally {  
                    JdbcUtils.closeResultSet(rs);  
                }  

                return var3;  
            }  

            public String getSql() {  
                return sql;  
            }  
        }  

        return this.execute(new QueryStatementCallback(), true);  
    }

    @Nullable  
    private <T> T execute(StatementCallback<T> action, boolean closeResources) throws DataAccessException {  
        Assert.notNull(action, "Callback object must not be null");  
        Connection con = DataSourceUtils.getConnection(this.obtainDataSource());  
        Statement stmt = null;  

        Object var13;  
        try {  
            stmt = con.createStatement();  
            this.applyStatementSettings(stmt);  
            T result = action.doInStatement(stmt);  
            this.handleWarnings(stmt);  
            var13 = result;  
        } catch (SQLException var10) {  
            SQLException ex = var10;  
            if (stmt != null) {  
                this.handleWarnings(stmt, ex);  
            }  

            String sql = getSql(action);  
            JdbcUtils.closeStatement(stmt);  
            stmt = null;  
            DataSourceUtils.releaseConnection(con, this.getDataSource());  
            con = null;  
            throw this.translateException("StatementCallback", sql, ex);  
        } finally {  
            if (closeResources) {  
                JdbcUtils.closeStatement(stmt);  
                DataSourceUtils.releaseConnection(con, this.getDataSource());  
            }  
        }
    }
}
```

**위의 JdbcTemplate 클래스에서는 템플릿 메서드 패턴을 사용하여 반복적이고 순차적인 데이터베이스 작업 로직을 수행한다.** (Spring에서 트랜잭션 경계는 @Transactional로 지정되어 있는 상태)

```
DB 커넥션을 얻는 메서드  ->  SQL 구문 준비 -> SQL 쿼리 실행 메서드 -> 결과 반환 메서드
```

**이러한 메서드 내의 로직을 콜백 인터페이스(Callback Interface)로 추상화된 콜백 메서드(Callback Method)를 전달 받아서 연속적으로 로직을 처리한다. 콜백 인터페이스 타입의 참조 변수로 콜백 메서드를 외부에서 주입하여 자유롭게 교체할수있기 때문이다.**

위의 query 메서드에서 쿼리 실행 결과를 저장하는 ResultSet을 처리하는 방식이 필요에 따라 다를 수 있는데, RowMapper와 ResultSetExtractor 콜백 인터페이스를 사용하면 원하는 방식으로 각 객체의 필드에 맞게 쿼리 실행 결과를 매핑시키는 로직을 쉽게 주입하고 교체할 수 있다.

이전의 JdbcTemplateMemberRepository 클래스에서 RowMapper 콜백 인터페이스의 mapRow콜백 메서드를 memberRowMapper에서 구현하여, member 객체의 필드에 맞게 id와 name을 매핑시켜서 query 메서드를 호출할때마다 인자로 넣어주었었다.

또한 위의 코드에서 실제 쿼리를 실행하는 execute 메서드는 단순한 SELECT SQL문 뿐만 아니라 INSERT, UPDATE, DELETE 등의 SQL문의 종류마다 다른 구조를 처리할 수 있도록 StatementCallback&lt;Integer> 콜백 인터페이스를 사용한다. 이는 StatementCallback&lt;Integer> 콜백 인터페이스를 통해 추상 콜백 메서드인 doInStatement의 구현을 전달 받아서 실행시킨다.

**그리고 AbstractJdbcInsert 클래스는 JdbcTemplate 객체를 사용하여 데이터베이스 삽입 작업의 공통적인 부분(데이터베이스 연결 관리, SQL문 생성, 리소스 해제, 예외 처리 등)을 처리하고, 삽입할 테이블의 이름, 삽입할 컬럼 이름 등과 같이 경우에 따라 다른 부분을 서브클래스(SimpleJdbcInsert)에서 구현할 수 있도록 하였다.**

```java
public abstract class AbstractJdbcInsert {
    protected final Log logger = LogFactory.getLog(this.getClass());  
    private final JdbcTemplate jdbcTemplate;  
    private final TableMetaDataContext tableMetaDataContext = new TableMetaDataContext();  
    private final List<String> declaredColumns = new ArrayList();  
    private String[] generatedKeyNames = new String[0];  
    private volatile boolean compiled;  
    private String insertString = "";  
    private int[] insertTypes = new int[0];  

    protected AbstractJdbcInsert(DataSource dataSource) {  
        this.jdbcTemplate = new JdbcTemplate(dataSource);  
    }  

    protected AbstractJdbcInsert(JdbcTemplate jdbcTemplate) {  
        Assert.notNull(jdbcTemplate, "JdbcTemplate must not be null");  
        this.jdbcTemplate = jdbcTemplate;  
    }  

    public JdbcTemplate getJdbcTemplate() {  
        return this.jdbcTemplate;  
    }  

    public void setTableName(@Nullable String tableName) {  
        this.checkIfConfigurationModificationIsAllowed();  
        this.tableMetaDataContext.setTableName(tableName);  
    }  

    @Nullable  
    public String getTableName() {  
        return this.tableMetaDataContext.getTableName();  
    }  

    public void setSchemaName(@Nullable String schemaName) {  
        this.checkIfConfigurationModificationIsAllowed();  
        this.tableMetaDataContext.setSchemaName(schemaName);
    }
}

public class SimpleJdbcInsert extends AbstractJdbcInsert implements SimpleJdbcInsertOperations {  
    public SimpleJdbcInsert(DataSource dataSource) {  
        super(dataSource);  
    }  

    public SimpleJdbcInsert(JdbcTemplate jdbcTemplate) {  
        super(jdbcTemplate);  
    }  

    public SimpleJdbcInsert withTableName(String tableName) {  
        this.setTableName(tableName);  
        return this;  
    }  

    public SimpleJdbcInsert withSchemaName(String schemaName) {  
        this.setSchemaName(schemaName);  
        return this;  
    }  

    public SimpleJdbcInsert withCatalogName(String catalogName) {  
        this.setCatalogName(catalogName);  
        return this;  
    }
}
```

**위의 코드를 통해 동일하게 쓰이는 메서드는 다른 객체(JdbcTemplate)를 통해 사용하고, 경우에 따라 다른 로직을 구현해야되는 메서드는 추상 메서드(SimpleJdbcInsertOperations)로 정의하여서 하위 클래스(SimpleJdbcInsert)에서 구현하도록하는 것을 알 수 있다. 이는 템블릿 메서드 패턴을 사용하여 중복된 로직들을 제거하면서도 경우에 따른 로직들을 수행할수 있도록 구현한것이다.**

**Spring의 JdbcTemplate 라이브러리는 템플릿 메서드 패턴과 콜백 메서드를 결합하여, 데이터베이스 작업의 반복적인 코드를 최소화하고, 개발자가 필요한 부분만을 구현하여 간편하게 데이터베이스와 상호작용할 수 있도록 하였다. 이를 통해 코드의 재사용성, 가독성, 유지보수성이 향상되었다.**

---

**참고**

- 김영한 스프링 입문 - 코드로 배우는 스프링 부트, 웹 MVC, DB 접근 기술
