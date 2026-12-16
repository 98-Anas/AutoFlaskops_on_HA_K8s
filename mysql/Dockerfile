# 8.4 is MySQL's long-term support line; "latest" can jump major versions
FROM mysql:8.4
ENV MYSQL_ROOT_PASSWORD=root
COPY ./BucketList.sql /docker-entrypoint-initdb.d/
EXPOSE 3306
