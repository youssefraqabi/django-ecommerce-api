\getenv app_user DB_USER
\getenv app_password DB_PASSWORD
\getenv test_user TEST_DB_USER
\getenv test_password TEST_DB_PASSWORD
\getenv db_name POSTGRES_DB

CREATE ROLE :"app_user"
WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE
PASSWORD :'app_password';

ALTER DATABASE :"db_name" OWNER TO :"app_user";

CREATE ROLE :"test_user"
WITH LOGIN NOSUPERUSER CREATEDB NOCREATEROLE
PASSWORD :'test_password';