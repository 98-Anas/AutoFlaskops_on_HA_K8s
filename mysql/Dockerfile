# 8.4 is MySQL's long-term support line; "latest" can jump major versions
FROM mysql:8.4
# No password is baked in: pass MYSQL_ROOT_PASSWORD (and MYSQL_DATABASE,
# MYSQL_USER, MYSQL_PASSWORD for the app user) when the container starts.
COPY ./BucketList.sql /docker-entrypoint-initdb.d/
EXPOSE 3306
