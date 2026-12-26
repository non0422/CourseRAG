## 表结构 · 原理

embedding_metadata 的每一行表示一个文本片段。source 记录文件名，chunk_index 表示文件内的顺序，heading 保存标题。

## 表结构 · 操作

在 psql 输入 \\d embedding_metadata 查看列类型，然后查询 source、chunk_index、heading 三列。

## 表结构 · 排查

不同文档可以都有第 0 块。只按片段编号定位会混淆来源，应同时指定文件名。

## 主键约束 · 原理

联合主键把文件名和片段序号合在一起作为行标识，避免同一个来源重复插入相同序号。

## 主键约束 · 操作

执行 SELECT source,chunk_index,count(*) FROM embedding_metadata GROUP BY 1,2 HAVING count(*)>1; 查重。

## 主键约束 · 排查

若写入时报唯一约束错误，检查序号是否在每个小节错误地归零，以及脚本是否重复追加。

## 统计片段 · 原理

COUNT(*) 统计表中的行数，COUNT(DISTINCT source) 统计来源文件数。两者不能混用。

## 统计片段 · 操作

执行 SELECT source,count(*) FROM embedding_metadata GROUP BY source ORDER BY source; 查看各文档有多少片段。

## 统计片段 · 排查

把各来源的行数相加，与全表总数和前端片段数量比较。如果不同，核对当前数据库和刷新时间。

## 向量扩展 · 原理

pgvector 为 PostgreSQL 提供 vector 类型和向量距离运算符。安装扩展文件后，还需要在目标库启用扩展。

## 向量扩展 · 操作

执行 CREATE EXTENSION IF NOT EXISTS vector; 再查 SELECT extversion FROM pg_extension WHERE extname='vector';

## 向量扩展 · 排查

如果扩展不可用，先核对数据库镜像是否包含 pgvector，再检查当前账号的建扩展权限。

## 事务与回滚 · 原理

把清理旧记录和写入新记录放在同一事务中，任何一步异常都可以回滚，避免留下只写了一半的知识库。

## 事务与回滚 · 操作

在测试库执行 BEGIN; 查询当前总数，再临时删除一行，执行 ROLLBACK; 后重新计数。

## 事务与回滚 · 排查

重建索引前先在事务外计算向量，缩短独占锁时间。空资料应提前退出，保留旧表内容。

## 参数化查询 · 原理

SQL 语句和用户输入分开传递。驱动负责处理引号、类型及转义，避免把提问内容解释成 SQL。

## 参数化查询 · 操作

用 cursor.execute("SELECT heading FROM embedding_metadata WHERE source=%s", (name,)) 按来源查询。

## 参数化查询 · 排查

单个参数也要写成元组并保留末尾逗号。表名等标识符不能直接套用普通值占位符。
